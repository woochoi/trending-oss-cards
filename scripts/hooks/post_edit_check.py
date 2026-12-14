#!/usr/bin/env python3
"""PostToolUse 훅: 방금 편집한 파일이 최소한 '읽히는' 형식인지 즉시 확인한다.

- .py → 문법 검사, .json → JSON 파싱. 실패하면 종료 코드 2 + 이유 (에이전트가 바로 고친다).
"""

import json
import os
import py_compile
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))


def main():
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0
    tin = event.get("tool_input") or {}
    p = tin.get("file_path") or tin.get("path") if isinstance(tin, dict) else None
    if not p:
        return 0
    full = os.path.join(event.get("cwd") or ROOT, p)
    if not os.path.exists(full):
        return 0
    try:
        if full.endswith(".py"):
            py_compile.compile(full, doraise=True)
        elif full.endswith(".json"):
            with open(full, encoding="utf-8") as f:
                json.load(f)
    except (py_compile.PyCompileError, ValueError) as e:
        print(f"BLOCKED: {p} 형식 오류\nWHY: 깨진 파일은 다음 단계 전체를 멈춥니다\nFIX: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
