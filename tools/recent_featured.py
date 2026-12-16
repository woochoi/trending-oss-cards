#!/usr/bin/env python3
"""recent_featured — 최근 N일 안에 카드로 소개한 레포 목록 (W03 선정의 '최근 소개 제외' 규칙용, 읽기 전용).

언제  W03 선정 전에 topic-selection 스킬이 부른다. 사람이 직접 확인할 때도 쓴다.
입력  --cycle YYMMDD (기본: harness.json 의 current_cycle), --days N (기본 7)
      지난 주기들의 runs/<YYMMDD>/plan.md '## 선정' 표 첫 칸(owner/repo) — 오늘 주기와 그 이후 주기는 보지 않는다
      runs/<cycle>/radar/candidates.json 이 있으면 오늘 판정·+1일을 함께 붙인다
출력  표준 출력: 사람이 읽는 표 (기본) 또는 --json
      [{"repo", "last_cycle", "times", "today_decision", "today_gain_1d"}]  (최근 소개 순)
실패  plan.md 가 없거나 표를 못 읽은 주기는 건너뛰고 stderr 에 알린다. 지난 주기가 하나도 없으면 빈 목록(종료 0)
"""
import argparse
import datetime as dt
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_RE = re.compile(r"([A-Za-z0-9][A-Za-z0-9_.-]*/[A-Za-z0-9_.-]+)")


def cycle_date(c):
    try:
        return dt.datetime.strptime(c, "%y%m%d").date()
    except ValueError:
        return None


def load(path, default=None):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def picked_repos(plan_path):
    """plan.md '## 선정' 절 표의 레포 칸(첫 칸)에서 owner/repo 를 뽑는다"""
    text = open(plan_path, encoding="utf-8").read()
    m = re.search(r"^## 선정\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not m:
        return []
    repos = []
    for line in m.group(1).splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not cells or cells[0] in ("레포", "") or set(cells[0]) <= set("-: "):
            continue
        found = REPO_RE.search(cells[0].replace("`", ""))
        if found:
            repos.append(found.group(1).rstrip("."))
    return repos


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--cycle", help="기준 주기 YYMMDD (기본: harness.json current_cycle)")
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    cycle = a.cycle or str((load(os.path.join(ROOT, "harness.json"), {}) or {}).get("current_cycle", ""))
    today = cycle_date(cycle)
    if not today:
        print(f"ERROR: 주기 '{cycle}' 를 읽을 수 없습니다 (YYMMDD)\nFIX:   --cycle 261217 처럼 지정하세요", file=sys.stderr)
        return 1

    seen = {}
    for plan in sorted(glob.glob(os.path.join(ROOT, "runs", "*", "plan.md"))):
        c = os.path.basename(os.path.dirname(plan))
        d = cycle_date(c)
        if not d or not (0 < (today - d).days <= a.days):
            continue
        repos = picked_repos(plan)
        if not repos:
            print(f"WARN: runs/{c}/plan.md 에서 '## 선정' 표를 읽지 못해 건너뜀", file=sys.stderr)
            continue
        for r in repos:
            e = seen.setdefault(r.lower(), {"repo": r, "last_cycle": c, "times": 0})
            e["times"] += 1
            if c > e["last_cycle"]:
                e["last_cycle"] = c

    cands = load(os.path.join(ROOT, "runs", cycle, "radar", "candidates.json"))
    rows = (cands.get("rows") if isinstance(cands, dict) else cands) or []
    cmap = {str(r.get("full_name") or r.get("repo") or "").lower(): r for r in rows}
    out = sorted(seen.values(), key=lambda e: (e["last_cycle"], e["repo"]), reverse=True)
    for e in out:
        row = cmap.get(e["repo"].lower(), {})
        e["today_decision"] = row.get("decision")
        e["today_gain_1d"] = row.get("gain_1d")

    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=1))
        return 0
    print(f"최근 {a.days}일 소개 레포 (기준 주기 {cycle}, {len(out)}개) — 오늘 레포 카드(03~06)에서 제외")
    if not out:
        print("  (없음)")
    for e in out:
        if cands is None:
            today_s = "오늘 판정 전 (finalize 전)"
        elif e["today_gain_1d"] is not None:
            today_s = f"오늘 {e['today_decision']} · +1일 {e['today_gain_1d']:,}"
        else:
            today_s = f"오늘 {e['today_decision'] or '후보 아님'}"
        print(f"  {e['repo']:<45} 마지막 소개 {e['last_cycle']} ({e['times']}회) · {today_s}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
