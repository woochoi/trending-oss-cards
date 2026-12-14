#!/usr/bin/env python3
"""radar_step — 수집기(tools/oss_radar.py)를 오늘 주기 경로로 감싸 실행한다.

언제
  collect   W01. 전날 history.json 을 자동으로 찾아 이어받고 runs/{cycle}/radar/ 에 수집·스캔·패킷을 만든다 (약 30분)
  finalize  W03 시작. 사람 승인①(W02 done) 뒤에만. agent_review.json 을 합쳐 candidates.json 판정을 만든다
  reset-parts   W02 병렬 드릴다운 시작 전에 이전 묶음 파일을 지운다
  merge-review  W02 병렬 드릴다운의 묶음별 결과(review_parts/*.json)를 agent_review.json 으로 합친다
  html      finalize 결과로 runs/{cycle}/radar/dashboard.html 을 만든다 (finalize 가 자동 호출)

입력  python3 tools/radar_step.py collect|reset-parts|merge-review|finalize|html [--cycle YYMMDD] [--max-eval 25] [--review-n 8] [--force]
출력  runs/{cycle}/radar/{collected,review_queue,history.partial,candidates,daily,weekly,history}.json · packets/*.md
      runs/{cycle}/radar/status.json  {history_from, history_broken, collect_seconds, …}
      runs/{cycle}/trace.jsonl 에 단계 기록
실패 처리
  - SkillSpector 없음 → 중단 (스캔 없이 돌면 모든 Skill·MCP 가 '보류'가 되어 카드가 비므로)
  - GitHub 토큰 없음 → gh auth token 으로 시도, 그래도 없으면 경고 후 진행(느림)
  - collect 실패 → 60초 뒤 1회 재시도, 그래도 실패면 종료 코드 1
  - 이미 정상 수집된 주기 → 다시 돌리지 않음(--force 로만). 실패·중단된 수집은 지우고 다시 수집
  - 수집 중(status.json collect_running 의 pid 가 살아 있음) → 종료 코드 3, 두 번 돌지 않음
  - finalize 는 W02 가 done(사람 승인①)일 때만. 우회 옵션 없음
"""
import argparse
import datetime as dt
import glob
import json
import os
import shutil
import subprocess
import sys
import time

from _common import ROOT, Timer, current_cycle, load_json, now_iso, p, radar_dir, trace

RADAR = p("tools", "oss_radar.py")
RADAR_HTML = p("tools", "oss_radar_html.py")


def cycle_date(c):
    try:
        return dt.datetime.strptime(c, "%y%m%d").date()
    except ValueError:
        return None


def find_prev_history(cycle):
    """오늘보다 앞선 가장 최근 주기의 별 기록. finalize 된 history.json 을 우선, 없으면 collect 가 남긴
    history.partial.json (승인① 전에 멈춘 날도 별 스냅숏은 이어진다). → (주기, 경로, 종류) 또는 None"""
    best = None
    for d in glob.glob(p("runs", "*", "radar")):
        c = os.path.basename(os.path.dirname(d))
        if not (c < cycle and cycle_date(c)):
            continue
        for name, kind in (("history.json", "final"), ("history.partial.json", "partial")):
            h = os.path.join(d, name)
            if os.path.exists(h):
                if best is None or c > best[0]:
                    best = (c, h, kind)
                break
    return best


def write_status(cycle, **kv):
    path = os.path.join(radar_dir(cycle), "status.json")
    st = load_json(path, {}) or {}
    st.update(kv)
    os.makedirs(radar_dir(cycle), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(st, f, ensure_ascii=False, indent=1)
    return st


def github_env():
    env = dict(os.environ)
    if not env.get("RADAR_GITHUB_TOKEN") and shutil.which("gh"):
        r = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip():
            env["RADAR_GITHUB_TOKEN"] = r.stdout.strip()
    if not env.get("RADAR_GITHUB_TOKEN"):
        print("WARN: GitHub 토큰이 없습니다 — 검색 API 가 분당 10회로 제한되어 매우 느립니다 (FIX: gh auth login)")
    return env


def run(cmd, env=None):
    print("$ " + " ".join(cmd), flush=True)
    return subprocess.run(cmd, cwd=ROOT, env=env).returncode


def item_state(item_id):
    data = load_json(p("work_items.json"), {}) or {}
    for it in data.get("items", []):
        if it["id"] == item_id:
            return it.get("state")
    return None


def pid_alive(pid):
    try:
        os.kill(int(pid), 0)
        return True
    except (OSError, TypeError, ValueError):
        return False


def cmd_collect(a, cycle):
    out = radar_dir(cycle)
    st = load_json(os.path.join(out, "status.json"), {}) or {}
    if st.get("collect_running") and pid_alive(st["collect_running"]):
        print(f"이미 수집 중입니다 (pid {st['collect_running']}) — 끝날 때까지 기다리세요. 상태: runs/{cycle}/radar/status.json")
        return 3
    complete = (st.get("collect_exit") == 0 and all(os.path.exists(os.path.join(out, n))
                for n in ("review_queue.json", "collected.json", "history.partial.json")))
    if complete and not a.force:
        print(f"이미 수집됨: runs/{cycle}/radar/ — 다시 돌리지 않습니다 (다시 하려면 사람이 --force)")
        trace(cycle, "W01", "radar_step.collect", "이미 수집됨, 건너뜀", status="skip")
        return 0
    if not os.path.exists(RADAR):
        print("ERROR: 수집기(tools/oss_radar.py)가 없습니다\nFIX:   프로젝트에 들어 있어야 하는 파일입니다 — git clone 으로 다시 받거나 docs/SETUP.md 를 확인하세요")
        return 1
    ss = shutil.which("skillspector")
    if not ss:
        print("ERROR: SkillSpector 를 찾을 수 없습니다 — 스캔 없이 돌면 모든 Skill·MCP 가 '보류'가 됩니다\nFIX:   brew install skillspector")
        trace(cycle, "W01", "radar_step.collect", "SkillSpector 없음 — 중단", status="fail")
        return 1
    if os.path.isdir(out):
        # 다시 수집(또는 실패한 수집을 다시)할 때는 이전 실행의 판정·결과가 오늘 것처럼 섞이지 않게 모두 지운다
        for name in ("agent_review.json", "packets", "review_parts", "candidates.json", "daily.json", "weekly.json",
                     "history.json", "dashboard.html", "collected.json", "review_queue.json", "history.partial.json"):
            t = os.path.join(out, name)
            if os.path.isdir(t):
                shutil.rmtree(t)
            elif os.path.exists(t):
                os.remove(t)
    os.makedirs(out, exist_ok=True)

    prev = find_prev_history(cycle)
    cmd = [sys.executable, "-I", RADAR, "collect", "--out", out,
           "--max-eval", str(a.max_eval), "--review-n", str(a.review_n), "--skillspector", ss]
    if prev:
        cmd += ["--history", prev[1]]
        gap = (cycle_date(cycle) - cycle_date(prev[0])).days if cycle_date(cycle) else None
        write_status(cycle, history_from=prev[0], history_kind=prev[2], history_gap_days=gap,
                     history_broken=bool(gap is None or gap > 1))
        if gap and gap > 1:
            print(f"WARN: 이전 기록이 {gap}일 전({prev[0]})입니다 → '이력 끊김'으로 표시 (+1일 증가량은 {gap}일치)")
    else:
        write_status(cycle, history_from=None, history_kind=None, history_gap_days=None, history_broken=True)
        print("WARN: 이전 주기의 history 가 없습니다 → '이력 끊김' (+1일·+7일 증가량은 '쌓는 중')")
    write_status(cycle, collect_running=os.getpid(), collect_exit=None)

    env = github_env()
    with Timer() as t:
        rc = run(cmd, env)
        if rc != 0:
            print("collect 실패 → 60초 뒤 1회 재시도", flush=True)
            trace(cycle, "W01", "oss_radar.collect", f"exit {rc}, 재시도 예정", status="retry")
            time.sleep(60)
            rc = run(cmd, env)
    summary = {}
    col = load_json(os.path.join(out, "collected.json"))
    q = load_json(os.path.join(out, "review_queue.json"))
    if col is not None:
        summary = {"pool": col.get("pool_size"), "evaluated": len(col.get("rows", [])), "review_queue": len(q or [])}
    write_status(cycle, collect_running=None, collect_exit=rc, collect_seconds=round(t.ms / 1000), collected_at=now_iso(), **summary)
    trace(cycle, "W01", "oss_radar.collect",
          (f"풀 {summary.get('pool')} · 평가 {summary.get('evaluated')} · 드릴다운 큐 {summary.get('review_queue')}"
           + (f" · 이력 {prev[0]}" if prev else " · 이력 끊김")) if rc == 0 else f"실패 exit {rc}",
          why="오늘 주기 수집·스캔", status="ok" if rc == 0 else "fail", duration_ms=t.ms)
    return rc


def cmd_finalize(a, cycle):
    out = radar_dir(cycle)
    st = item_state("W02")
    if st != "done":
        print(f"ERROR: W02(드릴다운) 상태가 '{st}' 입니다 — 사람 승인① 전에는 finalize 하지 않습니다\n"
              "FIX:   사람이 agent_review.json 을 확인하고 python3 scripts/work_gate.py approve W02 --by <이름>")
        trace(cycle, "W03", "radar_step.finalize", f"W02 미승인({st}) — 거부", status="fail")
        return 1
    for need in ("collected.json", "history.partial.json"):
        if not os.path.exists(os.path.join(out, need)):
            print(f"ERROR: runs/{cycle}/radar/{need} 가 없습니다\nFIX:   W01(collect)을 먼저 끝내세요")
            return 1
    cmd = [sys.executable, "-I", RADAR, "finalize", "--out", out]
    stack = p("inputs", "my_stack.json")
    if os.path.exists(stack):
        cmd += ["--my-stack", stack]
    with Timer() as t:
        rc = run(cmd)
    if rc == 0:
        rc_html = cmd_html(a, cycle)
        data = load_json(os.path.join(out, "candidates.json"), {}) or {}
        from collections import Counter
        cnt = Counter(r.get("decision") for r in data.get("rows", []))
        write_status(cycle, finalized_at=now_iso(), decisions=dict(cnt))
        trace(cycle, "W03", "oss_radar.finalize", " · ".join(f"{k} {v}" for k, v in cnt.items()),
              why="사람 승인① 이후 판정 확정", duration_ms=t.ms)
        return rc_html
    trace(cycle, "W03", "oss_radar.finalize", f"실패 exit {rc}", status="fail", duration_ms=t.ms)
    return rc


def cmd_reset_parts(a, cycle):
    """W02 병렬 드릴다운 시작 전(재작업 포함): 이전 묶음 결과를 지운다"""
    d = os.path.join(radar_dir(cycle), "review_parts")
    if os.path.isdir(d):
        shutil.rmtree(d)
    os.makedirs(d)
    print(f"review_parts 초기화: runs/{cycle}/radar/review_parts/")
    return 0


def cmd_merge_review(a, cycle):
    """W02 병렬 드릴다운: review_parts/*.json (각각 [{repo,fit,issue_risk,note}]) → agent_review.json (큐 순서)"""
    out = radar_dir(cycle)
    qpath = os.path.join(out, "review_queue.json")
    parts = sorted(glob.glob(os.path.join(out, "review_parts", "*.json")))
    if not parts:
        print(f"ERROR: runs/{cycle}/radar/review_parts/*.json 이 없습니다\nFIX:   radar-analyst 묶음별 결과를 먼저 쓰세요")
        return 1
    stale = [os.path.basename(f) for f in parts if os.path.exists(qpath) and os.path.getmtime(f) < os.path.getmtime(qpath)]
    if stale:
        print(f"ERROR: 오늘 수집보다 오래된 묶음 파일: {stale}\nFIX:   python3 tools/radar_step.py reset-parts 후 묶음을 다시 맡기세요")
        return 1
    queue = [x["repo"] for x in (load_json(qpath) or [])]
    merged, dup, extra = {}, [], []
    for f in parts:
        data = load_json(f)
        if not isinstance(data, list):
            print(f"ERROR: {os.path.basename(f)} 이 목록이 아닙니다\nFIX:   [{{\"repo\",\"fit\",\"issue_risk\",\"note\"}}] 형식으로")
            return 1
        for x in data:
            r = x.get("repo") if isinstance(x, dict) else None
            if r not in queue:
                extra.append(r)
                continue
            if r in merged:
                dup.append(r)
            merged[r] = {k: x.get(k) for k in ("repo", "fit", "issue_risk", "note")}
    rows = [merged[r] for r in queue if r in merged]
    with open(os.path.join(out, "agent_review.json"), "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)
    missing = [r for r in queue if r not in merged]
    bad = missing or dup or extra
    trace(cycle, "W02", "radar_step.merge-review", f"묶음 {len(parts)}개 → {len(rows)}건"
          + (f", 빠짐 {missing}" if missing else "") + (f", 중복 {dup}" if dup else "") + (f", 큐 밖 {extra}" if extra else ""),
          status="fail" if bad else "ok")
    print(f"agent_review.json: {len(rows)}건 (묶음 {len(parts)}개)" + (f" · 빠짐 {missing}" if missing else "")
          + (f" · 중복 {dup}" if dup else "") + (f" · 큐 밖 레포 {extra}" if extra else ""))
    return 1 if bad else 0


def cmd_html(a, cycle):
    if not os.path.exists(RADAR_HTML):
        print("WARN: tools/oss_radar_html.py 없음 — 대시보드 HTML 건너뜀")
        return 0
    return run([sys.executable, "-I", RADAR_HTML, "--out", radar_dir(cycle)])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["collect", "reset-parts", "merge-review", "finalize", "html"])
    ap.add_argument("--cycle")
    ap.add_argument("--max-eval", type=int, default=25, help="평가 상한 (rules/dashboard.md: 최대 25)")
    ap.add_argument("--review-n", type=int, default=8, help="드릴다운 상한 (rules/dashboard.md: 최대 8)")
    ap.add_argument("--force", action="store_true", help="collect 만: 이미 끝난 수집을 지우고 다시 수집 (사람이 결정)")
    a = ap.parse_args()
    a.max_eval = min(a.max_eval, 25)
    a.review_n = min(a.review_n, 8)
    cycle = current_cycle(a.cycle)
    return {"collect": cmd_collect, "reset-parts": cmd_reset_parts, "merge-review": cmd_merge_review, "finalize": cmd_finalize,
            "html": cmd_html}[a.cmd](a, cycle)


if __name__ == "__main__":
    sys.exit(main())
