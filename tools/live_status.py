#!/usr/bin/env python3
"""live_status — 실행 중 상태를 한 화면으로 보여 주는 실시간 페이지 (runs/{cycle}/live.html, 읽기 전용 관찰 화면).

언제  자동: tools/trace.py 가 trace 를 한 줄 쓸 때마다, run_daily 가 단계를 시작·끝낼 때와 수집 중 15초마다.
      수동: python3 tools/live_status.py [--cycle YYMMDD]
입력  work_items.json(상태) · runs/{cycle}/live_run.json(run_daily 가 쓰는 '지금 하는 일') · trace.jsonl(최근 도구 호출)
      · cost.jsonl(호출 수·비용) · radar/status.json·packets/(수집 진행)
출력  runs/{cycle}/live.html — 실행 중이면 10초마다 스스로 새로 고친다(스크롤 유지). 실행이 멈추면(승인 대기·완료·중단) 새로 고침도 멈춘다
      report.html(W05 산출물, 리뷰 대상)과 달리 검사·리뷰 대상이 아니다 — 언제 다시 만들어도 된다. 공개 사이트·레포에는 넣지 않는다
실패  읽을 파일이 없으면 그 칸을 비워 두고 계속한다. 쓰기에 실패해도 종료 코드 0 (실행을 막지 않음, 경고만)
"""
import argparse
import datetime as dt
import glob
import html
import json
import os
import sys

from _common import current_cycle, load_json, p, radar_dir, run_dir

E = html.escape
REFRESH_SEC = 10


def jsonl(path):
    out = []
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    out.append(json.loads(line))
                except ValueError:
                    pass
    except OSError:
        pass
    return out


def epoch_ms(iso):
    try:
        return int(dt.datetime.fromisoformat(str(iso)).timestamp() * 1000)
    except (TypeError, ValueError):
        return None


def build(cycle):
    rd = run_dir(cycle)
    os.makedirs(rd, exist_ok=True)
    items = (load_json(p("work_items.json"), {}) or {}).get("items", [])
    run = load_json(os.path.join(rd, "live_run.json"), {}) or {}
    traces = jsonl(os.path.join(rd, "trace.jsonl"))
    costs = jsonl(os.path.join(rd, "cost.jsonl"))
    status = load_json(os.path.join(radar_dir(cycle), "status.json"), {}) or {}
    packets = len(glob.glob(os.path.join(radar_dir(cycle), "packets", "*.md")))
    now = dt.datetime.now()
    phase = run.get("phase") or "idle"
    states = [it.get("state") for it in items]
    done_n = sum(1 for s in states if s == "done")
    live = phase in ("collect", "agent")

    # 지금 하는 일
    started = epoch_ms(run.get("started_at"))
    if phase == "collect":
        doing = (f"W01 수집·스캔 중 — 패킷 {packets}개"
                 + (f" · 풀 {status.get('pool')}" if status.get("pool") else "")
                 + " (보통 15~25분)")
    elif phase == "agent":
        doing = f"{run.get('item', '?')} {run.get('title', '')} — 에이전트 호출 {run.get('call', '?')}/{run.get('max_calls', '?')}"
    elif phase == "stopped":
        doing = f"실행 멈춤 — {run.get('note', '')}"
    else:
        doing = "실행 중인 run_daily 없음 (대화형 세션에서 진행 중이면 아래 도구 호출 기록만 갱신됩니다)"

    cost_sum = sum((c.get("total_cost_usd") or 0) for c in costs)
    agent_ms = sum((c.get("duration_ms") or 0) for c in costs)
    rows = []
    for t in reversed(traces[-40:]):
        ts = epoch_ms(t.get("ts"))
        rows.append(f"<tr><td class='m t' data-ts='{ts or ''}'>{E(str(t.get('ts', ''))[11:19])}</td><td>{E(str(t.get('step', '')))}</td>"
                    f"<td>{E(str(t.get('tool', '')))}</td><td class='{'bad' if t.get('status') == 'fail' else ''}'>{E(str(t.get('status', '')))}</td>"
                    f"<td>{E(str(t.get('summary', ''))[:160])}</td></tr>")
    chips = "".join(f"<span class='chip s-{E(it.get('state', ''))}' title='{E(it.get('state', ''))}'>{E(it['id'])}<small>{E(it.get('state', ''))}</small></span>"
                    for it in items)
    gen = int(now.timestamp() * 1000)

    doc = f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>실시간 상태 {E(cycle)}</title>
<style>
:root{{color-scheme:light dark;--bg:#fff;--fg:#1a1a1a;--mute:#666;--line:#e3e3e3;--acc:#E8590C;--bad:#c92a2a;--ok:#2b8a3e}}
@media (prefers-color-scheme:dark){{:root{{--bg:#141414;--fg:#eee;--mute:#999;--line:#2c2c2c}}}}
body{{font-family:-apple-system,'Pretendard',sans-serif;background:var(--bg);color:var(--fg);margin:28px;max-width:1100px}}
h1{{font-size:22px;margin:0 0 4px}} .m{{color:var(--mute)}} a{{color:var(--acc)}}
.now{{border:2px solid var(--acc);border-radius:10px;padding:14px 18px;margin:16px 0;font-size:17px}}
.now.idle{{border-color:var(--line)}} .now b{{font-size:13px;color:var(--acc);display:block;margin-bottom:4px}}
.chips{{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0}} .chip{{border:1px solid var(--line);border-radius:8px;padding:6px 10px;font-weight:700}}
.chip small{{display:block;font-weight:400;font-size:11px;color:var(--mute)}}
.s-done{{border-color:var(--ok)}} .s-done small{{color:var(--ok)}} .s-active{{border-color:var(--acc);background:rgba(232,89,12,.1)}}
.s-awaiting_approval{{border-color:var(--acc)}} .s-awaiting_approval small{{color:var(--acc)}} .s-blocked{{border-color:var(--bad)}}
table{{border-collapse:collapse;width:100%;font-size:13px}} td,th{{border-bottom:1px solid var(--line);padding:5px 7px;text-align:left;vertical-align:top}}
th{{color:var(--mute)}} .bad{{color:var(--bad)}} .warn{{color:var(--bad);font-weight:700}}
</style></head><body>
<h1>실시간 상태 — 주기 {E(cycle)}</h1>
<div class="m">갱신 {E(now.strftime('%H:%M:%S'))} · {'실행 중이라 ' + str(REFRESH_SEC) + '초마다 자동 새로 고침' if live else '실행 중이 아니라 자동 새로 고침 안 함'} · <a href="report.html">실행 리포트 (report.html)</a> · <span id="stale"></span></div>
<div class="now {'' if live else 'idle'}"><b>지금 하는 일</b>{E(doing)} <span class="m" id="el"></span></div>
<div class="chips">{chips}</div>
<div class="m">진행 {done_n}/{len(items)} done · 에이전트 호출 {len(costs)}회 · 에이전트 시간 {agent_ms / 60000:.1f}분 · 비용 ${cost_sum:.2f}</div>
<h3>최근 도구 호출 (새 것이 위, 최대 40줄)</h3>
<table><tr><th>시각</th><th>단계</th><th>도구</th><th>상태</th><th>결과</th></tr>{''.join(rows) or "<tr><td colspan=5 class='m'>아직 기록 없음</td></tr>"}</table>
<p class="m">이 화면은 보여 주기만 합니다. 승인·반려는 report.html 의 명령을 복사해 터미널에서 실행합니다.</p>
<script>(function(){{
var gen={gen}, started={started or 'null'}, live={'true' if live else 'false'}, k='live-scroll-{E(cycle)}';
function fmt(ms){{var s=Math.max(0,Math.round(ms/1000)); return s<90? s+'초' : Math.floor(s/60)+'분 '+(s%60)+'초';}}
try{{var y=sessionStorage.getItem(k); if(y) window.addEventListener('load',function(){{window.scrollTo(0,+y);}});}}catch(e){{}}
function tick(){{
  if(live && started){{ document.getElementById('el').textContent='· 경과 '+fmt(Date.now()-started); }}
  var age=Date.now()-gen;
  if(live && age>20*60000){{ var s=document.getElementById('stale'); s.className='warn'; s.textContent='⚠ '+Math.round(age/60000)+'분째 갱신 없음 — 실행이 멈췄을 수 있습니다 (터미널 확인)'; }}
}}
tick(); setInterval(tick,1000);
if(live && Date.now()-gen < 3*3600*1000) setTimeout(function(){{try{{sessionStorage.setItem(k,window.scrollY);}}catch(e){{}} location.reload();}}, {REFRESH_SEC * 1000});
}})();</script></body></html>"""
    out = os.path.join(rd, "live.html")
    tmp = out + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(doc)
    os.replace(tmp, out)  # 새로 고치는 순간 반쯤 쓴 파일을 보지 않게
    return out


def set_run(cycle, **fields):
    """run_daily 가 '지금 하는 일'을 적는다 (runs/{cycle}/live_run.json). 실패해도 조용히 넘어간다"""
    try:
        path = os.path.join(run_dir(cycle), "live_run.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(fields, f, ensure_ascii=False)
        build(cycle)
    except Exception as e:  # noqa: BLE001 — 관찰 화면 때문에 실행을 멈추지 않는다
        print(f"WARN: live.html 갱신 실패: {e}", file=sys.stderr)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--cycle")
    a = ap.parse_args()
    try:
        print("실시간 상태: " + os.path.relpath(build(current_cycle(a.cycle)), p()))
    except Exception as e:  # noqa: BLE001
        print(f"WARN: live.html 갱신 실패: {e}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
