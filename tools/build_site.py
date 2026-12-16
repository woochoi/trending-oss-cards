#!/usr/bin/env python3
"""build_site — GitHub Pages 에 올릴 정적 사이트를 _site/ 에 만든다 (읽기 전용 결과 화면).

언제  GitHub Actions(pages.yml)가 매 실행 뒤 호출한다. 로컬 미리보기: python3 tools/build_site.py && open _site/index.html
입력  runs/<YYMMDD>/ (agent_logs 제외) · episodes/<YYMMDD>_oss-trending/ · inputs/design/styles · inputs/design/logo.svg
      work_items.json · harness.json (현재 주기·상태)
출력  _site/index.html            첫 화면: 최신 주기 상태·승인 대기·카드 보기·실행 리포트·지난 주기 목록
      _site/runs/<c>/…            report.html(trace·비용·승인 칸), plan.md, radar/dashboard.html 등
      _site/episodes/<c>_…/…      카드 HTML·PNG·index.html(카드 한 페이지 보기)·content.md
      _site/inputs/design/…       카드 HTML 이 상대 경로로 부르는 CSS·로고
실패  runs/ 가 비어 있어도 첫 화면은 만든다 (아직 실행 전 안내). 오류 시 종료 1
"""
import argparse
import html
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {"agent_logs", "review_parts", "__pycache__"}  # 원본 에이전트 출력·중간 산출물은 공개하지 않는다
SKIP_FILES = {".DS_Store", "live.html", "live.html.tmp", "live_run.json"}  # 실시간 상태는 로컬 실행 중에만 의미가 있다


def load(path, default=None):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def copy_tree(src, dst):
    for base, dirs, files in os.walk(src):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        rel = os.path.relpath(base, src)
        os.makedirs(os.path.join(dst, rel), exist_ok=True)
        for f in files:
            if f not in SKIP_FILES:
                shutil.copy2(os.path.join(base, f), os.path.join(dst, rel, f))


def cycles():
    d = os.path.join(ROOT, "runs")
    return sorted((c for c in os.listdir(d) if c.isdigit() and os.path.isdir(os.path.join(d, c))), reverse=True) if os.path.isdir(d) else []


def badge(state):
    color = {"done": "#3fb950", "awaiting_approval": "#ff6b35", "active": "#58a6ff", "blocked": "#f85149"}.get(state, "#8b949e")
    return f"<span class='st' style='border-color:{color};color:{color}'>{html.escape(state or '-')}</span>"


def page(repo, cur, items, cyc):
    e = html.escape
    rows = "".join(f"<tr><td>{e(it['id'])}</td><td>{e(it.get('title', ''))}</td><td>{badge(it.get('state'))}</td></tr>" for it in items)
    waiting = [it for it in items if it.get("state") == "awaiting_approval"]
    actions = f"https://github.com/{repo}/actions" if repo else "#"
    if waiting:
        w = waiting[0]
        wait_html = (f"<div class='box warn'><b>사람 승인 대기: {e(w['id'])} {e(w.get('title', ''))}</b><br>"
                     f"결과를 확인한 뒤, 레포 쓰기 권한이 있는 사람이 Actions → <b>approve</b> 워크플로에서 "
                     f"item={e(w['id'])} 으로 실행하면 다음 단계가 이어집니다. "
                     f"<a href='{actions}/workflows/approve.yml'>approve 워크플로 열기</a></div>")
    else:
        wait_html = ""
    latest = ""
    if cur and os.path.isdir(os.path.join(ROOT, "runs", cur)):
        ep = f"episodes/{cur}_oss-trending/index.html"
        has_ep = os.path.exists(os.path.join(ROOT, ep))
        latest = (f"<div class='links'><a class='btn' href='runs/{cur}/report.html'>실행 리포트 (trace·비용·승인)</a>"
                  + (f"<a class='btn' href='{ep}'>카드뉴스 보기</a>" if has_ep else "<span class='muted'>카드는 아직 없음 (W04 전)</span>")
                  + (f"<a class='btn ghost' href='runs/{cur}/radar/dashboard.html'>수집 대시보드</a>"
                     if os.path.exists(os.path.join(ROOT, "runs", cur, "radar", "dashboard.html")) else "")
                  + "</div>")
    past = "".join(
        f"<li><a href='runs/{c}/report.html'>{c} 리포트</a>"
        + (f" · <a href='episodes/{c}_oss-trending/index.html'>카드</a>" if os.path.exists(os.path.join(ROOT, "episodes", f"{c}_oss-trending", "index.html")) else "")
        + "</li>" for c in cyc if os.path.exists(os.path.join(ROOT, "runs", c, "report.html")))
    repo_link = f"<a href='https://github.com/{repo}'>GitHub 레포</a> · <a href='{actions}'>Actions (실행 기록)</a>" if repo else ""
    return f"""<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>오픈소스 트렌딩 데일리 카드뉴스</title>
<style>
body{{margin:0;background:#0b0b0c;color:#e6e6e6;font:15px/1.6 -apple-system,BlinkMacSystemFont,'Pretendard',sans-serif}}
main{{max-width:880px;margin:0 auto;padding:40px 20px}}h1{{font-size:26px;margin:0 0 6px}}h2{{font-size:18px;margin:32px 0 10px}}
.muted{{color:#8b949e}}a{{color:#ff8a5c}}table{{width:100%;border-collapse:collapse}}td{{padding:8px;border-bottom:1px solid #222}}
.st{{border:1px solid;border-radius:10px;padding:1px 8px;font-size:12px}}.box{{border:1px solid #333;border-radius:10px;padding:14px;margin:16px 0}}
.warn{{border-color:#ff6b35;background:#1f130d}}.links{{display:flex;gap:10px;flex-wrap:wrap;margin:14px 0}}
.btn{{background:#ff6b35;color:#fff;text-decoration:none;padding:9px 14px;border-radius:8px;font-weight:600}}
.btn.ghost{{background:transparent;border:1px solid #ff6b35;color:#ff8a5c}}code{{background:#161b22;padding:1px 5px;border-radius:4px}}
</style></head><body><main>
<h1>오픈소스 트렌딩 데일리 카드뉴스</h1>
<p class="muted">매일 GitHub 트렌딩(별 증가량) 레포를 수집·보안 스캔·판정하고, 내 작업과 겹치며 안전한 Top 3~5개를 인스타그램 카드뉴스로 만드는 에이전트 워크플로의 결과 화면입니다. {repo_link}</p>
<h2>현재 주기 {e(cur or '-')}</h2>
{wait_html}
<table>{rows}</table>
{latest}
<h2>지난 주기</h2><ul>{past or "<li class='muted'>아직 없음</li>"}</ul>
<h2>직접 실행해 보기</h2>
<ol>
<li>이 레포를 Fork 하고, Settings → Secrets and variables → Actions 에 <code>ANTHROPIC_API_KEY</code> 를 넣습니다.</li>
<li>Settings → Pages → Source 를 <b>GitHub Actions</b> 로 둡니다.</li>
<li>Actions → <b>daily</b> → Run workflow. 수집부터 드릴다운까지 돌고 승인①(W02)에서 멈춥니다.</li>
<li>이 화면에서 결과를 확인하고 Actions → <b>approve</b> 로 승인하면 카드 작성·PNG 렌더까지 이어지고 승인②(W05)에서 다시 멈춥니다.</li>
</ol>
<p class="muted">자세한 설명: 레포의 README.md</p>
</main></body></html>"""


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=os.path.join(ROOT, "_site"))
    ap.add_argument("--repo", default=os.environ.get("GITHUB_REPOSITORY", ""), help="owner/repo (기본: GITHUB_REPOSITORY)")
    a = ap.parse_args()
    out = a.out
    if os.path.isdir(out):
        shutil.rmtree(out)
    os.makedirs(out)
    cyc = cycles()
    for c in cyc:
        copy_tree(os.path.join(ROOT, "runs", c), os.path.join(out, "runs", c))
    ep_root = os.path.join(ROOT, "episodes")
    if os.path.isdir(ep_root):
        for d in os.listdir(ep_root):
            if os.path.isdir(os.path.join(ep_root, d)):
                copy_tree(os.path.join(ep_root, d), os.path.join(out, "episodes", d))
    design = os.path.join(ROOT, "inputs", "design")
    copy_tree(os.path.join(design, "styles"), os.path.join(out, "inputs", "design", "styles"))
    if os.path.exists(os.path.join(design, "logo.svg")):
        shutil.copy2(os.path.join(design, "logo.svg"), os.path.join(out, "inputs", "design", "logo.svg"))
    cur = str((load(os.path.join(ROOT, "harness.json"), {}) or {}).get("current_cycle", "") or (cyc[0] if cyc else ""))
    items = (load(os.path.join(ROOT, "work_items.json"), {}) or {}).get("items", [])
    with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as f:
        f.write(page(a.repo, cur, items, cyc))
    open(os.path.join(out, ".nojekyll"), "w").close()  # _ 로 시작하는 경로도 그대로 서빙
    n = sum(len(fs) for _, _, fs in os.walk(out))
    print(f"OK  _site 생성: 파일 {n}개 · 주기 {len(cyc)}개 · 현재 {cur or '-'} → {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
