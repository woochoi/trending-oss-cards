"""harnesslib — 생성된 하네스의 모든 스크립트가 공유하는 작은 라이브러리 (표준 라이브러리만 사용).

- ROOT: 프로젝트 루트 (scripts/ 의 부모)
- config(): harness.json (프로젝트별 규칙: 보호 경로, 산출물 폴더, 자리표시자 표식 등)
- fail(): 에이전트가 읽고 바로 고칠 수 있는 WHAT / WHY / FIX 오류
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))

DEFAULT_CONFIG = {
    "work_file": "work_items.json",
    "progress_file": "PROGRESS.md",
    "outputs_dirs": ["outputs"],
    "watch_dirs": [],
    "protected_paths": ["inputs/", "rubric.md", "work_items.json", "harness.json"],
    "placeholder_markers": ["TODO", "TBD", "FIXME", "{{", "[작성 필요]", "[TBD]"],
    "debug_markers": ["breakpoint()", "pdb.set_trace", "print(\"DEBUG"],
    "review": {"dir": "artifacts/reviews", "approve_token": "판정: APPROVE"},
    "checks_dir": "artifacts/checks",
    "approval_gates": [],
    "current_cycle": None,
}


def fail(what, why, fix, code=1):
    print(f"ERROR: {what}\nWHY:   {why}\nFIX:   {fix}", file=sys.stderr)
    sys.exit(code)


def path(*parts):
    return os.path.join(ROOT, *parts)


def config():
    cfg = dict(DEFAULT_CONFIG)
    p = path("harness.json")
    if os.path.exists(p):
        try:
            with open(p, encoding="utf-8") as f:
                cfg.update(json.load(f))
        except json.JSONDecodeError as e:
            fail(f"harness.json 을 읽을 수 없습니다 ({e})", "하네스 규칙 파일이 깨지면 모든 검사가 기본값으로 돌아갑니다",
                 "git diff harness.json 으로 확인하고 되돌리세요")
    return cfg


def read_json(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def write_json(p, data):
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, p)


def render(text, cfg=None):
    """산출물 경로의 {cycle} 을 현재 주기로 바꾼다 (주간 보고서처럼 반복되는 일)."""
    cfg = cfg or config()
    cycle = cfg.get("current_cycle") or "current"
    return text.replace("{cycle}", str(cycle)) if isinstance(text, str) else text
