#!/usr/bin/env python3
"""check_stage — 작업 항목별 결정적 검사 (work_items.json 의 command 검사가 부른다).

언제  python3 scripts/check_deliverable.py <ID> 가 자동으로 부른다. 직접 돌려 원인을 볼 때도 쓴다.
입력  python3 tools/check_stage.py collect|drilldown|plan|cards|render [--cycle YYMMDD]
출력  검사마다 'PASS …' / 'FAIL …' 한 줄 + FIX. FAIL 이 하나라도 있으면 종료 코드 1
원칙  숫자·판정의 정답은 runs/{cycle}/radar/candidates.json 하나다. 여기서 못 찾는 숫자는 카드에 쓸 수 없다.
      레포 이름 비교는 대소문자를 무시한다. 카드 텍스트는 HTML 엔티티를 풀고 태그를 뺀 '보이는 글자'로 본다.
"""
import argparse
import glob
import html as htmllib
import json
import os
import re
import struct
import sys

from _common import (VERDICT_CAUTION, VERDICTS_ALLOWED, VERDICTS_FORBIDDEN, current_cycle, episode_dir,
                     load_json, p, radar_dir, run_dir)

# owner/repo — 앞이 도메인·경로 조각이 아니고, 뒤에 한글 조사가 붙어도 잡힌다
REPO_RE = re.compile(r"(?<![A-Za-z0-9._/-])([A-Za-z0-9][A-Za-z0-9-]{0,38})/([A-Za-z0-9._-]*[A-Za-z0-9_-])")
GH_URL_RE = re.compile(r"github\.com/([A-Za-z0-9][A-Za-z0-9-]{0,38})/([A-Za-z0-9._-]*[A-Za-z0-9_-])")
NUM = r"\d[\d,]*(?:\.\d+)?\s*(?:k|K|천|만)?"
# '+1일 +1,234' · '+7일: 쌓는 중' · '+30일 1.2k'
LABELED_RE = re.compile(r"[+＋]\s?(1|7|30)\s*일\s*[:：]?\s*(쌓는\s*중|기준치\s*쌓는\s*중|[+＋]?\s?" + NUM + r")")
# 라벨 없는 '+1,234' — 앞이 글자·숫자·'+' 가 아니고, 뒤가 '일'·숫자·소수점 이어짐이 아님
BARE_RE = re.compile(r"(?<![A-Za-z0-9+＋])[+＋]\s?(" + NUM + r")(?!\s*일)(?![\d,]|\.\d)")
GAIN_KEY = {"1": "gain_1d", "7": "gain_7d", "30": "gain_30d"}
FIT = {"적합", "부분", "부적합"}
RISK = {"낮음", "중간", "높음"}
CDN_OK = re.compile(r"^https?://(cdn\.jsdelivr\.net|fonts\.googleapis\.com|fonts\.gstatic\.com)/")


class Report:
    def __init__(self):
        self.lines, self.failed = [], 0

    def ok(self, msg):
        self.lines.append(f"PASS {msg}")

    def fail(self, msg, fix):
        self.failed += 1
        self.lines.append(f"FAIL {msg}\n     FIX: {fix}")

    def check(self, cond, msg, fix):
        (self.ok(msg) if cond else self.fail(msg, fix))
        return cond

    def done(self, stage):
        print("\n".join(self.lines))
        print(f"== {stage}: {'FAIL ' + str(self.failed) if self.failed else 'PASS'}")
        return 1 if self.failed else 0


# ── 공용 ────────────────────────────────────────────────────────────────

def section(text, title):
    """'## title' 로 시작하는 절 본문 (다음 ## 전까지)"""
    m = re.search(rf"^##\s*{re.escape(title)}[^\n]*\n(.*?)(?=^##\s|\Z)", text or "", re.M | re.S)
    return m.group(1) if m else None


def md_table(block):
    """첫 Markdown 표 → (헤더, [행]) (구분선 제외)"""
    rows = [l.strip() for l in (block or "").splitlines() if l.strip().startswith("|")]
    rows = [r for r in rows if not re.match(r"^\|[\s:|-]+\|$", r)]
    if not rows:
        return [], []
    cells = [[c.strip() for c in r.strip("|").split("|")] for r in rows]
    return cells[0], cells[1:]


def norm_header(h):
    return re.sub(r"\*|`|\(.*?\)|（.*?）", "", h).strip()


def repo_in(cell, lower_map):
    """칸에서 owner/repo 를 찾아 candidates 의 정식 이름으로 (대소문자 무시). 모르는 이름이면 그대로"""
    text = (cell or "").replace("`", "").replace("*", "")
    found = [f"{m.group(1)}/{m.group(2)}" for m in GH_URL_RE.finditer(text)]
    found += [f"{m.group(1)}/{m.group(2)}" for m in REPO_RE.finditer(text)]
    for name in found:
        name = name.rstrip(".")
        if name.lower() in lower_map:
            return lower_map[name.lower()]
    return found[0].rstrip(".") if found else None


def to_num(s):
    m = re.search(r"(\d[\d,]*(?:\.\d+)?)\s*(k|K|천|만)?", s)
    if not m:
        return None
    return float(m.group(1).replace(",", "")) * {"k": 1e3, "K": 1e3, "천": 1e3, "만": 1e4}.get(m.group(2) or "", 1)


def close(v, target):
    return target is not None and v is not None and abs(v - target) <= max(1, abs(target) * 0.05)


def gain_ok(cell, value):
    """표의 증가량 칸이 candidates.json 값과 맞는가 (None 이면 '쌓는 중'/'-' 이고 숫자가 없어야 함)"""
    n = to_num(cell)
    if value is None:
        return n is None and bool(re.search(r"쌓는|기준치|^\s*[-—]\s*$|n/?a", cell, re.I))
    return close(n, value)


def visible(page):
    t = re.sub(r"<(style|script)\b.*?</\1>", " ", page, flags=re.S | re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    return htmllib.unescape(t)


def load_cands(cycle):
    data = load_json(os.path.join(radar_dir(cycle), "candidates.json"))
    if data is None:
        return None, None
    cmap = {r["repo"]: r for r in data.get("rows", [])}
    return cmap, {k.lower(): k for k in cmap}


def selected_repos(cycle, lower_map):
    text = open(os.path.join(run_dir(cycle), "plan.md"), encoding="utf-8").read()
    _, rows = md_table(section(text, "선정"))
    out = []
    for r in rows:
        name = repo_in(r[0], lower_map) if r else None
        if name and name in lower_map.values() and name not in out:
            out.append(name)
    return out


# ── 단계별 ──────────────────────────────────────────────────────────────

def st_collect(cycle, R):
    d = radar_dir(cycle)
    q = load_json(os.path.join(d, "review_queue.json"))
    col = load_json(os.path.join(d, "collected.json"))
    st = load_json(os.path.join(d, "status.json"), {}) or {}
    if not R.check(isinstance(q, list), "review_queue.json 이 목록", "W01: python3 tools/radar_step.py collect 를 다시 실행"):
        return
    R.check(len(q) <= 8, f"드릴다운 큐 {len(q)}개 ≤ 8 (rules/dashboard.md)", "--review-n 8 이하로 수집")
    missing = [x.get("packet") for x in q if not os.path.exists(os.path.join(d, x.get("packet", "")))]
    R.check(not missing, f"패킷 파일 {len(q)}개 존재", f"없는 패킷: {missing[:3]} — collect 를 --force 로 다시 실행")
    R.check(col is not None and len(col.get("rows", [])) <= 25,
            f"평가 {len((col or {}).get('rows', []))}개 ≤ 25", "--max-eval 25 이하로 수집")
    R.check(os.path.exists(os.path.join(d, "history.partial.json")), "history.partial.json 존재", "collect 가 끝까지 돌았는지 확인")
    R.check(st.get("collect_exit") == 0, "status.json: collect 정상 종료(exit 0)",
            "python3 tools/radar_step.py collect 로 수집 (직접 oss_radar.py 를 부르지 않는다)")
    R.check("history_broken" in st, "status.json 에 이력 상태 기록 ("
            + ("이력 끊김" if st.get("history_broken") else f"이력 {st.get('history_from')}") + ")",
            "python3 tools/radar_step.py collect 로 수집")


def st_drilldown(cycle, R):
    d = radar_dir(cycle)
    q = load_json(os.path.join(d, "review_queue.json")) or []
    rv = load_json(os.path.join(d, "agent_review.json"))
    if not R.check(isinstance(rv, list), "agent_review.json 이 목록", '[{"repo","fit","issue_risk","note"}] 형식으로 쓰기'):
        return
    queue = [x["repo"] for x in q]
    got = [x.get("repo") for x in rv if isinstance(x, dict)]
    R.check(sorted(set(got)) == sorted(set(queue)) and len(got) == len(set(got)) == len(rv),
            f"큐 {len(queue)}개 레포와 판정 {len(got)}개가 1:1",
            f"빠짐 {sorted(set(queue) - set(got))} · 큐에 없음 {sorted(set(got) - set(queue))} · 중복 {len(got) - len(set(got))}")
    bad = []
    for x in rv:
        if not isinstance(x, dict):
            bad.append(str(x)[:40]); continue
        if x.get("fit") not in FIT or x.get("issue_risk") not in RISK or len(str(x.get("note", "")).strip()) < 15:
            bad.append(x.get("repo"))
    R.check(not bad, "fit∈{적합,부분,부적합} · issue_risk∈{낮음,중간,높음} · note 15자 이상", f"고칠 레포: {bad}")


def st_plan(cycle, R):
    cmap, lower = load_cands(cycle)
    if not R.check(cmap is not None, "candidates.json 존재 (finalize 완료)", "python3 tools/radar_step.py finalize (W02 승인 후)"):
        return
    text = open(os.path.join(run_dir(cycle), "plan.md"), encoding="utf-8").read()
    header, rows = md_table(section(text, "선정"))
    if not R.check(bool(rows), "'## 선정' 절에 표가 있음", "plan.md 에 '## 선정' 표(레포 | 판정 | +1일 | +7일 | …)를 쓴다"):
        return
    hdr = [norm_header(h) for h in header]
    need = ["레포", "판정", "+1일", "+7일"]
    R.check(all(h in hdr for h in need), f"선정 표 헤더에 {need}", f"헤더를 정확히 `| 레포 | 판정 | +1일 | +7일 | 관련도 | 겹치는 내 작업 | 한 줄 이유 |` 로 (지금: {header})")
    idx = {h: i for i, h in enumerate(hdr)}
    picks = [(repo_in(r[0], lower), r) for r in rows]
    unparsed = [r[0] for n, r in picks if not n]
    R.check(not unparsed, "모든 선정 행의 레포 칸이 owner/repo", f"레포를 읽을 수 없는 행: {unparsed}")
    names = [n for n, _ in picks if n]
    R.check(3 <= len(set(names)) <= 5 and len(names) == len(set(names)), f"선정 {len(set(names))}개 (3~5, 중복 없음)",
            "3~5개를 고른다. 3개 미만이면 멈추고 사람에게 보고")
    unknown = [n for n in names if n not in cmap]
    R.check(not unknown, "선정 레포가 모두 candidates.json 에 있음", f"candidates.json 에 없는 레포: {unknown}")
    forbidden = [n for n in names if cmap.get(n, {}).get("decision") in VERDICTS_FORBIDDEN]
    R.check(not forbidden, "차단·제외 레포 0개", f"빼야 할 레포: {forbidden}")
    other = [n for n in names if n in cmap and cmap[n].get("decision") not in VERDICTS_ALLOWED + (VERDICT_CAUTION,)]
    R.check(not other, "판정이 편입 후보·관찰·보류 중 하나", f"판정 확인: {other}")
    held = [n for n in names if cmap.get(n, {}).get("decision") == VERDICT_CAUTION]
    available = sum(1 for r in cmap.values() if r.get("decision") in VERDICTS_ALLOWED)
    R.check(not held or available < 3, f"보류는 편입 후보·관찰이 3개 미만일 때만 보충 (가능 {available}개)",
            f"보류 {held} 대신 편입 후보·관찰에서 고른다")
    mism, caution = [], []
    for n, r in picks:
        row = cmap.get(n)
        if not row:
            continue
        for col, key in (("+1일", "gain_1d"), ("+7일", "gain_7d"), ("+30일", "gain_30d")):
            i = idx.get(col)
            if i is not None and i < len(r) and not gain_ok(r[i], row.get(key)):
                mism.append(f"{n} {col}: 표 '{r[i]}' ≠ {row.get(key) if row.get(key) is not None else '쌓는 중'}")
        i = idx.get("판정")
        if i is not None and i < len(r):
            cell = r[i]
            verdict = re.sub(r"[()（）\s]|주의", "", cell)
            if verdict != row.get("decision", "").replace(" ", ""):
                mism.append(f"{n} 판정: 표 '{cell}' ≠ {row.get('decision')}")
            if row.get("decision") == VERDICT_CAUTION and "주의" not in cell:
                caution.append(n)
    R.check(not caution, "보류 레포의 판정 칸에 '주의' 표기", f"'보류(주의)' 로 쓸 레포: {caution}")
    R.check(not mism, "선정 표의 판정·증가량 = candidates.json", "; ".join(mism[:5]))
    R.check(section(text, "카드 구성") is not None, "'## 카드 구성' 절 존재", "카드 6~8장 구성을 쓴다")


def card_files(cycle):
    return sorted(f for f in glob.glob(os.path.join(episode_dir(cycle), "*.html"))
                  if re.match(r"^\d\d-[a-z0-9-]+\.html$", os.path.basename(f)))


def short(name):
    return name.split("/", 1)[1]


def word_in(word, text):
    return re.search(rf"(?<![A-Za-z0-9_-]){re.escape(word)}(?![A-Za-z0-9_-])", text, re.I) is not None


def st_cards(cycle, R):
    cmap, lower = load_cands(cycle)
    cmap, lower = cmap or {}, lower or {}
    ep = episode_dir(cycle)
    files = card_files(cycle)
    R.check(6 <= len(files) <= 8, f"카드 HTML {len(files)}장 (6~8, 파일명 NN-slug.html)", f"{os.path.relpath(ep, p())}/ 에 01-cover.html … 형식으로")
    nums_seen = [int(os.path.basename(f)[:2]) for f in files]
    R.check(nums_seen == list(range(1, len(files) + 1)), "카드 번호가 01부터 빈틈없이 이어짐", f"현재 번호: {nums_seen}")
    raw = {os.path.basename(f): open(f, encoding="utf-8").read() for f in files}
    vis = {n: visible(t) for n, t in raw.items()}
    structure = [n for n, t in raw.items()
                 if "inputs/design/styles/card.css" not in t or not re.search(r"class=[\"'][^\"']*\bcard\b", t) or "page-number" not in t]
    R.check(not structure, "모든 카드가 inputs/design/styles/card.css · .card · .page-number 사용",
            f"고칠 카드: {structure} (CSS 는 ../../inputs/design/styles/card.css)")
    external = []
    for n, t in raw.items():
        urls = re.findall(r"<(?:img|script|iframe|source|video|audio)\b[^>]*\bsrc\s*=\s*[\"'](https?://[^\"']+)", t, re.I)
        urls += re.findall(r"<link\b[^>]*\bhref\s*=\s*[\"'](https?://[^\"']+)", t, re.I)
        urls += re.findall(r"url\(\s*[\"']?(https?://[^\"')]+)", t, re.I)
        if any(not CDN_OK.match(u) for u in urls):
            external.append(n)
    R.check(not external, "외부 이미지·스크립트 없음 (폰트 CDN 제외, 링크 <a> 는 허용)", f"외부 자원을 불러오는 카드: {external}")
    try:
        picks = selected_repos(cycle, lower)
    except FileNotFoundError:
        picks = []
    all_vis = "\n".join(vis.values()).lower()
    missing = [r for r in picks if r.lower() not in all_vis]
    R.check(bool(picks) and not missing, f"선정 레포 {len(picks)}개가 모두 카드 글자로 등장 (owner/repo)",
            f"카드에 보이지 않는 레포: {missing or 'plan.md 선정 표 확인'}")
    content_path = os.path.join(ep, "content.md")
    content = open(content_path, encoding="utf-8").read() if os.path.exists(content_path) else ""
    pick_shorts = {short(r).lower() for r in picks}
    banned = []
    for r, row in cmap.items():
        if row.get("decision") not in VERDICTS_FORBIDDEN or r in picks:
            continue
        hay = all_vis + "\n" + content.lower()
        if r.lower() in hay:
            banned.append(r)
        elif row.get("decision") == "차단" and len(short(r)) >= 5 and short(r).lower() not in pick_shorts and word_in(short(r), hay):
            banned.append(f"{r}(짧은 이름)")
    R.check(not banned, "차단·제외 레포가 카드·캡션에 0개 (대소문자·짧은 이름 포함)", f"빼야 할 레포: {banned}")

    wrong, caution_missing = [], []
    all_gains = [v for r in picks for v in (cmap[r].get("gain_1d"), cmap[r].get("gain_7d"), cmap[r].get("gain_30d")) if v is not None]
    for n, t in vis.items():
        low = t.lower()
        mentions = sorted((low.find(r.lower()), r) for r in picks if r.lower() in low)

        def owner_at(pos):
            before = [r for i, r in mentions if i <= pos]
            if before:
                return before[-1]
            return mentions[0][1] if len(mentions) == 1 else None

        spans = []
        for m in LABELED_RE.finditer(t):
            spans.append(m.span())
            repo = owner_at(m.start())
            key = GAIN_KEY[m.group(1)]
            val = m.group(2)
            if repo is None:
                if to_num(val) is not None and not any(close(to_num(val), cmap[r].get(key)) for r in picks):
                    wrong.append(f"{n}: '{m.group(0).strip()}' — 어느 레포의 {key} 와도 다름")
                continue
            target = cmap[repo].get(key)
            if re.search(r"쌓는", val):
                continue
            if target is None:
                wrong.append(f"{n}: {repo} '{m.group(0).strip()}' — {key} 기록 없음('쌓는 중'으로)")
            elif not close(to_num(val), target):
                wrong.append(f"{n}: {repo} '{m.group(0).strip()}' ≠ {key} {target:,.0f}")
        for m in BARE_RE.finditer(t):
            if any(a <= m.start() < b for a, b in spans):
                continue
            v = to_num(m.group(1))
            repo = owner_at(m.start())
            allowed = ([g for g in (cmap[repo].get("gain_1d"), cmap[repo].get("gain_7d"), cmap[repo].get("gain_30d")) if g is not None]
                       if repo else all_gains)
            if not any(close(v, g) for g in allowed):
                wrong.append(f"{n}: +{m.group(1).strip()} ({repo or '레포 미상'} 허용 {allowed or '없음 — 쌓는 중'})")
        # 이 카드의 주인공: 처음 이름이 나온 선정 레포, 없으면 파일 slug 에 짧은 이름이 든 레포
        subject = mentions[0][1] if mentions else next((r for r in picks if short(r).lower() in n.lower()), None)
        if subject and cmap[subject].get("decision") == VERDICT_CAUTION and "주의" not in t:
            caution_missing.append(n)
    R.check(not wrong, "카드의 '+증가량' = candidates.json (기간 라벨별)", "; ".join(wrong[:6]))
    R.check(not caution_missing, "보류 레포 카드에 '주의' 배지", f"고칠 카드: {caution_missing}")
    srcs = (section(content, "출처") or "").lower()
    no_src = [r for r in picks if f"github.com/{r.lower()}" not in srcs]
    R.check(bool(content) and not no_src, "content.md '## 출처' 에 선정 레포 URL 전부", f"출처에 없는 레포: {no_src}")


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", head[16:24])


def st_render(cycle, R):
    st_cards(cycle, R)  # W05 에서 카드를 고쳤을 수 있으므로 카드 검사도 다시
    files = card_files(cycle)
    if not R.check(bool(files), f"카드 HTML {len(files)}장", "W04 를 먼저 끝낸다"):
        return
    bad, stale = [], []
    for f in files:
        png = os.path.join(episode_dir(cycle), "images", os.path.basename(f)[:-5] + ".png")
        if not os.path.exists(png):
            bad.append(os.path.basename(png) + " 없음"); continue
        if png_size(png) != (1080, 1350):
            bad.append(f"{os.path.basename(png)} 크기 {png_size(png)}")
        if os.path.getmtime(png) < os.path.getmtime(f):
            stale.append(os.path.basename(png))
    R.check(not bad, f"PNG {len(files)}장 모두 1080×1350", "; ".join(bad[:5]) + " — .venv/bin/python tools/render_png.py")
    R.check(not stale, "PNG 가 HTML 보다 새로움", f"다시 렌더: {stale}")
    rj = load_json(os.path.join(run_dir(cycle), "render.json"), {}) or {}
    cards = {c["file"]: c for c in rj.get("cards", [])}
    problems = []
    for f in files:
        c = cards.get(os.path.basename(f))
        if not c:
            problems.append(f"{os.path.basename(f)} 기록 없음")
        elif not c.get("ok"):
            problems.append(f"{c['file']} 렌더 실패")
        elif c.get("overflow"):
            problems.append(f"{c['file']} 넘침")
        elif c.get("font_ok") is False or c.get("failed_requests"):
            problems.append(f"{c['file']} 폰트·자원 로드 실패")
    R.check(not problems, "렌더 기록: 모든 카드 정상 (실패·넘침·폰트 실패 없음)", "; ".join(problems[:5]) + " — W04 로 카드 수정 또는 다시 렌더")
    rep = os.path.join(run_dir(cycle), "report.html")
    txt = open(rep, encoding="utf-8").read() if os.path.exists(rep) else ""
    R.check(bool(txt) and all(os.path.basename(f)[:-5] + ".png" in txt for f in files),
            "report.html 이 모든 PNG 를 보여 줌", "python3 tools/report_run.py")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("stage", choices=["collect", "drilldown", "plan", "cards", "render"])
    ap.add_argument("--cycle")
    a = ap.parse_args()
    cycle = current_cycle(a.cycle)
    R = Report()
    try:
        {"collect": st_collect, "drilldown": st_drilldown, "plan": st_plan,
         "cards": st_cards, "render": st_render}[a.stage](cycle, R)
    except FileNotFoundError as e:
        R.fail(f"파일 없음: {os.path.relpath(e.filename, p()) if e.filename else e}", "앞 단계 산출물을 먼저 만든다")
    except (ValueError, KeyError, TypeError, json.JSONDecodeError) as e:
        R.fail(f"형식 오류: {type(e).__name__}: {e}", "파일 형식을 스킬의 출력 형식대로 고친다")
    return R.done(f"{a.stage} ({cycle})")


if __name__ == "__main__":
    sys.exit(main())
