#!/usr/bin/env bash
# init.sh — 세션 시작 루틴: 규칙 확인 → 상태 → 다음 작업
set -uo pipefail
cd "$(dirname "$0")"
echo '== 준비: python3 tools/check_env.py'
python3 tools/check_env.py || { echo 'FIX: 준비 명령 실패 — 위 오류를 해결하세요'; exit 1; }
python3 scripts/work_gate.py check || exit 1
echo
python3 scripts/work_gate.py status
echo
python3 scripts/work_gate.py next
echo
echo '== PROGRESS 다음 단계'
awk '/^## 다음 단계/{f=1;next} /^## /{f=0} f' PROGRESS.md
