#!/usr/bin/env python3
"""harness_doctor — 생성된 하네스의 정합성 점검 + 결함 주입으로 '살아 있는 검증'인지 확인.

사용법
  python3 scripts/harness_doctor.py            # 정적 점검
  python3 scripts/harness_doctor.py --inject   # + 임시 사본에 결함을 넣어 검사·훅이 잡는지 확인

점검 코드
  C  설정·상태  (harness.json, work_items.json, PROGRESS, rubric)
  E  진입 파일  (CLAUDE.md / AGENTS.md: 길이, 검증 명령, 오케스트레이터 라우팅)
  A  에이전트   (Claude .claude/agents/*.md, Codex .codex/agents/*.toml)
  S  스킬       (frontmatter, 이름=폴더, 오케스트레이터 존재)
  H  훅·권한    (설정 JSON/TOML, 참조 스크립트 존재)
  F  결함 주입  (--inject)
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import harnesslib as hl  # noqa: E402

try:
    import tomllib
except ImportError:  # Python < 3.11
    tomllib = None


class Report:
    def __init__(self):
        self.rows = []

    def add(self, level, code, msg, fix=""):
        self.rows.append((level, code, msg, fix))

    def print(self):
        for level, code, msg, fix in self.rows:
            print(f"[{level:<4}] {code} {msg}" + (f"\n        FIX: {fix}" if fix and level != "PASS" else ""))
        n = {k: sum(r[0] == k for r in self.rows) for k in ("PASS", "WARN", "FAIL")}
        print(f"\n요약: PASS {n['PASS']} / WARN {n['WARN']} / FAIL {n['FAIL']}")
        return n["FAIL"]


def frontmatter(text):
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
    if not m:
        return None
    out = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip()
    return out


def read(p):
    with open(p, encoding="utf-8", errors="replace") as f:
        return f.read()


def check_config(ws, r):
    hp = os.path.join(ws, "harness.json")
    if not os.path.exists(hp):
        r.add("FAIL", "C01", "harness.json 이 없습니다", "하네스 팩토리로 생성하거나 harness.json 을 복구하세요")
        return {}
    try:
        cfg = json.loads(read(hp))
    except ValueError as e:
        r.add("FAIL", "C01", f"harness.json JSON 오류: {e}")
        return {}
    missing = [k for k in ("name", "runtimes", "protected_paths", "outputs_dirs") if k not in cfg]
    r.add("FAIL" if missing else "PASS", "C01", f"harness.json 필수 키 {'누락 ' + str(missing) if missing else 'OK'}")
    gate = subprocess.run([sys.executable, os.path.join(ws, "scripts", "work_gate.py"), "check"], cwd=ws,
                          capture_output=True, text=True)
    r.add("PASS" if gate.returncode == 0 else "FAIL", "C02", "work_items.json 규칙 " +
          ("OK" if gate.returncode == 0 else (gate.stderr.strip().splitlines() or ["오류"])[0]))
    for f, code in ((cfg.get("progress_file", "PROGRESS.md"), "C03"), ("rubric.md", "C04"), ("DECISIONS.md", "C05")):
        r.add("PASS" if os.path.exists(os.path.join(ws, f)) else "WARN", code, f"{f} {'있음' if os.path.exists(os.path.join(ws, f)) else '없음'}")
    for p in cfg.get("protected_paths", []):
        if not os.path.exists(os.path.join(ws, p.rstrip("/"))):
            r.add("WARN", "C06", f"보호 경로 {p} 가 아직 없습니다", "자료를 넣거나 보호 목록을 정리하세요")
    return cfg


def check_entry(ws, cfg, r):
    orch = cfg.get("orchestrator", "")
    for rt, fname in (("claude-code", "CLAUDE.md"), ("codex", "AGENTS.md")):
        if rt not in cfg.get("runtimes", []):
            continue
        p = os.path.join(ws, fname)
        if not os.path.exists(p):
            r.add("FAIL", "E01", f"{fname} 이 없습니다 ({rt} 런타임)")
            continue
        text = read(p)
        n = len(text.splitlines())
        r.add("PASS" if n <= 120 else "WARN", "E02", f"{fname} {n}줄", "120줄 이하로 줄이고 세부는 docs/ 로 옮기세요")
        r.add("PASS" if "work_gate.py" in text else "FAIL", "E03", f"{fname} 에 완료 판정 명령(work_gate.py) "
              + ("있음" if "work_gate.py" in text else "없음"))
        if orch:
            r.add("PASS" if orch in text else "FAIL", "E04", f"{fname} 이 오케스트레이터 {orch} 로 라우팅 "
                  + ("함" if orch in text else "안 함"), "진입 파일에 '이 일은 <orchestrator> 로 시작' 줄을 넣으세요")


def check_agents(ws, cfg, r):
    readonly = set(cfg.get("readonly_roles", []))
    if "claude-code" in cfg.get("runtimes", []):
        d = os.path.join(ws, ".claude", "agents")
        files = sorted(f for f in os.listdir(d) if f.endswith(".md")) if os.path.isdir(d) else []
        if not files:
            r.add("WARN", "A01", "Claude 에이전트가 없습니다 (.claude/agents)")
        for f in files:
            fm = frontmatter(read(os.path.join(d, f))) or {}
            name = fm.get("name")
            if not name or not fm.get("description"):
                r.add("FAIL", "A01", f".claude/agents/{f}: name/description 누락")
                continue
            if name != f[:-3]:
                r.add("FAIL", "A02", f".claude/agents/{f}: name '{name}' ≠ 파일명")
            if name in readonly:
                tools = fm.get("tools", "")
                bad = [t for t in ("Edit", "Write", "MultiEdit", "Bash", "NotebookEdit") if re.search(rf"\b{t}\b", tools)]
                r.add("FAIL" if bad or not tools else "PASS", "A03", f"{name}: 읽기 전용 역할 도구 "
                      + (f"위반 {bad}" if bad else ("미지정(전체 상속)" if not tools else "OK")),
                      "리뷰어는 Read, Grep, Glob 만 갖게 하고 판정은 최종 답변으로 돌려주게 하세요")
        if files:
            r.add("PASS", "A01", f"Claude 에이전트 {len(files)}개 frontmatter 확인")
    if "codex" in cfg.get("runtimes", []):
        d = os.path.join(ws, ".codex", "agents")
        files = sorted(f for f in os.listdir(d) if f.endswith(".toml")) if os.path.isdir(d) else []
        if not files:
            r.add("WARN", "A04", "Codex 에이전트가 없습니다 (.codex/agents)")
        for f in files:
            text = read(os.path.join(d, f))
            if tomllib:
                try:
                    data = tomllib.loads(text)
                except Exception as e:
                    r.add("FAIL", "A04", f".codex/agents/{f}: TOML 오류 {e}")
                    continue
            else:
                data = {k: True for k in re.findall(r"^(\w+)\s*=", text, re.M)}
            missing = [k for k in ("name", "description", "developer_instructions") if not data.get(k)]
            if missing:
                r.add("FAIL", "A04", f".codex/agents/{f}: 필수 필드 누락 {missing}")
            for k in ("sandbox_mode", "approval_policy"):
                if k in data:
                    r.add("WARN", "A05", f".codex/agents/{f}: {k} 는 커스텀 에이전트에서 무시될 수 있습니다",
                          "읽기 전용 강제는 codex exec --sandbox read-only 로 하세요")
        if files:
            r.add("PASS", "A04", f"Codex 에이전트 {len(files)}개 필수 필드 확인")


def check_skills(ws, cfg, r):
    orch = cfg.get("orchestrator", "")
    for rt, base in (("claude-code", ".claude/skills"), ("codex", ".agents/skills")):
        if rt not in cfg.get("runtimes", []):
            continue
        d = os.path.join(ws, base)
        names = sorted(os.listdir(d)) if os.path.isdir(d) else []
        ok = 0
        for n in names:
            sp = os.path.join(d, n, "SKILL.md")
            if not os.path.exists(sp):
                r.add("FAIL", "S01", f"{base}/{n}/SKILL.md 가 없습니다")
                continue
            fm = frontmatter(read(sp)) or {}
            if fm.get("name") != n or not fm.get("description"):
                r.add("FAIL", "S02", f"{base}/{n}: name≠폴더명 또는 description 누락")
                continue
            ok += 1
        r.add("PASS" if ok else "WARN", "S01", f"{base}: 스킬 {ok}개 정상")
        if orch:
            has = orch in names
            r.add("PASS" if has and orch.endswith("-orchestrator") else "FAIL", "S03",
                  f"{base}: 오케스트레이터 {orch} " + ("있음" if has else "없음"),
                  "오케스트레이터 스킬 이름은 '-orchestrator' 로 끝내고 진입 파일에서 라우팅하세요")


def _commands(node):
    if isinstance(node, dict):
        for k, v in node.items():
            if k == "command" and isinstance(v, str):
                yield v
            else:
                yield from _commands(v)
    elif isinstance(node, list):
        for v in node:
            yield from _commands(v)


def check_hooks(ws, cfg, r):
    configs = []
    if "claude-code" in cfg.get("runtimes", []):
        configs.append(os.path.join(ws, ".claude", "settings.json"))
    if "codex" in cfg.get("runtimes", []):
        configs.append(os.path.join(ws, ".codex", "hooks.json"))
        ct = os.path.join(ws, ".codex", "config.toml")
        if os.path.exists(ct):
            text = read(ct)
            ok = re.search(r"^\s*hooks\s*=\s*true", text, re.M)
            r.add("PASS" if ok else "WARN", "H04", ".codex/config.toml [features] hooks " + ("켜짐" if ok else "꺼짐"))
        else:
            r.add("WARN", "H04", ".codex/config.toml 이 없습니다")
    for p in configs:
        rel = os.path.relpath(p, ws)
        if not os.path.exists(p):
            r.add("WARN", "H01", f"{rel} 가 없습니다 — 규칙이 문서에만 있으면 권고일 뿐입니다")
            continue
        try:
            data = json.loads(read(p))
        except ValueError as e:
            r.add("FAIL", "H02", f"{rel} JSON 오류: {e}")
            continue
        scripts = set()
        for c in _commands(data):
            scripts.update(re.findall(r"scripts/hooks/[\w_]+\.py", c))
        missing = [s for s in scripts if not os.path.exists(os.path.join(ws, s))]
        r.add("FAIL" if missing or not scripts else "PASS", "H03",
              f"{rel}: 훅 스크립트 {len(scripts)}개" + (f", 없는 파일 {missing}" if missing else ""))


def inject(ws, cfg, r):
    """임시 사본에서 결함을 넣고 하네스가 잡는지 확인한다. 원본은 건드리지 않는다."""
    with tempfile.TemporaryDirectory() as tmp:
        dst = os.path.join(tmp, "ws")
        shutil.copytree(ws, dst, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        gate = [sys.executable, os.path.join(dst, "scripts", "work_gate.py")]
        data = hl.read_json(os.path.join(dst, cfg.get("work_file", "work_items.json")))
        item = next((i for i in data["items"] if i.get("deliverable") and not any(c.get("type") == "command" for c in i["checks"])), None)
        if item is None:
            r.add("WARN", "F00", "파일 산출물이 있는 항목이 없어 결함 주입을 건너뜁니다")
        else:
            for it in data["items"]:
                it["state"] = "done" if it["id"] != item["id"] else "active"
                it["depends_on"] = [] if it["id"] == item["id"] else it["depends_on"]
                if it["id"] != item["id"]:
                    it["evidence"] = {"verified_at": "inject", "approved_by": "inject"}
            hl.write_json(os.path.join(dst, cfg.get("work_file", "work_items.json")), data)
            deliv = os.path.join(dst, item["deliverable"].replace("{cycle}", str(cfg.get("current_cycle") or "current")))
            os.makedirs(os.path.dirname(deliv), exist_ok=True)
            with open(deliv, "w", encoding="utf-8") as f:
                f.write("# 초안\n\nTODO 여기에 내용을 채운다\n")
            p = subprocess.run(gate + ["verify", item["id"]], cwd=dst, capture_output=True, text=True)
            r.add("PASS" if p.returncode != 0 else "FAIL", "F01",
                  f"결함 산출물(자리표시자·빈 내용)로 verify {item['id']} → " + ("거부됨" if p.returncode else "통과해버림"),
                  "work_items.json 의 checks 에 no_placeholders·sections·words 같은 검사를 추가하세요")
            if item.get("review_required"):
                rd = os.path.join(dst, cfg.get("review", {}).get("dir", "artifacts/reviews"))
                os.makedirs(rd, exist_ok=True)
                with open(os.path.join(rd, f"{item['id']}.md"), "w", encoding="utf-8") as f:
                    f.write("판정: REQUEST_CHANGES\n")
                ok, _ = _review_only(dst, item)
                r.add("PASS" if not ok else "FAIL", "F02", "반려 리뷰가 있을 때 리뷰 조건 → " + ("거부됨" if not ok else "통과해버림"))
        prot = [q for q in cfg.get("protected_paths", []) if q]
        if prot:
            target = prot[0].rstrip("/") + ("/x.txt" if prot[0].endswith("/") else "")
            ev = json.dumps({"tool_name": "Edit", "tool_input": {"file_path": target}, "cwd": dst})
            p = subprocess.run([sys.executable, os.path.join(dst, "scripts", "hooks", "protect_paths.py")], input=ev,
                               cwd=dst, capture_output=True, text=True)
            r.add("PASS" if p.returncode == 2 else "FAIL", "F03", f"보호 경로 {target} 편집 시도 → " + ("차단" if p.returncode == 2 else "허용됨"))
        ev = json.dumps({"tool_name": "Bash", "tool_input": {"command": "python3 scripts/work_gate.py approve W01 --by agent"}, "cwd": dst})
        p = subprocess.run([sys.executable, os.path.join(dst, "scripts", "hooks", "protect_paths.py")], input=ev,
                           cwd=dst, capture_output=True, text=True)
        r.add("PASS" if p.returncode == 2 else "FAIL", "F04", "에이전트의 approve 실행 → " + ("차단" if p.returncode == 2 else "허용됨"))


def _review_only(dst, item):
    code = ("import sys,json;sys.path.insert(0,'scripts');import harnesslib as hl,work_gate as wg;"
            "d=hl.read_json(hl.path(hl.config()['work_file']));it=[i for i in d['items'] if i['id']==sys.argv[1]][0];"
            "ok,m=wg.review_status(it,hl.config());print(m);sys.exit(0 if ok else 1)")
    p = subprocess.run([sys.executable, "-c", code, item["id"]], cwd=dst, capture_output=True, text=True)
    return p.returncode == 0, p.stdout


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("workspace", nargs="?", default=hl.ROOT)
    ap.add_argument("--inject", action="store_true")
    a = ap.parse_args()
    ws = os.path.realpath(a.workspace)
    r = Report()
    cfg = check_config(ws, r)
    if cfg:
        check_entry(ws, cfg, r)
        check_agents(ws, cfg, r)
        check_skills(ws, cfg, r)
        check_hooks(ws, cfg, r)
        if a.inject:
            inject(ws, cfg, r)
    sys.exit(1 if r.print() else 0)


if __name__ == "__main__":
    main()
