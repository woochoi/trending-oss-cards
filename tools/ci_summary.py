#!/usr/bin/env python3
"""ci_summary — GitHub Actions 실행 요약(Markdown)을 표준 출력으로 낸다. 워크플로가 $GITHUB_STEP_SUMMARY 에 붙인다.

입력  harness.json(현재 주기) · work_items.json(상태) · runs/<c>/cost.jsonl(호출별 시간·비용) · runs/<c>/radar/status.json(수집)
출력  주기·항목 상태 표 · 에이전트 호출별 시간·턴·비용 표 · 다음 할 일(승인 대기면 approve 워크플로 안내)
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(path, default=None):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def main():
    cur = str((load(os.path.join(ROOT, "harness.json"), {}) or {}).get("current_cycle", "") or "-")
    items = (load(os.path.join(ROOT, "work_items.json"), {}) or {}).get("items", [])
    print(f"## 하네스 실행 요약 — 주기 {cur}\n")
    print("| 항목 | 제목 | 상태 |\n| --- | --- | --- |")
    for it in items:
        print(f"| {it['id']} | {it.get('title', '')} | {it.get('state', '-')} |")
    st = load(os.path.join(ROOT, "runs", cur, "radar", "status.json"), {}) or {}
    if st:
        print(f"\n수집: {st.get('collect_seconds', '-')}초 · 이력 이어받기 {st.get('history_from') or '없음'}"
              f"{' (이력 끊김)' if st.get('history_broken') else ''}")
    rows, total = [], 0.0
    path = os.path.join(ROOT, "runs", cur, "cost.jsonl")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                c = r.get("total_cost_usd") or 0
                total += c
                rows.append(f"| {r.get('ts', '')[11:19]} | {r.get('item', '')} | {round((r.get('duration_ms') or 0) / 60000, 1)}분 "
                            f"| {r.get('num_turns', '-')} | ${c:.3f} | {'오류' if r.get('is_error') else 'OK'} |")
    if rows:
        print("\n### 에이전트 호출 (cost.jsonl)\n| 시각 | 항목 | 시간 | 턴 | 비용 | 결과 |\n| --- | --- | --- | --- | --- | --- |")
        print("\n".join(rows))
        print(f"\n누적 비용: **${total:.2f}**")
    waiting = [it for it in items if it.get("state") == "awaiting_approval"]
    if waiting:
        w = waiting[0]
        print(f"\n### 사람 승인 대기: {w['id']} {w.get('title', '')}\n결과 화면(GitHub Pages)에서 확인한 뒤 "
              f"Actions → **approve** → item={w['id']} 로 실행하세요.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
