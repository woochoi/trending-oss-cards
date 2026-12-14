#!/usr/bin/env python3
"""Stop 훅: 깨끗한 상태가 아니면 에이전트가 세션을 끝내지 못하게 한다.

- stop_hook_active 가 true 면(이미 한 번 막힌 뒤) 무한 루프를 막기 위해 통과시킨다.
- 막을 때는 stdout 에 {"decision": "block", "reason": ...} (Claude Code·Codex 공통).
"""

import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))


def main():
    try:
        event = json.load(sys.stdin)
    except ValueError:
        event = {}
    proc = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "clean_state.py")], cwd=ROOT,
                          capture_output=True, text=True)
    if proc.returncode == 0:
        return 0
    report = (proc.stdout + proc.stderr).strip()
    if event.get("stop_hook_active"):
        print("WARNING: 깨끗한 상태가 아니지만 이미 한 번 막았으므로 종료를 허용합니다.\n" + report, file=sys.stderr)
        return 0
    print(json.dumps({"decision": "block",
                      "reason": "세션 종료 전 정리가 필요합니다. 아래를 해결한 뒤 다시 마무리하세요.\n" + report},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
