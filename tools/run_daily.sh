#!/usr/bin/env bash
# run_daily.sh — 하루치 카드뉴스 루프 실행 (자세한 동작: python3 tools/run_daily.py --help)
#   ./tools/run_daily.sh            # 오늘(한국 시간) 주기
#   ./tools/run_daily.sh 261215     # 특정 주기 이어서 (승인 후 다시 실행할 때)
set -uo pipefail
cd "$(dirname "$0")/.."
exec python3 tools/run_daily.py "$@"
