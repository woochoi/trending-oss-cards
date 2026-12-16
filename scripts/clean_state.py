#!/usr/bin/env python3
"""clean_state — 세션을 끝내도 되는 '깨끗한 상태'인지 검사한다 (Stop 훅이 호출).

검사
  1. 작업 목록 규칙 (work_gate check)
  2. 완료 항목 회귀 없음 (verify-all)
  3. 산출물 폴더에 자리표시자(TODO 등)가 남은 완료 산출물 없음 → verify-all 이 대신 확인
  4. 코드가 있다면 디버그 흔적 없음 (harness.json debug_markers, scripts/ 제외)
  5. 진행 기록(PROGRESS.md)이 최근 변경된 산출물보다 새로움

사용법: python3 scripts/clean_state.py [--skip-progress]
"""

import argparse
import os
import subprocess
import sys
from fnmatch import fnmatch

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import harnesslib as hl  # noqa: E402

SKIP_DIRS = {".git", "scripts", "node_modules", "__pycache__", ".venv", "venv", "artifacts", ".claude", ".codex", ".agents"}
CODE_EXT = (".py", ".js", ".ts", ".go", ".rb", ".java")

# 도구가 자동으로 쓰는 실행 기록·수집 결과 — 에이전트 작업이 아니므로 PROGRESS 신선도 비교에서 뺀다
# (백그라운드 수집이 packets 를 계속 쓰거나 run_daily 가 cost.jsonl 을 쓸 때 Stop 훅이 헛되이 막는 것 방지)
AUTO_PATTERNS = ("runs/*/trace.jsonl", "runs/*/cost.jsonl", "runs/*/agent_logs/*", "runs/*/render.json",
                 "runs/*/report.html",  # report_run 이 매번 다시 만든다 (run_daily 루프마다)
                 "runs/*/live.html", "runs/*/live.html.tmp", "runs/*/live_run.json",  # 실시간 상태 페이지 (trace 마다)
                 "episodes/*_oss-trending/index.html",  # report_run 이 build_episode_page 로 매번 다시 만든다
                 "runs/*/radar/*.json", "runs/*/radar/packets/*")
# 위 패턴에 걸려도 에이전트가 직접 쓰는 산출물은 계속 비교한다
AGENT_WRITTEN = ("runs/*/radar/agent_review.json", "runs/*/radar/review_parts/*")


def is_auto(fp):
    rel = os.path.relpath(fp, hl.ROOT).replace(os.sep, "/")
    if any(fnmatch(rel, k) for k in AGENT_WRITTEN):
        return False
    return any(fnmatch(rel, p) for p in AUTO_PATTERNS)


def run_gate(*args):
    p = subprocess.run([sys.executable, hl.path("scripts", "work_gate.py"), *args], cwd=hl.ROOT,
                       capture_output=True, text=True)
    return p.returncode == 0, (p.stdout + p.stderr).strip()


def newest(dirs):
    best, best_path = 0.0, None
    for d in dirs:
        full = hl.path(d)
        if not os.path.isdir(full):
            continue
        for base, subdirs, files in os.walk(full):
            subdirs[:] = [s for s in subdirs if s not in SKIP_DIRS]
            for fn in files:
                if fn.startswith(".") or fn.endswith(".pyc"):
                    continue
                fp = os.path.join(base, fn)
                if is_auto(fp):
                    continue
                m = os.path.getmtime(fp)
                if m > best:
                    best, best_path = m, fp
    return best, best_path


def debug_traces(cfg):
    hits = []
    for base, subdirs, files in os.walk(hl.ROOT):
        subdirs[:] = [s for s in subdirs if s not in SKIP_DIRS]
        for fn in files:
            if not fn.endswith(CODE_EXT):
                continue
            fp = os.path.join(base, fn)
            with open(fp, encoding="utf-8", errors="replace") as f:
                for n, line in enumerate(f, 1):
                    if any(m in line for m in cfg.get("debug_markers", [])):
                        hits.append(f"{os.path.relpath(fp, hl.ROOT)}:{n}: {line.strip()[:80]}")
    return hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-progress", action="store_true")
    a = ap.parse_args()
    cfg = hl.config()
    problems = []

    ok, out = run_gate("check")
    if not ok:
        problems.append("작업 목록 규칙 위반:\n" + out)
    ok, out = run_gate("verify-all")
    if not ok:
        problems.append("완료 항목 회귀:\n" + out)
    hits = debug_traces(cfg)
    if hits:
        problems.append("디버그 흔적이 남아 있습니다:\n  " + "\n  ".join(hits[:10]))
    if not a.skip_progress:
        prog = hl.path(cfg["progress_file"])
        latest, latest_path = newest(cfg.get("outputs_dirs", []) + cfg.get("watch_dirs", []))
        if not os.path.exists(prog):
            problems.append(f"{cfg['progress_file']} 가 없습니다 — 다음 세션이 이어받을 기록이 없습니다")
        elif latest and os.path.getmtime(prog) + 1 < latest:
            problems.append(f"{cfg['progress_file']} 가 최근 변경({os.path.relpath(latest_path, hl.ROOT)})보다 오래됐습니다 — "
                            "무엇을 했고 다음에 무엇을 할지 갱신하세요")

    if problems:
        print("NOT CLEAN\n- " + "\n- ".join(problems))
        print("FIX: 위 항목을 정리한 뒤 다시 마무리하세요. 기준 파일(보호 경로)은 고치지 말고, 막혔다면 사람에게 보고하세요.")
        sys.exit(1)
    print("CLEAN")


if __name__ == "__main__":
    main()
