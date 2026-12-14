#!/usr/bin/env python3
"""work_gate — 작업 목록(work_items.json)의 유일한 상태 변경 창구.

원칙
- 작업 항목은 (무엇을 · 어떻게 확인 · 상태) 삼중 구조다: behavior / checks(+리뷰) / state.
- 상태: not_started → active → (검증) → done
                                    └→ awaiting_approval → (사람 approve) → done
        어느 단계에서든 → blocked (이유 기록)
- active → done 으로 가는 유일한 길은 verify 다. 에이전트의 "다 됐어요"가 아니다.
  verify = 결정적 검사(check_deliverable) 통과 + (review_required 이면) 산출물보다 새로운 APPROVE 리뷰.
- approve 는 사람만 실행한다. 에이전트가 실행하면 PreToolUse 훅이 막는다.
- WIP 제한(wip_limit, 기본 1)을 넘는 동시 작업은 거부한다.

사용법
  python3 scripts/work_gate.py status
  python3 scripts/work_gate.py next
  python3 scripts/work_gate.py start W01
  python3 scripts/work_gate.py precheck W01        # 상태는 바꾸지 않고 검사만 (리뷰어에게 줄 보고서 생성)
  python3 scripts/work_gate.py verify W01
  python3 scripts/work_gate.py approve W01 --by 이름  # 사람 전용
  python3 scripts/work_gate.py block W01 --reason "..."
  python3 scripts/work_gate.py verify-all          # 완료 항목 회귀 확인 (상태 변경 없음)
  python3 scripts/work_gate.py cycle 2026-W51      # 반복 업무: 새 주기 시작 (recurring 항목 초기화)
  python3 scripts/work_gate.py check               # 파일 규칙 검사 (훅·CI용)
"""

import argparse
import datetime
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import harnesslib as hl  # noqa: E402
import check_deliverable as cd  # noqa: E402

STATES = ("not_started", "active", "blocked", "awaiting_approval", "done")
COMPLETE = ("awaiting_approval", "done")
REQUIRED = ("id", "title", "behavior", "checks", "depends_on", "state")


def now():
    return datetime.datetime.now().isoformat(timespec="seconds")


def work_path(cfg):
    return hl.path(cfg["work_file"])


def load(cfg):
    p = work_path(cfg)
    if not os.path.exists(p):
        hl.fail(f"{cfg['work_file']} 이 없습니다", "작업 목록은 하네스의 단일 진실 원천입니다",
                "하네스 팩토리로 다시 생성하거나 work_items.json 을 복구하세요")
    try:
        return hl.read_json(p)
    except json.JSONDecodeError as e:
        hl.fail(f"{cfg['work_file']} 을 JSON 으로 읽을 수 없습니다 ({e})", "직접 편집하다 깨졌을 가능성이 큽니다",
                f"git diff {cfg['work_file']} 로 확인하고 되돌리세요")


def save(cfg, data):
    hl.write_json(work_path(cfg), data)


def validate(data):
    problems = []
    items = data.get("items")
    if not isinstance(items, list) or not items:
        return ["items 배열이 비어 있거나 없습니다"]
    ids = set()
    for i, it in enumerate(items):
        for key in REQUIRED:
            if key not in it:
                problems.append(f"items[{i}] 에 '{key}' 필드가 없습니다")
        iid = it.get("id")
        if iid in ids:
            problems.append(f"id {iid} 가 중복됩니다")
        ids.add(iid)
        if it.get("state") not in STATES:
            problems.append(f"{iid}: state '{it.get('state')}' 는 허용되지 않습니다 ({', '.join(STATES)})")
        if it.get("state") in COMPLETE and not (it.get("evidence") or {}).get("verified_at"):
            problems.append(f"{iid}: {it.get('state')} 인데 검증 증거(evidence.verified_at)가 없습니다 (직접 편집 의심)")
        if it.get("state") == "done" and it.get("human_approval") and not (it.get("evidence") or {}).get("approved_by"):
            problems.append(f"{iid}: 사람 승인이 필요한 항목인데 approved_by 없이 done 입니다 (직접 편집 의심)")
        if isinstance(it.get("checks"), list) and not it["checks"] and not it.get("review_required"):
            problems.append(f"{iid}: 검사도 리뷰도 없습니다 — 완료를 확인할 방법이 없습니다")
    for it in items:
        for dep in it.get("depends_on", []):
            if dep not in ids:
                problems.append(f"{it.get('id')}: 존재하지 않는 의존 항목 {dep}")
    active = [it["id"] for it in items if it.get("state") == "active"]
    limit = data.get("wip_limit", 1)
    if len(active) > limit:
        problems.append(f"active 항목 {len(active)}개({', '.join(active)})가 wip_limit {limit} 을 넘습니다")
    return problems


def find(data, iid):
    for it in data["items"]:
        if it["id"] == iid:
            return it
    hl.fail(f"{iid} 라는 작업 항목이 없습니다", "id 오타일 수 있습니다", "status 명령으로 id 목록을 확인하세요")


def git_head():
    try:
        out = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=hl.ROOT, capture_output=True,
                             text=True, timeout=5)
        return out.stdout.strip() or None
    except (OSError, subprocess.SubprocessError):
        return None


def review_status(it, cfg):
    """(ok, 설명). 리뷰 파일이 APPROVE 를 담고 있고, 산출물보다 나중에 쓰였는지 본다."""
    if not it.get("review_required"):
        return True, "리뷰 불필요"
    rdir = cfg["review"]["dir"]
    token = cfg["review"]["approve_token"]
    rp = hl.path(rdir, f"{it['id']}.md")
    if not os.path.exists(rp):
        return False, f"리뷰 파일 {rdir}/{it['id']}.md 가 없습니다"
    with open(rp, encoding="utf-8", errors="replace") as f:
        text = f.read()
    first = next((ln.strip() for ln in text.splitlines() if ln.strip()), "")
    if first != token:  # 첫 줄만 판정이다 (본문에 인용된 'APPROVE' 는 판정이 아님)
        return False, f"리뷰 첫 줄이 '{token}' 이 아닙니다 (반려 또는 형식 오류: '{first[:40]}')"
    deliv = hl.render(it.get("deliverable") or "", cfg)
    if deliv and os.path.exists(hl.path(deliv)) and os.path.getmtime(hl.path(deliv)) > os.path.getmtime(rp) + 1:
        return False, "리뷰 이후에 산출물이 바뀌었습니다 — 바뀐 산출물은 다시 리뷰받아야 합니다"
    return True, "APPROVE 리뷰 확인"


def evaluate(it, cfg, pre=False):
    ok, results = cd.check_item(it, cfg)
    rok, rmsg = review_status(it, cfg)
    # precheck 는 리뷰 전에 도는 사전 검사다: 리뷰 상태는 판정에 넣지 않고 INFO 로만 적는다
    tag = "INFO" if pre else ("PASS" if rok else "FAIL")
    report = cd.format_results(it, results) + f"\n  {tag}  review: {rmsg}" + (" (사전 검사 — 리뷰 줄은 판정에 쓰지 않음)" if pre else "")
    return ok, (rok, rmsg), report


def write_report(it, cfg, report):
    d = hl.path(cfg["checks_dir"])
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, f"{it['id']}.txt"), "w", encoding="utf-8") as f:
        f.write(report + "\n")


# ── 명령 ─────────────────────────────────────────────────────────────

def cmd_status(data, cfg, _a):
    cyc = cfg.get("current_cycle")
    if cyc:
        print(f"현재 주기: {cyc}")
    print(f"{'ID':<6} {'STATE':<18} {'DEPS':<10} TITLE")
    for it in data["items"]:
        flag = " [사람 승인]" if it.get("human_approval") else ""
        print(f"{it['id']:<6} {it['state']:<18} {','.join(it['depends_on']) or '-':<10} {it['title']}{flag}")
    done = sum(it["state"] == "done" for it in data["items"])
    waiting = [it["id"] for it in data["items"] if it["state"] == "awaiting_approval"]
    print(f"\n진행률: {done}/{len(data['items'])} done" + (f" · 사람 승인 대기: {', '.join(waiting)}" if waiting else ""))


def ready(data):
    done = {it["id"] for it in data["items"] if it["state"] == "done"}
    return [it for it in data["items"] if it["state"] == "not_started" and all(d in done for d in it["depends_on"])]


def cmd_next(data, cfg, _a):
    active = [it for it in data["items"] if it["state"] == "active"]
    if active:
        print(f"이미 active 인 항목이 있습니다: {active[0]['id']} {active[0]['title']} — 이것부터 끝내세요.")
        return
    cands = ready(data)
    if not cands:
        waiting = [it["id"] for it in data["items"] if it["state"] == "awaiting_approval"]
        msg = "시작할 수 있는 항목이 없습니다 (모두 done 이거나 의존/blocked 대기)."
        if waiting:
            msg += f" 사람 승인 대기: {', '.join(waiting)} — 사람에게 승인을 요청하세요."
        print(msg)
        return
    it = cands[0]
    print(f"다음 항목: {it['id']} {it['title']}\n  무엇을: {it['behavior']}\n"
          f"  산출물: {hl.render(it.get('deliverable', '-'), cfg)}\n  확인: 검사 {len(it['checks'])}개"
          + (" + 독립 리뷰" if it.get("review_required") else "") + (" + 사람 승인" if it.get("human_approval") else ""))


def cmd_start(data, cfg, a):
    it = find(data, a.id)
    if it["state"] in COMPLETE:
        hl.fail(f"{it['id']} 는 이미 {it['state']} 입니다", "완료된 항목을 다시 열 필요가 없습니다",
                "next 로 다음 항목을 고르세요. 고쳐야 한다면 사람에게 다시 열어 달라고 요청하세요")
    active = [x["id"] for x in data["items"] if x["state"] == "active" and x["id"] != it["id"]]
    if len(active) >= data.get("wip_limit", 1):
        hl.fail(f"WIP 제한 초과: 이미 {', '.join(active)} 가 active 입니다",
                "동시에 여러 일을 열면 아무것도 끝나지 않습니다 (WIP=1)",
                f"먼저 verify {active[0]} 로 끝내거나 block {active[0]} --reason ... 으로 보류하세요")
    done = {x["id"] for x in data["items"] if x["state"] == "done"}
    missing = [d for d in it["depends_on"] if d not in done]
    if missing:
        hl.fail(f"{it['id']} 의 선행 항목 {', '.join(missing)} 가 아직 done 이 아닙니다",
                "선행 결과물 없이 만들면 앞뒤가 맞지 않습니다", f"먼저 {missing[0]} 를 끝내세요")
    it["state"] = "active"
    it["started_at"] = now()
    save(cfg, data)
    print(f"START {it['id']} {it['title']}\n  무엇을: {it['behavior']}\n  산출물: {hl.render(it.get('deliverable', '-'), cfg)}")


def cmd_precheck(data, cfg, a):
    it = find(data, a.id)
    ok, _, report = evaluate(it, cfg, pre=True)
    write_report(it, cfg, report)
    print(report)
    print(f"\n보고서: {cfg['checks_dir']}/{it['id']}.txt")
    sys.exit(0 if ok else 1)


def cmd_verify(data, cfg, a):
    it = find(data, a.id)
    if it["state"] not in ("active",) + COMPLETE:
        hl.fail(f"{it['id']} 는 {it['state']} 상태라 검증할 수 없습니다",
                "검증은 작업 중(active)인 항목에만 의미가 있습니다", f"start {it['id']} 를 먼저 실행하세요")
    if it["state"] == "done":  # 이미 끝난(승인 포함) 항목은 상태·승인 기록을 건드리지 않고 검사만 한다
        ok, (rok, rmsg), report = evaluate(it, cfg)
        print(report)
        print(f"\n{it['id']} 는 이미 done 입니다 — 상태·승인 기록은 바꾸지 않았습니다 (회귀 확인: {'PASS' if ok and rok else 'FAIL'})")
        sys.exit(0 if ok and rok else 1)
    ok, (rok, rmsg), report = evaluate(it, cfg)
    write_report(it, cfg, report)
    print(report)
    if not ok:
        hl.fail(f"{it['id']} 결정적 검사 실패 — 상태는 {it['state']} 로 유지됩니다",
                "완료 기준(검사)을 통과하지 못하면 완료가 아닙니다. 그럴듯한 결과물은 증거가 아닙니다",
                "위 FAIL 항목을 산출물에서 고친 뒤 다시 verify 하세요. 기준(rubric.md, work_items.json)은 고치지 마세요")
    if not rok:
        hl.fail(f"{it['id']} 리뷰 조건 미충족 ({rmsg}) — 상태는 {it['state']} 로 유지됩니다",
                "만든 쪽이 아닌 독립 리뷰어의 APPROVE 가 있어야 완료입니다",
                f"리뷰어에게 {cfg['checks_dir']}/{it['id']}.txt 와 산출물을 주고 리뷰를 받아 "
                f"{cfg['review']['dir']}/{it['id']}.md 에 저장한 뒤 다시 verify 하세요")
    it["state"] = "awaiting_approval" if it.get("human_approval") else "done"
    it["evidence"] = {"verified_at": now(), "commit": git_head(), "cycle": cfg.get("current_cycle"),
                      "summary": f"checks {len(it['checks'])} PASS" + (", review APPROVE" if it.get("review_required") else "")}
    save(cfg, data)
    if it["state"] == "awaiting_approval":
        print(f"\nVERIFIED {it['id']} → awaiting_approval. 여기서 멈추고 사람에게 승인을 요청하세요 "
              f"(사람이 실행: python3 scripts/work_gate.py approve {it['id']} --by <이름>).")
    else:
        print(f"\nPASS {it['id']} → done. 다음: PROGRESS.md 갱신.")


def cmd_approve(data, cfg, a):
    it = find(data, a.id)
    if it["state"] != "awaiting_approval":
        hl.fail(f"{it['id']} 는 {it['state']} 상태입니다", "approve 는 검증을 통과해 승인 대기 중인 항목에만 씁니다",
                f"verify {it['id']} 가 먼저 성공해야 합니다")
    it["state"] = "done"
    it.setdefault("evidence", {})["approved_by"] = a.by
    it["evidence"]["approved_at"] = now()
    save(cfg, data)
    print(f"APPROVED {it['id']} by {a.by} → done")
    refresh_report()


def refresh_report():
    """승인·막힘 결과를 runs/<주기>/report.html 에 바로 반영한다. 실패해도 승인 기록은 그대로다."""
    rr = os.path.join(hl.ROOT, "tools", "report_run.py")
    if os.path.exists(rr):
        subprocess.run([sys.executable, rr], cwd=hl.ROOT)


def cmd_block(data, cfg, a):
    it = find(data, a.id)
    it["state"] = "blocked"
    it["evidence"] = {"blocked_reason": a.reason, "blocked_at": now()}
    save(cfg, data)
    print(f"BLOCKED {it['id']}: {a.reason}\n사람에게 이유와 필요한 결정을 보고하세요.")
    refresh_report()


def cmd_verify_all(data, cfg, _a):
    regressions = []
    for it in data["items"]:
        if it["state"] not in COMPLETE:
            continue
        ok, _ = cd.check_item(it, cfg)
        print(f"{'OK  ' if ok else 'FAIL'} {it['id']} {it['title']}")
        if not ok:
            regressions.append(it["id"])
    if regressions:
        hl.fail(f"회귀: {', '.join(regressions)} 가 더 이상 검사를 통과하지 않습니다",
                "완료된 결과물을 깨뜨린 채 끝내면 다음 세션이 정리부터 해야 합니다",
                "방금 바꾼 것을 되돌리거나 고친 뒤 verify-all 을 다시 실행하세요")


def cmd_cycle(data, cfg, a):
    hist = hl.path("artifacts", "history.jsonl")
    os.makedirs(os.path.dirname(hist), exist_ok=True)
    reset = []
    with open(hist, "a", encoding="utf-8") as f:
        for it in data["items"]:
            if not it.get("recurring"):
                continue
            f.write(json.dumps({"cycle": cfg.get("current_cycle"), "id": it["id"], "state": it["state"],
                                "evidence": it.get("evidence")}, ensure_ascii=False) + "\n")
            it["state"] = "not_started"
            it.pop("evidence", None)
            it.pop("started_at", None)
            reset.append(it["id"])
    hcfg = hl.read_json(hl.path("harness.json"))
    hcfg["current_cycle"] = a.label
    hl.write_json(hl.path("harness.json"), hcfg)
    save(cfg, data)
    print(f"CYCLE {a.label}: 반복 항목 {', '.join(reset) or '(없음)'} 을 not_started 로 초기화했습니다. 이전 기록은 artifacts/history.jsonl")


def cmd_check(data, cfg, _a):
    problems = validate(data)
    if problems:
        hl.fail(f"{cfg['work_file']} 규칙 위반:\n  - " + "\n  - ".join(problems),
                "작업 목록이 틀리면 순서·검증·인수인계가 모두 틀어집니다",
                f"git diff {cfg['work_file']} 로 확인하고, 상태 변경은 work_gate.py 로만 하세요")
    print(f"{cfg['work_file']} OK")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("status", "next", "check", "verify-all"):
        sub.add_parser(name)
    for name in ("start", "verify", "precheck"):
        sub.add_parser(name).add_argument("id")
    sa = sub.add_parser("approve")
    sa.add_argument("id")
    sa.add_argument("--by", required=True)
    sb = sub.add_parser("block")
    sb.add_argument("id")
    sb.add_argument("--reason", required=True)
    sub.add_parser("cycle").add_argument("label")
    a = p.parse_args()
    cfg = hl.config()
    data = load(cfg)
    if a.cmd not in ("check", "status"):
        if validate(data):
            cmd_check(data, cfg, a)
    {"status": cmd_status, "next": cmd_next, "start": cmd_start, "precheck": cmd_precheck,
     "verify": cmd_verify, "approve": cmd_approve, "block": cmd_block, "verify-all": cmd_verify_all,
     "cycle": cmd_cycle, "check": cmd_check}[a.cmd](data, cfg, a)


if __name__ == "__main__":
    main()
