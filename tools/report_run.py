#!/usr/bin/env python3
"""report_run — 하루 실행을 한 장짜리 HTML 로 모은다 (관찰 가능성 화면).

언제  W05 마지막, 또는 언제든 진행 상황을 볼 때.
입력  python3 tools/report_run.py [--cycle YYMMDD] [--progress]
      --progress: run_daily 가 단계(에이전트 호출) 사이에 진행 상황만 갱신할 때 — trace 에 '리포트 생성' 줄을 남기지 않는다
      주기가 진행 중이면(승인 대기·막힘·전부 완료가 아니면) 페이지가 30초마다 스스로 새로 고친다 (스크롤 위치 유지, 3시간 뒤 멈춤)
출력  runs/{cycle}/report.html — ① 작업 항목 상태 ② 단계별 소요 시간·토큰·비용(cost.jsonl) ③ 수집·판정 요약
      ④ 선정 레포 ⑤ trace 전체(도구·이유·결과) ⑥ 카드 PNG 썸네일(없으면 HTML 링크).
      외부 자원 없는 정적 파일. 결과를 바꾸지 않고 보여 주기만 한다.
"""
import argparse
import datetime
import html
import json
import os
import re
import sys
from collections import defaultdict

from check_stage import md_table, repo_in
from build_episode_page import build as build_episode_page
from _common import ROOT, current_cycle, episode_dir, load_json, now_iso, p, radar_dir, run_dir, trace

E = html.escape


def jsonl(path):
    out = []
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except ValueError:
                    pass
    return out


def dt_str(ts):
    return datetime.datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M")


def fmt_ms(ms):
    if ms is None:
        return "-"
    s = ms / 1000
    return f"{s:.1f}초" if s < 90 else f"{s / 60:.1f}분"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cycle")
    ap.add_argument("--progress", action="store_true", help="진행 중 갱신 (trace 기록 안 함)")
    a = ap.parse_args()
    cycle = current_cycle(a.cycle)
    rd = run_dir(cycle)
    os.makedirs(rd, exist_ok=True)

    items = (load_json(p("work_items.json"), {}) or {}).get("items", [])
    traces = jsonl(os.path.join(rd, "trace.jsonl"))
    costs = jsonl(os.path.join(rd, "cost.jsonl"))
    status = load_json(os.path.join(radar_dir(cycle), "status.json"), {}) or {}
    cands = (load_json(os.path.join(radar_dir(cycle), "candidates.json"), {}) or {}).get("rows", [])
    render = (load_json(os.path.join(rd, "render.json"), {}) or {}).get("cards", [])
    plan = open(os.path.join(rd, "plan.md"), encoding="utf-8").read() if os.path.exists(os.path.join(rd, "plan.md")) else ""

    # 단계별 비용·시간 (run_daily.sh 가 남긴 claude -p 결과 + trace 의 도구 시간)
    agg = defaultdict(lambda: {"runs": 0, "ms": 0, "cost": 0.0, "in": 0, "out": 0, "turns": 0, "errors": 0})
    for c in costs:
        g = agg[c.get("item") or "?"]
        g["runs"] += 1
        g["ms"] += c.get("duration_ms") or 0
        g["cost"] += c.get("total_cost_usd") or 0
        u = c.get("usage") or {}
        g["in"] += (u.get("input_tokens") or 0) + (u.get("cache_read_input_tokens") or 0) + (u.get("cache_creation_input_tokens") or 0)
        g["out"] += u.get("output_tokens") or 0
        g["turns"] += c.get("num_turns") or 0
        g["errors"] += 1 if c.get("is_error") else 0
    tool_ms = defaultdict(int)
    for t in traces:
        tool_ms[t.get("step")] += t.get("duration_ms") or 0

    ep = episode_dir(cycle)
    rel_ep = os.path.relpath(ep, rd).replace(os.sep, "/")
    cards = sorted(f for f in os.listdir(ep) if re.match(r"^\d\d-[a-z0-9-]+\.html$", f)) if os.path.isdir(ep) else []

    rmap = {c["file"]: c for c in render}

    def card_grid(cls="grid"):
        """카드 PNG 썸네일 격자 (⑤ 와 W05 승인 칸이 같이 쓴다). 넘침·렌더 실패는 빨간 표시."""
        out = [f"<div class='{cls}'>"]
        for f in cards:
            png = f"{rel_ep}/images/{f[:-5]}.png"
            has_png = os.path.exists(os.path.join(ep, "images", f[:-5] + ".png"))
            rc = rmap.get(f, {})
            note = ""
            if rc.get("overflow"):
                note += " · <span class='fail'>넘침</span>"
            if rc and (rc.get("ok") is False or rc.get("font_ok") is False or rc.get("failed_requests")):
                note += " · <span class='fail'>렌더 문제</span>"
            img = f"<img src='{E(png)}' alt='{E(f)}' loading='lazy'>" if has_png else "<div class='muted'>PNG 없음</div>"
            out.append(f"<figure><a href='{E(png if has_png else rel_ep + '/' + f)}'>{img}</a>"
                       f"<figcaption>{E(f)}{note} · <a href='{E(rel_ep + '/' + f)}'>HTML</a></figcaption></figure>")
        out.append("</div>" + ("" if cards else "<p class='muted'>아직 카드 없음</p>"))
        return "".join(out)

    def caption_box():
        """content.md 의 '## 캡션' 섹션(다음 '## ' 제목 전까지)을 게시용 그대로 보여 준다."""
        cp = os.path.join(ep, "content.md")
        if not os.path.exists(cp):
            return "<p class='fail'>content.md 없음 — 캡션을 확인할 수 없습니다</p>"
        m = re.search(r"^##\s+캡션[^\n]*\n(.*?)(?=^##\s|\Z)", open(cp, encoding="utf-8").read(), re.M | re.S)
        text = m.group(1).strip() if m else ""
        if not text:
            return "<p class='fail'>content.md 에 '## 캡션' 내용이 없습니다</p>"
        tags = len(re.findall(r"(?<!\S)#[^\s#]+", text))
        return (f"<div class='muted'>인스타 캡션 — {len(text):,}자 · 해시태그 {tags}개 (content.md '## 캡션')</div>"
                f"<div class='cap'><pre>{E(text)}</pre><button type='button' "
                f"onclick=\"navigator.clipboard.writeText(this.previousElementSibling.textContent);this.textContent='복사됨'\">캡션 복사</button></div>")

    sm = re.search(r"^##\s*선정[^\n]*\n(.*?)(?=^##\s|\Z)", plan, re.M | re.S)
    sel_md = sm.group(1) if sm else ""

    def gain(v):
        return "쌓는 중" if v is None else f"+{v:,}" if isinstance(v, (int, float)) else str(v)

    def picks_table(gate=False):
        """plan.md '## 선정' 표의 레포를 candidates.json 실제 값과 함께 보여 준다.
        gate=True 면 승인 칸용: 판정 색, plan 판정과 실제 판정 불일치, 카드 등장 여부, 한 줄 이유까지."""
        if not sel_md:
            return "<p class='fail'>plan.md 에 '## 선정' 표가 없습니다</p>" if gate else ""
        heads, prow = md_table(sel_md)
        cmap = {r["repo"]: r for r in cands}
        lower = {k.lower(): k for k in cmap}
        hi = {h: i for i, h in enumerate(heads or [])}
        why_i = next((i for h, i in hi.items() if "이유" in h), None)
        dec_i = next((i for h, i in hi.items() if "판정" in h), None)
        card_text = " ".join(re.sub(r"<[^>]+>", " ", html.unescape(open(os.path.join(ep, f), encoding="utf-8").read())).lower()
                             for f in cards) if gate else ""
        rows_ = []
        for r in prow:
            if not r:
                continue
            name = repo_in(r[0], lower)
            c = cmap.get(name) if name else None
            if not gate:
                if c:
                    rows_.append(f"<tr><td><a href='{E(c.get('url', ''))}'>{E(name)}</a></td><td>{E(str(c.get('decision')))}</td>"
                                 f"<td class='num'>{E(gain(c.get('gain_1d')))}</td><td class='num'>{E(gain(c.get('gain_7d')))}</td>"
                                 f"<td class='num'>{E(str(c.get('relevance')))}</td><td>{E(str(c.get('scan_rec')))}</td><td>{E(str(c.get('agent_fit')))}</td></tr>")
                continue
            if not c:
                rows_.append(f"<tr><td>{E(r[0])}</td><td class='fail' colspan='6'>candidates.json 에 없는 레포 — 승인하지 마세요</td></tr>")
                continue
            d = c.get("decision")
            dcls = "fail" if d in ("차단", "제외") else ("st-awaiting_approval" if d == "보류" else "")
            plan_d = r[dec_i] if dec_i is not None and dec_i < len(r) else ""
            warn = ""
            if plan_d and re.sub(r"\(.*?\)|주의", "", plan_d).strip() != d:
                warn = f" <span class='fail'>(plan 표기 '{E(plan_d)}' 와 다름)</span>"
            elif d == "보류":
                warn = " <span class='st-awaiting_approval'>· 카드에 '주의' 필요</span>"
            in_card = name.lower() in card_text or name.split("/")[-1].lower() in card_text
            stars = f"★ {c.get('stars') or 0:,}"
            rows_.append(
                f"<tr><td><a href='{E(c.get('url', ''))}' target='_blank' rel='noopener noreferrer'>{E(name)}</a></td>"
                f"<td class='{dcls}'>{E(str(d))}{warn}</td>"
                f"<td class='num'>{E(gain(c.get('gain_1d')))}</td><td class='num'>{E(gain(c.get('gain_7d')))}</td>"
                f"<td class='num'>{E(stars)}</td>"
                f"<td>{E(str(c.get('agent_fit') or '-'))}</td>"
                f"<td>{'✓' if in_card else '<span class=fail>없음</span>'}</td>"
                f"<td>{E(r[why_i]) if why_i is not None and why_i < len(r) else ''}</td></tr>")
        if not rows_:
            return "<p class='fail'>선정 표에서 레포를 읽지 못했습니다</p>" if gate else ""
        if not gate:
            return ("<table><tr><th>레포</th><th>판정</th><th class='num'>+1일</th><th class='num'>+7일</th><th class='num'>관련도</th>"
                    "<th>SkillSpector</th><th>적합도</th></tr>" + "".join(rows_) + "</table>")
        return (f"<div class='muted'>선정 레포 {len(rows_)}개 (plan.md '## 선정' · 숫자는 candidates.json 실제 값)</div>"
                "<table class='picks'><tr><th>레포</th><th>판정</th><th class='num'>+1일</th><th class='num'>+7일</th>"
                "<th class='num'>총 별</th><th>적합도</th><th>카드</th><th>한 줄 이유</th></tr>" + "".join(rows_) + "</table>")

    def drill_table():
        """W02 승인 칸: agent_review.json 판정을 review_queue 순서로, 수집 값(스캔·관련도·별)과 함께 보여 준다."""
        rdir = radar_dir(cycle)
        rev = load_json(os.path.join(rdir, "agent_review.json"), None)
        if not isinstance(rev, list):
            return "<p class='fail'>agent_review.json 없음 또는 형식 오류 — 판정을 확인할 수 없습니다</p>"
        queue = load_json(os.path.join(rdir, "review_queue.json"), []) or []
        col = {r["repo"]: r for r in (load_json(os.path.join(rdir, "collected.json"), {}) or {}).get("rows", [])}
        byrepo = {r.get("repo"): r for r in rev}
        qrepos = [q.get("repo") for q in queue]
        order = qrepos + [r for r in byrepo if r not in qrepos]
        fitc = {"적합": "ok", "부분": "", "부적합": "muted"}
        scanc = {"DO_NOT_INSTALL": "fail", "CAUTION": "st-awaiting_approval"}
        rows_, cnt = [], defaultdict(int)
        for name in order:
            r, c = byrepo.get(name), col.get(name, {})
            pk = next((q.get("packet") for q in queue if q.get("repo") == name), None)
            plink = f" · <a href='{E(os.path.relpath(os.path.join(rdir, pk), rd))}'>패킷</a>" if pk else ""
            if not r:
                rows_.append(f"<tr><td>{E(name)}{plink}</td><td class='fail' colspan='6'>판정 없음 — 승인하지 마세요</td></tr>")
                continue
            if name not in qrepos:
                plink += " <span class='fail'>(큐 밖)</span>"
            fit, risk, sr = r.get("fit", "-"), r.get("issue_risk", "-"), c.get("scan_rec", "-")
            cnt[fit] += 1
            star_txt = f"★ {c['stars']:,}" if isinstance(c.get("stars"), int) else "-"
            rows_.append(
                f"<tr><td><a href='{E(c.get('url') or 'https://github.com/' + name)}' target='_blank' rel='noopener noreferrer'>{E(name)}</a>{plink}</td>"
                f"<td class='{fitc.get(fit, '')}'><b>{E(fit)}</b></td><td class='{'fail' if risk == '높음' else ''}'>{E(risk)}</td>"
                f"<td class='{scanc.get(sr, '')}'>{E(str(sr))}</td><td class='num'>{E(str(c.get('relevance', '-')))}</td>"
                f"<td class='num'>{E(star_txt)}</td>"
                f"<td>{E(r.get('note', ''))}</td></tr>")
        skipped = [n for n, c in col.items() if n not in qrepos]
        bad = [n for n in skipped if col[n].get("scan_rec") == "DO_NOT_INSTALL"]
        head = (f"<div class='muted'>드릴다운 판정 {len(rev)}건 — 적합 {cnt['적합']} · 부분 {cnt['부분']} · 부적합 {cnt['부적합']} "
                f"(runs/{E(cycle)}/radar/agent_review.json)</div>")
        tail = (f"<p class='muted'>평가 {len(col)}개 중 드릴다운에서 빠진 {len(skipped)}개"
                + (f" — 그중 설치 금지(DO_NOT_INSTALL) {len(bad)}개: {E(', '.join(bad))} (W03 선정에 들어가지 않음)" if bad else "")
                + "</p>") if col else ""
        return (head + "<table class='picks'><tr><th>레포</th><th>적합도</th><th>이슈 위험</th><th>스캔</th>"
                "<th class='num'>관련도</th><th class='num'>총 별</th><th>근거 (note)</th></tr>" + "".join(rows_) + "</table>" + tail)

    def md_inline(s):
        return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", re.sub(r"`([^`]+)`", r"<code>\1</code>", E(s)))

    def review_box(iid):
        """artifacts/reviews/{ID}.md 요약: 첫 줄 판정, 판정 근거 요약, 발견 목록, 범위 밖 참고. 리뷰 뒤 산출물이 바뀌었으면 경고."""
        rp = p("artifacts", "reviews", f"{iid}.md")
        rel = os.path.relpath(rp, rd).replace(os.sep, "/")
        if not os.path.exists(rp):
            return f"<p class='fail'>리뷰 파일 artifacts/reviews/{E(iid)}.md 없음 — 독립 리뷰 없이 승인 대기일 수 없습니다. 승인하지 마세요</p>"
        text = open(rp, encoding="utf-8").read()
        lines = text.splitlines()
        first = next((ln.strip() for ln in lines if ln.strip()), "")
        # 제목은 '## 제목' 또는 한 줄짜리 '**제목**' 둘 다 받는다 (리뷰어마다 형식이 다름).
        # 판정 줄과 첫 제목 사이 문단은 '판정 근거' 로 본다.
        secs, cur, seen_first = {"판정 근거(서두)": []}, "판정 근거(서두)", False
        for ln in lines:
            if not seen_first:
                seen_first = bool(ln.strip())
                continue
            hm = re.match(r"^##\s+(.+)", ln) or re.match(r"^\*\*([^*]+)\*\*\s*(?:\([^)]*\))?\s*$", ln.strip())
            if hm:
                cur = hm.group(1).strip()
                secs[cur] = []
            elif cur:
                secs[cur].append(ln)

        def sec(prefix):
            return next((v for k, v in secs.items() if k.startswith(prefix) and any(x.strip() for x in v)), [])

        def bullets(ls, n=8):
            items_ = [ln.strip()[2:] for ln in ls if ln.strip().startswith(("- ", "* "))]
            more = f"<li class='muted'>… 외 {len(items_) - n}건 (리뷰 파일 참고)</li>" if len(items_) > n else ""
            return "".join(f"<li>{md_inline(x)}</li>" for x in items_[:n]) + more

        ok = "APPROVE" in first and "REQUEST" not in first
        out = [f"<div class='muted'>리뷰어 판정 (artifacts/reviews/{E(iid)}.md · {E(dt_str(os.path.getmtime(rp)))}) "
               f"· <a href='{E(rel)}'>전체 보기</a></div><div class='rev'>"
               f"<div class='verdict {'ok' if ok else 'fail'}'>{E(first)}</div>"]
        deliv = {"W02": [os.path.join(radar_dir(cycle), "agent_review.json")],
                 "W05": [os.path.join(ep, "images", f) for f in (os.listdir(os.path.join(ep, "images")) if os.path.isdir(os.path.join(ep, "images")) else [])]
                        + [os.path.join(ep, "content.md")] + [os.path.join(ep, f) for f in cards]}.get(iid, [])
        newer = [f for f in deliv if os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(rp) + 1]
        if newer:
            out.append(f"<p class='fail'>리뷰 이후에 바뀐 산출물 {len(newer)}개 ({E(', '.join(os.path.basename(f) for f in newer[:4]))}) — 이 리뷰는 바뀐 내용을 보지 않았습니다</p>")
        summ = " ".join(ln.strip() for ln in sec("판정 근거") if ln.strip())
        if summ:
            out.append(f"<p>{md_inline(summ[:700])}{'…' if len(summ) > 700 else ''}</p>")
        found = bullets(sec("발견"))
        out.append(f"<div class='muted'>발견 목록</div><ul>{found}</ul>" if found else "<div class='muted'>발견 목록: 없음</div>")
        scope = bullets(sec("범위 밖"))
        if scope:
            out.append(f"<div class='muted'>범위 밖 참고 (사람 확인 권장)</div><ul>{scope}</ul>")
        out.append("</div>")
        return "".join(out)

    def sources_box():
        """content.md 의 '## 출처' 링크 목록. github 레포 URL 이면 candidates.json 판정을 옆에 붙인다."""
        cp = os.path.join(ep, "content.md")
        if not os.path.exists(cp):
            return ""
        m = re.search(r"^##\s+출처[^\n]*\n(.*?)(?=^##\s|\Z)", open(cp, encoding="utf-8").read(), re.M | re.S)
        urls = list(dict.fromkeys(re.findall(r"https?://[^\s)<>\]\"']+", m.group(1) if m else "")))
        if not urls:
            return "<p class='fail'>content.md 에 '## 출처' 링크가 없습니다</p>"
        dec = {r["repo"].lower(): r.get("decision") for r in cands}
        lis = []
        for u in urls:
            gm = re.match(r"https?://github\.com/([^/\s]+/[^/\s#?]+)", u)
            d = dec.get(gm.group(1).removesuffix(".git").lower()) if gm else None
            tag = ""
            if d:
                cls = "fail" if d in ("차단", "제외") else ("st-awaiting_approval" if d == "보류" else "muted")
                tag = f" <span class='{cls}'>· {E(d)}</span>"
            elif gm:
                tag = " <span class='muted'>· 판정 기록 없음</span>"
            lis.append(f"<li><a href='{E(u)}' target='_blank' rel='noopener noreferrer'>{E(u)}</a>{tag}</li>")
        return (f"<div class='muted'>출처 링크 {len(urls)}개 (content.md '## 출처') — 눌러서 레포 확인</div>"
                f"<ul class='src'>{''.join(lis)}</ul>")

    h = []
    a_ = h.append
    a_(f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>실행 리포트 {E(cycle)}</title>
<style>
:root{{color-scheme:light dark;--bg:#fff;--fg:#1a1a1a;--mute:#666;--line:#e3e3e3;--acc:#E8590C;--bad:#c92a2a;--ok:#2b8a3e}}
@media (prefers-color-scheme:dark){{:root{{--bg:#141414;--fg:#eee;--mute:#999;--line:#2c2c2c}}}}
body{{font-family:-apple-system,'Pretendard',sans-serif;background:var(--bg);color:var(--fg);margin:32px;max-width:1280px}}
h1{{font-size:24px}} h2{{font-size:18px;margin-top:32px;border-bottom:2px solid var(--acc);padding-bottom:4px}}
table{{border-collapse:collapse;width:100%;font-size:13px}} th,td{{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}}
th{{color:var(--mute);font-weight:600}} .num{{text-align:right;font-variant-numeric:tabular-nums}}
.st-done{{color:var(--ok)}} .st-blocked,.fail{{color:var(--bad)}} .st-awaiting_approval{{color:var(--acc);font-weight:700}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:12px}}
.grid figure{{margin:0}} .grid img{{width:100%;border:1px solid var(--line);border-radius:6px}} figcaption{{font-size:12px;color:var(--mute)}}
.muted{{color:var(--mute)}} pre{{white-space:pre-wrap;font-size:12px}}
.gate{{border:2px solid var(--acc);border-radius:10px;padding:16px 20px;margin:20px 0}}
.cap{{position:relative;margin:6px 0 14px}} .cap pre{{font-family:inherit;white-space:pre-wrap;padding-right:96px;background:rgba(127,127,127,.12);border-radius:6px;padding:12px 14px;font-size:14px;line-height:1.6;max-height:360px;overflow:auto;margin:0}}
.cap button{{position:absolute;top:8px;right:8px;border:1px solid var(--line);background:var(--bg);color:var(--fg);border-radius:6px;padding:4px 10px;cursor:pointer}}
.src{{margin:6px 0 14px;padding-left:20px;font-size:14px;line-height:1.7}} .src a{{color:var(--acc)}}
.rev{{border-left:3px solid var(--line);padding:4px 0 4px 14px;margin:6px 0 14px;font-size:14px}} .rev ul{{margin:4px 0 8px}}
.verdict{{font-weight:700;font-size:15px}} .verdict.ok{{color:var(--ok)}} .verdict.fail{{color:var(--bad)}}
.picks{{margin:6px 0 14px;font-size:13px}} .picks .ok{{color:var(--ok)}} .picks th,.picks td:not(:last-child){{white-space:nowrap}}
.gate.blocked{{border-color:var(--bad)}} .gate-grid{{grid-template-columns:repeat(auto-fill,minmax(150px,1fr));margin:8px 0 14px}} .gate h3{{margin:0 0 8px;font-size:17px}}
.gate ul{{margin:6px 0 12px;padding-left:20px;font-size:14px}}
.cmd{{display:flex;align-items:center;gap:8px;margin:6px 0}} .cmd .lbl{{min-width:110px;font-size:13px;color:var(--mute)}}
.cmd code{{flex:1;background:rgba(127,127,127,.12);border-radius:6px;padding:8px 10px;font-size:14px}}
.cmd input{{width:180px;border:1px solid var(--line);background:var(--bg);color:var(--fg);border-radius:6px;padding:7px 8px;font-size:14px}}
.cmd code.empty{{color:var(--mute)}}
.cmd button{{border:1px solid var(--line);background:var(--bg);color:var(--fg);border-radius:6px;padding:6px 10px;cursor:pointer}}
.live{{border-left:4px solid var(--acc);padding:8px 12px;background:rgba(232,89,12,.08);font-size:14px}} .live a{{color:var(--acc)}}
</style></head><body>
<h1>오픈소스 트렌딩 카드뉴스 — 실행 리포트 {E(cycle)}</h1>
<p class="muted">생성 {E(now_iso())} · 이 화면은 기록을 보여 주기만 한다. 승인은 터미널에서 <code>python3 scripts/work_gate.py approve &lt;ID&gt; --by &lt;이름&gt;</code></p>""")
    states = [it.get("state") for it in items]
    running = bool(items) and not any(s in ("awaiting_approval", "blocked") for s in states) and not all(s == "done" for s in states)
    if running:
        # 진행 중: 30초마다 스스로 새로 고침 (스크롤 위치 유지). 3시간이 지나면 멈춘 실행으로 보고 멈춘다
        gen_ms = int(datetime.datetime.now().timestamp() * 1000)
        a_(f"""<p class='live'>⟳ 진행 중 — 이 페이지는 30초마다 스스로 새로 고칩니다. 리포트는 단계(에이전트 호출)가 끝날 때마다 다시 만들어집니다.
도구 하나하나의 진행은 <a href='live.html'>실시간 상태 (live.html)</a>에서 봅니다. <span id='age'></span></p>
<script>(function(){{var gen={gen_ms}, k='report-scroll-{E(cycle)}';
try{{var y=sessionStorage.getItem(k); if(y) window.addEventListener('load',function(){{window.scrollTo(0,+y);}});}}catch(e){{}}
var age=Math.round((Date.now()-gen)/60000); var el=document.getElementById('age'); if(el) el.textContent='(만든 지 '+age+'분)';
if(Date.now()-gen < 3*3600*1000) setTimeout(function(){{try{{sessionStorage.setItem(k, window.scrollY);}}catch(e){{}} location.reload();}}, 30000);
else if(el) el.textContent='(만든 지 '+age+'분 — 실행이 멈춘 것 같아 자동 새로 고침을 껐습니다)';}})();</script>""")

    # ⓪ 사람이 할 일: 승인 대기·막힘 항목과 그대로 복사할 명령 (승인 자체는 터미널에서 사람이 한다)
    check_files = {
        "W02": [f"runs/{cycle}/radar/agent_review.json — 레포별 적합도·이슈 위험·근거",
                "artifacts/reviews/W02.md — 독립 리뷰어 판정 근거와 패킷 대조",
                "아래 ③ 수집·판정 요약"],
        "W05": [f"episodes/{cycle}_oss-trending/images/*.png — 게시할 카드 (아래 ⑤ 썸네일)",
                f"episodes/{cycle}_oss-trending/content.md — 인스타 캡션",
                "artifacts/reviews/W05.md — 독립 리뷰어 판정 근거"],
    }

    def cmd_row(label, cmd, field=None, placeholder="", key=""):
        """명령 한 줄. field 가 있으면 입력 칸을 두고, 입력값을 셸 따옴표로 감싸 명령의 {V} 자리에 채운다.
        실행은 하지 않는다 — 완성된 명령을 복사해 사람이 터미널에서 실행한다 (승인은 사람만, 훅이 지키는 경계 유지)."""
        if not field:
            return (f"<div class='cmd'><span class='lbl'>{E(label)}</span><code>{E(cmd)}</code>"
                    f"<button type='button' onclick='copyCmd(this)'>복사</button></div>")
        return (f"<div class='cmd' data-tpl='{E(cmd)}'><span class='lbl'>{E(label)}</span>"
                f"<input type='text' placeholder='{E(placeholder)}' data-key='{E(key)}' oninput='fillCmd(this)'>"
                f"<code class='empty'>{E(cmd.replace('{V}', '<' + field + '>'))}</code>"
                f"<button type='button' onclick='copyCmd(this)'>복사</button></div>")

    waiting = [it for it in items if it.get("state") == "awaiting_approval"]
    blocked = [it for it in items if it.get("state") == "blocked"]
    for it in waiting:
        iid = it["id"]
        a_(f"<div class='gate'><h3>⏸ 사람 승인 대기 — {E(iid)} {E(it['title'])}</h3>"
           "<div class='muted'>먼저 확인할 것</div><ul>"
           + "".join(f"<li>{E(x)}</li>" for x in check_files.get(iid, [f"artifacts/reviews/{iid}.md"])) + "</ul>"
           + (picks_table(gate=True) if iid == "W05" else "")
           + (drill_table() if iid == "W02" else "")
           + (f"<div class='muted'>게시할 카드 {len(cards)}장 — 눌러서 원본 크기로 확인</div>" + card_grid("grid gate-grid")
              + caption_box() + sources_box() if iid == "W05" else "")
           + review_box(iid)
           + cmd_row("1. 승인", f"python3 scripts/work_gate.py approve {iid} --by {{V}} && python3 tools/report_run.py --cycle {cycle}",
                     "이름", "승인자 이름", "approver")
           + cmd_row("2. 이어서 실행", f"./tools/run_daily.sh {cycle}")
           + cmd_row("1+2 한 번에", f"python3 scripts/work_gate.py approve {iid} --by {{V}} && ./tools/run_daily.sh {cycle}",
                     "이름", "승인자 이름", "approver")
           + cmd_row("승인하지 않음", f"python3 scripts/work_gate.py block {iid} --reason {{V}} && python3 tools/report_run.py --cycle {cycle}",
                     "고칠 점", "고칠 점 (예: opengame 정체 확인 후 다시)")
           + "<p class='muted'>칸에 입력하면 명령이 완성됩니다 → <b>복사</b> → 터미널(프로젝트 폴더)에 붙여 넣어 실행. "
             "이름은 승인 기록에 남고 이 브라우저가 기억합니다. 이 화면은 명령을 실행하지 않습니다 — 승인은 사람만 할 수 있도록 에이전트의 approve 실행을 막아 두었기 때문입니다.</p></div>")
    for it in blocked:
        reason = (it.get("evidence") or {}).get("blocked_reason") or "사유 없음"
        a_(f"<div class='gate blocked'><h3>⛔ 막힘 — {E(it['id'])} {E(it['title'])}</h3>"
           f"<p>사유: {E(reason)}</p><p class='muted'>Claude 세션에서 \"{E(it['id'])} 고칠 점 반영해서 다시 해줘\" 라고 요청하면 다시 엽니다.</p></div>")
    if not waiting and not blocked:
        nxt = next((it for it in items if it.get("state") != "done"), None)
        a_("<p class='muted'>지금 사람이 승인할 항목은 없습니다."
           + (f" 다음 진행: {E(nxt['id'])} {E(nxt['title'])} ({E(nxt.get('state', ''))}) — <code>./tools/run_daily.sh {E(cycle)}</code>" if nxt else " 모든 항목이 끝났습니다.")
           + "</p>")

    def hm(ts):  # '2026-12-16T13:02:15' → '12-16 13:02'
        return E(str(ts)[5:16].replace("T", " ")) if ts else ""

    a_("<h2>① 작업 항목</h2><table><tr><th>ID</th><th>작업</th><th>상태</th><th>승인 필요</th><th>검증 통과</th><th>사람 승인</th></tr>")
    for it in items:
        ev = it.get("evidence") or {}
        st = it.get("state", "")
        if not it.get("human_approval"):
            appr = "<span class='muted'>-</span>"
        elif ev.get("approved_at"):
            appr = f"<span class='st-done'>승인 {hm(ev['approved_at'])} · {E(str(ev.get('approved_by') or ''))}</span>"
        elif st == "awaiting_approval":
            appr = "<span class='st-awaiting_approval'>승인 대기</span>"
        else:
            appr = "<span class='muted'>아직</span>"
        a_(f"<tr><td>{E(it['id'])}</td><td>{E(it['title'])}</td><td class='st-{E(st)}'>{E(st)}</td>"
           f"<td>{'예' if it.get('human_approval') else '-'}</td><td class='muted'>{hm(ev.get('verified_at'))}</td><td>{appr}</td></tr>")
    a_("</table><p class='muted'>승인 필요 = 사람 승인 지점인 항목 · 검증 통과 = work_gate verify 성공 시각 · 사람 승인 = approve 실행 시각과 승인자</p>")

    a_("<h2>② 단계별 시간·토큰·비용</h2><table><tr><th>단계</th><th class='num'>에이전트 실행</th><th class='num'>에이전트 시간</th>"
       "<th class='num'>도구 시간(trace)</th><th class='num'>턴</th><th class='num'>입력 토큰</th><th class='num'>출력 토큰</th><th class='num'>비용(USD)</th><th class='num'>오류</th></tr>")
    steps = sorted(set(agg) | {k for k in tool_ms if k})
    tot = {"ms": 0, "cost": 0.0, "in": 0, "out": 0}
    for s in steps:
        g = agg.get(s) or {"runs": 0, "ms": 0, "cost": 0, "in": 0, "out": 0, "turns": 0, "errors": 0}
        for k in tot:
            tot[k] += g[k]
        a_(f"<tr><td>{E(str(s))}</td><td class='num'>{g['runs']}</td><td class='num'>{fmt_ms(g['ms'])}</td><td class='num'>{fmt_ms(tool_ms.get(s))}</td>"
           f"<td class='num'>{g['turns']}</td><td class='num'>{g['in']:,}</td><td class='num'>{g['out']:,}</td><td class='num'>{g['cost']:.3f}</td>"
           f"<td class='num {'fail' if g['errors'] else ''}'>{g['errors']}</td></tr>")
    a_(f"<tr><th>합계</th><th></th><th class='num'>{fmt_ms(tot['ms'])}</th><th></th><th></th><th class='num'>{tot['in']:,}</th>"
       f"<th class='num'>{tot['out']:,}</th><th class='num'>{tot['cost']:.3f}</th><th></th></tr></table>")
    if not costs:
        a_("<p class='muted'>cost.jsonl 없음 — 대화형 세션으로 돌렸으면 토큰·비용은 기록되지 않는다 (./tools/run_daily.sh 로 돌리면 기록).</p>")

    a_("<h2>③ 수집·판정</h2>")
    hist = "이력 끊김" if status.get("history_broken") else f"이력 {status.get('history_from')}"
    a_(f"<p>풀 {E(str(status.get('pool', '-')))} · 평가 {E(str(status.get('evaluated', '-')))} · 드릴다운 큐 {E(str(status.get('review_queue', '-')))} · "
       f"{E(hist)} · 수집 {fmt_ms((status.get('collect_seconds') or 0) * 1000)} · 판정 {E(json.dumps(status.get('decisions', {}), ensure_ascii=False))}</p>")
    if os.path.exists(os.path.join(radar_dir(cycle), "dashboard.html")):
        a_("<p><a href='radar/dashboard.html'>레이더 대시보드 열기</a></p>")

    a_("<h2>④ 선정 (plan.md)</h2>")
    if sel_md:
        a_(picks_table())
        a_("<p class='muted'>원문: <a href='plan.md'>plan.md</a> · 숫자는 candidates.json 실제 값</p>")
    else:
        a_("<p>아직 없음</p>")

    # 카드 01~NN 을 한 페이지로 잇는 메인 HTML (episodes/{cycle}_oss-trending/index.html) 도 같이 만든다
    main_page = build_episode_page(cycle)
    a_("<h2>⑤ 카드 (최종 결과물)</h2>")
    if main_page:
        a_(f"<p><a href='{E(rel_ep)}/index.html'><b>카드 {len(cards)}장 한 페이지로 보기 (index.html)</b></a> — 01부터 순서대로 이어서, 맨 아래 게시용 캡션</p>")
    a_(card_grid())
    if os.path.exists(os.path.join(ep, "content.md")):
        a_(f"<p><a href='{E(rel_ep)}/content.md'>원고·캡션 (content.md)</a></p>")

    a_("<h2>⑥ Trace (도구 호출 기록)</h2><table><tr><th>시각</th><th>단계</th><th>도구</th><th>이유</th><th>상태</th><th class='num'>시간</th><th>결과</th></tr>")
    for t in traces:
        a_(f"<tr><td class='muted'>{E(str(t.get('ts', ''))[11:19])}</td><td>{E(str(t.get('step')))}</td><td>{E(str(t.get('tool')))}</td>"
           f"<td>{E(str(t.get('why', '')))}</td><td class='{'fail' if t.get('status') == 'fail' else ''}'>{E(str(t.get('status')))}</td>"
           f"<td class='num'>{fmt_ms(t.get('duration_ms'))}</td><td>{E(str(t.get('summary')))}</td></tr>")
    # 입력값 → 셸 작은따옴표로 감싸 명령에 채움 (따옴표·공백·$ 가 명령을 깨거나 다른 명령이 되지 않게). 이름은 다음에도 쓰도록 기억.
    a_("""</table><script>
function sq(s){return "'" + s.replace(/'/g, "'\\\\''") + "'";}
function fillCmd(inp, noSync){
  var row = inp.closest('.cmd'), code = row.querySelector('code'), v = inp.value.trim();
  if (inp.dataset.key && !noSync) {
    document.querySelectorAll('.cmd input[data-key="' + inp.dataset.key + '"]').forEach(function(o){
      if (o !== inp) { o.value = inp.value; fillCmd(o, true); }
    });
  }
  code.textContent = v ? row.dataset.tpl.split('{V}').join(sq(v)) : row.dataset.tpl.split('{V}').join('<' + inp.placeholder + '>');
  code.classList.toggle('empty', !v);
  if (inp.dataset.key) { try { localStorage.setItem('cardnews.' + inp.dataset.key, v); } catch (e) {} }
}
function copyCmd(btn){
  var row = btn.closest('.cmd'), inp = row.querySelector('input');
  if (inp && !inp.value.trim()) { inp.focus(); btn.textContent = '먼저 입력'; return; }
  navigator.clipboard.writeText(row.querySelector('code').textContent).then(function(){ btn.textContent = '복사됨 — 터미널에 붙여 넣기'; });
}
document.querySelectorAll('.cmd input[data-key]').forEach(function(inp){
  try { var v = localStorage.getItem('cardnews.' + inp.dataset.key); if (v) { inp.value = v; fillCmd(inp); } } catch (e) {}
});
</script></body></html>""")

    out = os.path.join(rd, "report.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(h))
    if not a.progress:
        trace(cycle, "W05", "report_run", f"리포트 생성 (trace {len(traces)}줄, 비용 기록 {len(costs)}건, 카드 {len(cards)}장)")
    print(f"리포트: {os.path.relpath(out, ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
