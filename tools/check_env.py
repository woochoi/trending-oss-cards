#!/usr/bin/env python3
"""check_env — 세션 시작(./init.sh) 때 실행 환경을 점검한다.

필수(없으면 종료 코드 1): 수집기(tools/oss_radar.py), 규칙(rules/*.md), 디자인 원본(inputs/design/styles/card.css)
권장(경고만): SkillSpector, gh 로그인, 렌더용 .venv Playwright, claude CLI(run_daily 용)
"""
import os
import shutil
import subprocess
import sys

from _common import p

ok = True


def need(path, fix):
    global ok
    if os.path.exists(p(path)):
        print(f"OK   {path}")
    else:
        ok = False
        print(f"FAIL {path} 없음\n     FIX: {fix}")


def want(cond, label, fix):
    print(("OK   " if cond else "WARN ") + label + ("" if cond else f"\n     FIX: {fix}"))


INSTALL = "프로젝트에 들어 있어야 하는 기준 파일입니다 — git clone 으로 다시 받거나 docs/SETUP.md 를 확인하세요 (보호 경로라 에이전트는 만들지 않음)"
need("tools/oss_radar.py", INSTALL)
for r in ("discover", "verify", "adopt", "dashboard"):
    need(f"rules/{r}.md", INSTALL)
need("inputs/design/styles/card.css", INSTALL)

want(shutil.which("skillspector") is not None, "SkillSpector", "brew install skillspector")
gh = shutil.which("gh")
want(bool(gh) and subprocess.run([gh, "auth", "status"], capture_output=True).returncode == 0,
     "gh 로그인 (GitHub 검색 API 토큰)", "gh auth login")
venv_py = p(".venv", "bin", "python")
has_pw = os.path.exists(venv_py) and subprocess.run([venv_py, "-c", "import playwright"], capture_output=True).returncode == 0
want(has_pw, ".venv Playwright (W05 PNG 렌더)", "docs/SETUP.md 의 Playwright 설치 3줄")
want(shutil.which("claude") is not None, "claude CLI (tools/run_daily.sh)", "대화형 세션만 쓸 거면 무시해도 됨")
sys.exit(0 if ok else 1)
