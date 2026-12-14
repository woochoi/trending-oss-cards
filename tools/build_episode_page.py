#!/usr/bin/env python3
"""build_episode_page — 오늘 카드 01~NN 을 한 페이지에 위에서 아래로 이어 붙인 메인 HTML 을 만든다.

언제  W05 렌더 뒤 (report_run.py 가 매번 같이 부른다). 따로 돌려도 된다.
입력  python3 tools/build_episode_page.py [--cycle YYMMDD]
출력  episodes/{cycle}_oss-trending/index.html — 카드 PNG(없으면 카드 HTML 을 축소한 iframe)를 번호순으로 세로로 잇고,
      맨 아래에 게시용 캡션(caption_instagram.txt, 없으면 content.md '## 캡션')을 붙인다.
      외부 자원 없는 정적 파일. 카드·원고를 바꾸지 않고 보여 주기만 한다.
      파일명이 NN-slug.html 이 아니라서 카드 수 검사(check_stage)에는 잡히지 않는다.
"""
import argparse
import html
import os
import re
import sys

from _common import current_cycle, episode_dir

E = html.escape
CARD_RE = re.compile(r"^\d\d-[a-z0-9-]+\.html$")


def caption_text(ep):
    """게시용 캡션: 사람이 다듬은 caption_instagram.txt 가 있으면 그것, 없으면 content.md '## 캡션'."""
    txt = os.path.join(ep, "caption_instagram.txt")
    if os.path.exists(txt):
        return open(txt, encoding="utf-8").read().strip(), "caption_instagram.txt"
    md = os.path.join(ep, "content.md")
    if os.path.exists(md):
        m = re.search(r"^## 캡션\s*\n(.*?)(?=^## |\Z)", open(md, encoding="utf-8").read(), re.M | re.S)
        if m:
            return m.group(1).strip(), "content.md '## 캡션'"
    return "", ""


def build(cycle):
    ep = episode_dir(cycle)
    if not os.path.isdir(ep):
        return None
    cards = sorted(f for f in os.listdir(ep) if CARD_RE.match(f))
    if not cards:
        return None
    date = f"20{cycle[:2]}.{cycle[2:4]}.{cycle[4:6]}" if re.fullmatch(r"\d{6}", cycle) else cycle
    total = len(cards)
    parts = []
    for i, f in enumerate(cards, 1):
        stem = f[:-5]
        has_png = os.path.exists(os.path.join(ep, "images", stem + ".png"))
        if has_png:
            body = f"<a href='images/{E(stem)}.png'><img src='images/{E(stem)}.png' alt='{E(stem)}'></a>"
        else:
            body = (f"<div class='frame'><iframe src='{E(f)}' title='{E(stem)}' loading='lazy'></iframe></div>")
        parts.append(
            f"<section class='card' id='c{i:02d}'>"
            f"<div class='meta'><span class='no'>{i:02d} / {total:02d}</span>"
            f"<span>{E(stem)}{'' if has_png else ' · PNG 없음(HTML 미리보기)'}</span>"
            f"<a href='{E(f)}'>HTML</a></div>{body}</section>")
    cap, cap_src = caption_text(ep)
    cap_html = ""
    if cap:
        cap_html = (f"<section class='caption'><div class='meta'><span class='no'>캡션</span>"
                    f"<span>{E(cap_src)} · {len(cap)}자</span>"
                    f"<button onclick=\"navigator.clipboard.writeText(document.getElementById('cap').innerText)"
                    f".then(()=>this.textContent='복사됨')\">캡션 복사</button></div>"
                    f"<pre id='cap'>{E(cap)}</pre></section>")
    nav = " ".join(f"<a href='#c{i:02d}'>{i:02d}</a>" for i in range(1, total + 1))
    page = f"""<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>오픈소스 트렌딩 데일리 {E(date)} — 카드 {total}장</title>
<style>
:root {{ color-scheme: dark; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: #050505; color: #e8e8e8;
  font-family: -apple-system, BlinkMacSystemFont, "Pretendard", "Apple SD Gothic Neo", sans-serif; }}
header {{ position: sticky; top: 0; z-index: 2; background: rgba(5,5,5,.92); backdrop-filter: blur(6px);
  border-bottom: 1px solid #222; padding: 12px 16px; text-align: center; }}
header h1 {{ margin: 0 0 6px; font-size: 17px; font-weight: 700; }}
header h1 b {{ color: #ff6b35; }}
header nav a {{ color: #aaa; text-decoration: none; margin: 0 4px; font-size: 13px; }}
header nav a:hover {{ color: #ff6b35; }}
main {{ max-width: 600px; margin: 0 auto; padding: 20px 16px 60px; }}
.card, .caption {{ margin: 0 0 28px; scroll-margin-top: 80px; }}
.meta {{ display: flex; gap: 10px; align-items: center; font-size: 12px; color: #888; margin: 0 0 8px; }}
.meta .no {{ color: #ff6b35; font-weight: 700; }}
.meta a, .meta button {{ margin-left: auto; color: #aaa; font-size: 12px; }}
.meta button {{ background: #1a1a1a; border: 1px solid #333; border-radius: 6px; padding: 3px 10px; cursor: pointer; }}
.card img {{ display: block; width: 100%; height: auto; border-radius: 10px; border: 1px solid #1e1e1e; }}
.frame {{ width: 100%; aspect-ratio: 1080 / 1350; overflow: hidden; border-radius: 10px; border: 1px solid #1e1e1e;
  container-type: inline-size; }}
.frame iframe {{ width: 1080px; height: 1350px; border: 0; transform-origin: 0 0; transform: scale(calc(100cqw / 1080px)); }}
.caption pre {{ white-space: pre-wrap; word-break: keep-all; font: inherit; font-size: 14px; line-height: 1.7;
  background: #111; border: 1px solid #222; border-radius: 10px; padding: 16px; margin: 0; }}
</style></head>
<body>
<header><h1>오픈소스 트렌딩 데일리 <b>{E(date)}</b> · 카드 {total}장</h1><nav>{nav}</nav></header>
<main>
{chr(10).join(parts)}
{cap_html}
</main>
</body></html>
"""
    out = os.path.join(ep, "index.html")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(page)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--cycle")
    a = ap.parse_args()
    cycle = current_cycle(a.cycle)
    out = build(cycle)
    if not out:
        print(f"카드 HTML 이 아직 없습니다 ({cycle}) — 메인 페이지를 만들지 않았습니다")
        return 0
    print(f"메인 페이지: {os.path.relpath(out)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
