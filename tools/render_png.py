#!/usr/bin/env python3
"""render_png — 오늘 에피소드의 카드 HTML 을 1080×1350 PNG 로 렌더한다 (W05).

언제  W04 가 끝난 뒤. 카드 내용을 고치지 않는다(고칠 게 있으면 W04 로 되돌린다).
입력  .venv/bin/python tools/render_png.py [--cycle YYMMDD] [--only 03-repo-foo.html]
출력  episodes/{cycle}_oss-trending/images/NN-slug.png · runs/{cycle}/render.json
      render.json = {cards: [{file, png, ok, overflow, clipped, font_ok, failed_requests, ms, error}]}
동작  프로젝트 루트를 로컬 HTTP 서버(127.0.0.1, 임의 포트)로 띄우고 헤드리스 Chromium 으로 연다
      (Playwright 는 file:// 에서 CSS·폰트 로드가 불안정). 폰트 로드(document.fonts.ready)를 기다린 뒤 캡처.
실패  카드별 1회 재시도. 넘침(글자가 .card 밖으로 나가거나 잘림)·폰트 미로드·CSS/로고 404 는 PNG 를 만들되 실패로 기록하고 종료 코드 1.
      렌더 전에 옛 PNG 를 지워, 실패한 카드의 옛 이미지가 정상처럼 남지 않게 한다.
      playwright 가 없으면 설치 방법(docs/SETUP.md)을 출력하고 종료 코드 2.
"""
import argparse
import functools
import http.server
import json
import os
import re
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
from _common import ROOT, current_cycle, episode_dir, run_dir, trace  # noqa: E402

W, H = 1080, 1350


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve():
    handler = functools.partial(QuietHandler, directory=ROOT)
    httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cycle")
    ap.add_argument("--only", help="한 장만 다시 렌더")
    a = ap.parse_args()
    cycle = current_cycle(a.cycle)
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("ERROR: playwright 가 없습니다 (이 파이썬: " + sys.executable + ")\n"
              "FIX:   python3 -m venv .venv && .venv/bin/pip install playwright && .venv/bin/playwright install chromium\n"
              "       그다음 .venv/bin/python tools/render_png.py  (docs/SETUP.md)")
        return 2

    ep = episode_dir(cycle)
    files = sorted(f for f in os.listdir(ep) if re.match(r"^\d\d-[a-z0-9-]+\.html$", f)) if os.path.isdir(ep) else []
    if a.only:
        want = os.path.basename(a.only)
        want = want if want.endswith(".html") else want + ".html"
        if want not in files:
            print(f"ERROR: --only {a.only} 에 맞는 카드가 없습니다. 있는 카드: {files}")
            return 1
        files = [want]
    if not files:
        print(f"ERROR: {os.path.relpath(ep, ROOT)}/ 에 카드 HTML(NN-slug.html)이 없습니다\nFIX:   W04 를 먼저 끝내세요")
        return 1
    os.makedirs(os.path.join(ep, "images"), exist_ok=True)
    rel_ep = os.path.relpath(ep, ROOT).replace(os.sep, "/")

    httpd = serve()
    base = f"http://127.0.0.1:{httpd.server_address[1]}/{rel_ep}/"
    results, t_all = [], time.monotonic()
    # 넘침: card.css 가 html/body 를 1080×1350 + overflow:hidden 으로 고정하므로 문서 스크롤 크기로는 못 잡는다.
    # 글자를 가진 요소가 .card 밖으로 나가거나, 자기 박스보다 내용이 큰(잘린) 경우를 찾는다.
    overflow_js = """() => {
        const c = document.querySelector('.card'); if (!c) return ['.card 없음'];
        const b = c.getBoundingClientRect(); const out = [];
        c.querySelectorAll('*').forEach(e => {
          const hasText = [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
          if (!hasText) return;
          const r = e.getBoundingClientRect(); if (!r.width) return;
          const cs = getComputedStyle(e);
          const outside = r.right > b.right + 1 || r.bottom > b.bottom + 1 || r.left < b.left - 1 || r.top < b.top - 1;
          const cut = cs.display !== 'inline' && cs.overflow !== 'visible' &&
                      (e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 1);
          if (outside || cut) out.push((e.className || e.tagName) + (cut ? '(잘림)' : ''));
        });
        if (c.scrollHeight > c.clientHeight + 1 || c.scrollWidth > c.clientWidth + 1) out.push('.card 내용 넘침');
        return out.slice(0, 6); }"""
    try:
        with sync_playwright() as pw:
            try:
                browser = pw.chromium.launch()
            except Exception as e:  # noqa: BLE001 — 브라우저 바이너리 없음 등
                print(f"ERROR: Chromium 을 띄울 수 없습니다: {str(e)[:200]}\n"
                      "FIX:   .venv/bin/playwright install chromium  (docs/SETUP.md)")
                return 2
            page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
            failed_req = []
            page.on("requestfailed", lambda r: failed_req.append(r.url))
            page.on("response", lambda r: r.status >= 400 and failed_req.append(f"{r.status} {r.url}"))
            for f in files:
                png = os.path.join(ep, "images", f[:-5] + ".png")
                if os.path.exists(png):  # 실패했을 때 옛 이미지가 남아 정상처럼 보이지 않게
                    os.remove(png)
                rec = {"file": f, "png": os.path.relpath(png, ROOT)}
                for attempt in (1, 2):
                    t0 = time.monotonic()
                    failed_req.clear()
                    try:
                        page.goto(base + f, wait_until="networkidle", timeout=20000)
                        page.evaluate("async () => { await document.fonts.ready; }")
                        page.wait_for_timeout(150)
                        font_ok = page.evaluate("() => document.fonts.check('32px \"Pretendard Variable\"')")
                        clipped = page.evaluate(overflow_js)
                        page.screenshot(path=png, clip={"x": 0, "y": 0, "width": W, "height": H})
                        rec.update(ok=True, clipped=clipped, overflow=bool(clipped), font_ok=bool(font_ok),
                                   failed_requests=list(failed_req)[:5], error=None)
                        break
                    except Exception as e:  # noqa: BLE001 — 카드 하나의 실패가 전체를 멈추지 않게
                        rec.update(ok=False, overflow=None, error=f"{type(e).__name__}: {e}"[:300])
                        if attempt == 1:
                            trace(cycle, "W05", "render_png", f"{f} 실패, 재시도: {rec['error'][:80]}", status="retry")
                    finally:
                        rec["ms"] = int((time.monotonic() - t0) * 1000)
                results.append(rec)
                good = rec["ok"] and not rec["overflow"] and rec.get("font_ok") and not rec.get("failed_requests")
                flag = "OK " if good else ("FAIL" if not rec["ok"] else "PROBLEM")
                print(f"{flag} {f} → {rec['png']}"
                      + (f"  넘침: {rec.get('clipped')}" if rec.get("overflow") else "")
                      + ("  폰트 미로드" if rec["ok"] and not rec.get("font_ok") else "")
                      + (f"  자원 실패: {rec.get('failed_requests')}" if rec.get("failed_requests") else "")
                      + (f"  {rec['error']}" if rec.get("error") else ""))
            browser.close()
    finally:
        httpd.shutdown()
        httpd.server_close()

    prev = {}
    rp = os.path.join(run_dir(cycle), "render.json")
    if a.only and os.path.exists(rp):  # 한 장만 다시 렌더했으면 나머지 기록은 유지
        prev = {c["file"]: c for c in json.load(open(rp, encoding="utf-8")).get("cards", [])}
    for r in results:
        prev[r["file"]] = r
    os.makedirs(run_dir(cycle), exist_ok=True)
    json.dump({"cycle": cycle, "cards": [prev[k] for k in sorted(prev)]}, open(rp, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    failed = [r["file"] for r in results if not r["ok"] or r["overflow"] or not r.get("font_ok") or r.get("failed_requests")]
    ms = (time.monotonic() - t_all) * 1000
    trace(cycle, "W05", "render_png", f"{len(results) - len(failed)}/{len(results)} 정상" + (f", 문제 {failed}" if failed else ""),
          why="카드 HTML → PNG", status="fail" if failed else "ok", duration_ms=ms)
    print(f"== 렌더 {len(results) - len(failed)}/{len(results)} 정상 · 기록 {os.path.relpath(rp, ROOT)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
