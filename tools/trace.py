#!/usr/bin/env python3
"""trace — 도구 호출 하나를 runs/{cycle}/trace.jsonl 에 기록한다 (관찰 가능성).

언제: 모든 도구 호출(수집·검사·렌더·파일 작성) 직후. 에이전트가 '왜' 그 도구를 불렀고 무엇을 받았는지 남긴다.
입력:  python3 tools/trace.py <작업ID> <도구> "<결과 요약>" [--why "<호출 이유>"] [--status ok|fail|retry] [--ms 1234] [--cycle YYMMDD]
출력:  trace.jsonl 한 줄 {ts, cycle, step, tool, why, status, summary, duration_ms}
실패:  기록에 실패해도 종료 코드 0 (작업을 막지 않음, 경고만 출력)
"""
import argparse
import sys

from _common import current_cycle, trace


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", help="작업 항목 ID (W01~W05) 또는 단계 이름")
    ap.add_argument("tool", help="호출한 도구 이름 (collect, check_stage, render_png, Write …)")
    ap.add_argument("summary", help="받은 결과 한 줄 요약")
    ap.add_argument("--why", default="", help="이 도구를 부른 이유")
    ap.add_argument("--status", default="ok", choices=["ok", "fail", "retry", "skip"])
    ap.add_argument("--ms", type=int, help="소요 시간(ms)")
    ap.add_argument("--cycle")
    a = ap.parse_args()
    cycle = current_cycle(a.cycle)
    trace(cycle, a.step, a.tool, a.summary, why=a.why, status=a.status, duration_ms=a.ms)
    print(f"trace: {a.step} {a.tool} {a.status}")
    try:  # 실시간 상태 페이지(runs/{cycle}/live.html)도 갱신 — 관찰용, 실패해도 기록은 이미 됐다
        from live_status import build as build_live
        build_live(cycle)
    except Exception as e:  # noqa: BLE001
        print(f"WARN: live.html 갱신 실패: {e}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
