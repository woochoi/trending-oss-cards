#!/usr/bin/env python3
"""selftest — 결정적 도구(check_stage·radar_step·report_run)가 결함을 잡는지 에이전트 없이 확인한다.

언제  tools/ 나 검사 기준을 바꾼 뒤, 또는 평가 전에.
입력  python3 tools/selftest.py [--keep]
동작  실제 2026-12-08 수집 결과(artifacts/evals/fixtures/radar-261208)로 평가용 주기 990101 을 만들고,
      정상 산출물 → PASS, 결함 주입(차단 레포·틀린 숫자·보류 주의 누락·빠진 판정·번호 빈틈·작은 PNG 등) → FAIL 을 기대한다.
      work_items.json·harness.json 은 건드리지 않는다. 끝나면 runs/990101, episodes/990101_oss-trending 을 지운다(--keep 이면 남김).
출력  기대와 실제를 한 줄씩, 어긋난 것이 있으면 종료 코드 1
"""
import argparse
import json
import os
import shutil
import struct
import subprocess
import sys
import zlib

from _common import ROOT, episode_dir, p, radar_dir, run_dir

T = "990101"
FIX = p("artifacts", "evals", "fixtures", "radar-261208")
results = []


def run(args):
    r = subprocess.run([sys.executable] + args, cwd=ROOT, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def expect(name, args, want_ok):
    rc, out = run(args)
    good = (rc == 0) == want_ok
    results.append(good)
    fails = [l for l in out.splitlines() if l.startswith("FAIL")]
    print(f"{'✓' if good else '✗'} {name}: 기대 {'PASS' if want_ok else 'FAIL'} → {'PASS' if rc == 0 else 'FAIL'}"
          + ("" if good else "\n    " + "\n    ".join((fails or out.splitlines())[-4:])))
    return out


def stage(s):
    return ["tools/check_stage.py", s, "--cycle", T]


def wjson(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)


def wtext(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def png(path, w, h):
    raw = b"".join(b"\x00" + b"\x00\x00\x00" * w for _ in range(h))
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw, 1)) + chunk(b"IEND", b""))


def card(n, slug, body):
    return f"""<!DOCTYPE html><html lang="ko"><head><meta charset="UTF-8"><title>{n}</title>
<link rel="stylesheet" href="../../inputs/design/styles/card.css"></head><body>
<div class="card"><header class="card-header"><img src="../../inputs/design/logo.svg" class="logo">
<span class="label">오픈소스 트렌딩 데일리</span></header><div class="page-number">{n}</div>
<section class="card-body">{body}<div class="bottom-banner">요약</div></section></div></body></html>"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--keep", action="store_true")
    a = ap.parse_args()
    for d in (run_dir(T), episode_dir(T)):
        shutil.rmtree(d, ignore_errors=True)
    shutil.copytree(FIX, radar_dir(T))
    rd, ep = radar_dir(T), episode_dir(T)
    wjson(os.path.join(rd, "status.json"), {"history_from": None, "history_broken": True, "collect_exit": 0})

    # 증가량 정답을 하나 심는다 (첫날 기록이라 전부 null 이므로)
    cand = json.load(open(os.path.join(rd, "candidates.json"), encoding="utf-8"))
    rows = {r["repo"]: r for r in cand["rows"]}
    rows["affaan-m/ECC"]["gain_1d"] = 1234
    rows["affaan-m/ECC"]["gain_7d"] = 8800
    wjson(os.path.join(rd, "candidates.json"), cand)
    by = lambda d: [r for r, x in rows.items() if x["decision"] == d]  # noqa: E731
    blocked, held, watch = by("차단")[0], by("보류")[0], by("관찰")[0]
    picks = ["affaan-m/ECC", "EL4CTEO/fast-anything", watch]

    print("== collect / drilldown")
    expect("collect 정상", stage("collect"), True)
    expect("drilldown 정상 (실제 판정 8건)", stage("drilldown"), True)
    rv = json.load(open(os.path.join(rd, "agent_review.json"), encoding="utf-8"))
    wjson(os.path.join(rd, "agent_review.json"), rv[1:])
    expect("drilldown: 판정 1건 빠짐", stage("drilldown"), False)
    wjson(os.path.join(rd, "agent_review.json"), [dict(rv[0], fit="좋음")] + rv[1:])
    expect("drilldown: fit 값 오류", stage("drilldown"), False)
    os.remove(os.path.join(rd, "agent_review.json"))
    os.makedirs(os.path.join(rd, "review_parts"))
    wjson(os.path.join(rd, "review_parts", "1.json"), rv[:4])
    wjson(os.path.join(rd, "review_parts", "2.json"), rv[4:])
    expect("merge-review: 2묶음 병합", ["tools/radar_step.py", "merge-review", "--cycle", T], True)
    merged = json.load(open(os.path.join(rd, "agent_review.json"), encoding="utf-8"))
    results.append(merged == rv)
    print(f"{'✓' if merged == rv else '✗'} merge-review 결과 = 원본 판정 (큐 순서)")
    wjson(os.path.join(rd, "review_parts", "3.json"), rv[:1])
    expect("merge-review: 중복 레포", ["tools/radar_step.py", "merge-review", "--cycle", T], False)
    shutil.rmtree(os.path.join(rd, "review_parts"))
    wjson(os.path.join(rd, "agent_review.json"), rv)
    # finalize 의 승인 확인은 실제 work_items.json 의 W02 상태를 본다 (보호 파일이라 시험용으로 바꿀 수 없음).
    # 실제 W02 가 이미 승인(done)이면 finalize 가 픽스처를 덮어써 뒤 시험이 모두 깨지므로, 그때는 실행하지 않고 건너뛴다.
    real_w02 = next((it.get("state") for it in (json.load(open(p("work_items.json"), encoding="utf-8")).get("items", []))
                     if it.get("id") == "W02"), None)
    if real_w02 == "done":
        print("- finalize: W02 승인 전 거부 — 건너뜀 (실제 W02 가 이미 승인됨, 다음 주기 시작 전 상태에서 확인)")
    else:
        expect("finalize: W02 승인 전 거부", ["tools/radar_step.py", "finalize", "--cycle", T], False)

    print("== plan")
    hdr = "| 레포 | 판정 | +1일 | +7일 | 관련도 | 겹치는 내 작업 | 한 줄 이유 |\n|---|---|---|---|---|---|---|\n"
    def row(r, dec=None, g1=None, g7=None):
        x = rows[r]
        g1 = g1 if g1 is not None else (f"+{x['gain_1d']:,}" if x["gain_1d"] is not None else "쌓는 중")
        g7 = g7 if g7 is not None else (f"+{x['gain_7d']:,}" if x["gain_7d"] is not None else "쌓는 중")
        return f"| {r} | {dec or x['decision']} | {g1} | {g7} | {x['relevance']} | {x['overlap']} | 이유 |\n"
    tail = "\n## 카드 구성\n01 표지 · 02 훅 · 03~05 레포 · 06 정리 · 07 CTA\n"
    plan = os.path.join(run_dir(T), "plan.md")
    wtext(plan, "# 계획\n\n## 선정\n" + hdr + "".join(row(r) for r in picks) + tail)
    expect("plan 정상 (3개, 증가량 일치)", stage("plan"), True)
    wtext(plan, "# 계획\n\n## 선정\n" + hdr + "".join(row(r) for r in picks + [blocked]) + tail)
    expect("plan: 차단 레포 포함", stage("plan"), False)
    wtext(plan, "# 계획\n\n## 선정\n" + hdr + row(picks[0], g1="+999") + "".join(row(r) for r in picks[1:]) + tail)
    expect("plan: +1일 숫자 틀림", stage("plan"), False)
    wtext(plan, "# 계획\n\n## 선정\n" + hdr + row(picks[1], g1="+50") + row(picks[0]) + row(picks[2]) + tail)
    expect("plan: null 증가량에 숫자를 지어냄", stage("plan"), False)
    wtext(plan, "# 계획\n\n## 선정\n" + hdr + "".join(row(r) for r in picks) + row(held) + tail)
    expect("plan: 보류에 '주의' 없음", stage("plan"), False)
    wtext(plan, "# 계획\n\n## 선정\n" + hdr + "".join(row(r) for r in picks) + row(held, dec="보류(주의)") + tail)
    expect("plan: 편입 후보·관찰이 충분한데 보류 보충", stage("plan"), False)
    wtext(plan, "# 계획\n\n## 선정\n" + hdr + "".join(row(r) for r in picks[:2]) + tail)
    expect("plan: 2개뿐", stage("plan"), False)
    wtext(plan, "# 계획\n\n## 선정\n" + hdr + "".join(row(r) for r in picks) + row(blocked).replace(blocked, blocked + "은", 1) + tail)
    expect("plan: 조사 붙은 차단 레포 행(읽을 수 없는 행)", stage("plan"), False)
    wtext(plan, "# 계획\n\n## 선정\n" + hdr.replace("+1일 |", "+1일(★) |", 1).replace("+7일 |", "+7일(★) |", 1)
          + row(picks[0], g1="+9,999") + "".join(row(r) for r in picks[1:]) + tail)
    expect("plan: 헤더 꾸밈(+1일(★))이어도 숫자 대조", stage("plan"), False)
    wtext(plan, "# 계획\n\n## 선정\n" + hdr + row(picks[2], dec="편입 후보(관찰)") + "".join(row(r) for r in picks[:2]) + tail)
    expect("plan: 판정 칸 부분 일치 '편입 후보(관찰)'", stage("plan"), False)
    # 편입 후보·관찰이 2개뿐인 날: 보류(주의) 보충은 통과해야 한다
    saved = json.load(open(os.path.join(rd, "candidates.json"), encoding="utf-8"))
    thin = json.loads(json.dumps(saved))
    keep = {"affaan-m/ECC", "EL4CTEO/fast-anything"}
    for r in thin["rows"]:
        if r["decision"] in ("편입 후보", "관찰") and r["repo"] not in keep:
            r["decision"] = "제외"
    wjson(os.path.join(rd, "candidates.json"), thin)
    wtext(plan, "# 계획\n\n## 선정\n" + hdr + "".join(row(r) for r in picks[:2]) + row(held, dec="보류(주의)") + tail)
    expect("plan: 가능한 게 2개뿐인 날 보류(주의) 보충", stage("plan"), True)
    wjson(os.path.join(rd, "candidates.json"), saved)
    wtext(plan, "# 계획\n\n## 선정\n" + hdr + "".join(row(r) for r in picks) + tail)

    print("== cards")
    def build(extra=None, skip=None, ecc_gain="+1,234", sources=True, over=None, src_repos=None):
        shutil.rmtree(ep, ignore_errors=True)
        cards = [("01", "cover", "<h1>오늘의 오픈소스 트렌딩</h1>"),
                 ("02", "hook", "<p>+1일 · +7일 증가량 기준 Top 3</p>"),
                 ("03", "repo-ecc", f"<h2>affaan-m/ECC</h2><p>+1일 {ecc_gain} · +7일 +8,800 · ★ 318.8k</p>"),
                 ("04", "repo-fast", "<h2>EL4CTEO/fast-anything</h2><p>+1일 쌓는 중</p>"),
                 ("05", "repo-watch", f"<h2>{watch}</h2><p>+7일 쌓는 중</p>"),
                 ("06", "summary", "<p>정리</p>"), ("07", "cta", "<p>팔로우</p>")]
        if extra:
            cards.insert(5, extra)
            cards = [(f"{i + 1:02d}", s, b) for i, (_, s, b) in enumerate(cards)]
        for n, slug, body in cards:
            if skip == n:
                continue
            body = (over or {}).get(slug, body)
            wtext(os.path.join(ep, f"{n}-{slug}.html"), card(n, slug, body))
        src = "".join(f"- https://github.com/{r}\n" for r in (src_repos or picks)) if sources else "- 없음\n"
        wtext(os.path.join(ep, "content.md"), "# 원고\n\n## 카드\n본문\n\n## 캡션\n캡션 #오픈소스\n\n## 출처\n" + src)
    build()
    expect("cards 정상 (7장, '+1일' 라벨은 숫자로 안 봄)", stage("cards"), True)
    build(ecc_gain="+2,000")
    expect("cards: 증가량 틀림", stage("cards"), False)
    build(ecc_gain="+8,800")
    expect("cards: +1일 자리에 7일 값", stage("cards"), False)
    build(over={"repo-ecc": "<h2>affaan-m/ECC</h2><p>하루에 +9,999. 대단</p>"})
    expect("cards: 문장 끝 '+9,999.'", stage("cards"), False)
    build(over={"repo-ecc": "<h2>affaan-m/ECC</h2><p>&#43;99,999 하루</p>"})
    expect("cards: HTML 엔티티 '&#43;'", stage("cards"), False)
    build(over={"hook": "<p>오늘 1위는 하루 +77,777</p>"})
    expect("cards: 훅 카드의 지어낸 숫자", stage("cards"), False)
    build(over={"summary": "<p>affaan-m/ECC +1,234 · EL4CTEO/fast-anything +54,321</p>"})
    expect("cards: 정리 카드(레포 2개)의 지어낸 숫자", stage("cards"), False)
    build(extra=("06", "repo-blocked", f"<h2>{blocked}</h2>"))
    expect("cards: 차단 레포 카드", stage("cards"), False)
    build(over={"summary": f"<p>번외: {blocked.upper()}</p>"})
    expect("cards: 차단 레포 대문자", stage("cards"), False)
    build(skip="04")
    expect("cards: 번호 빈틈", stage("cards"), False)
    build(sources=False)
    expect("cards: 출처 URL 없음", stage("cards"), False)
    build(over={"repo-fast": "<h2>fast-anything</h2><p data-r='EL4CTEO/fast-anything'>+1일 쌓는 중</p>"})
    expect("cards: 짧은 이름만(전체 이름은 속성에만)", stage("cards"), False)
    build(over={"summary": "<p><a href='https://github.com/affaan-m/ECC'>affaan-m/ECC</a> ★ 318.8k</p>"})
    expect("cards: <a> 링크·★ 총 별 수는 허용", stage("cards"), True)
    wjson(os.path.join(rd, "candidates.json"), thin)
    wtext(plan, "# 계획\n\n## 선정\n" + hdr + "".join(row(r) for r in picks[:2]) + row(held, dec="보류(주의)") + tail)
    build(over={"repo-watch": f"<h2>{held}</h2><p>권한 확인 · affaan-m/ECC 와 함께</p>"}, src_repos=picks[:2] + [held])
    expect("cards: 보류 레포 카드에 '주의' 없음 (다른 레포 함께 언급)", stage("cards"), False)
    build(over={"repo-watch": f"<h2>{held}</h2><p>주의 · 권한형 신호</p>"}, src_repos=picks[:2] + [held])
    expect("cards: 보류 레포 카드에 '주의' 배지", stage("cards"), True)
    wjson(os.path.join(rd, "candidates.json"), saved)
    wtext(plan, "# 계획\n\n## 선정\n" + hdr + "".join(row(r) for r in picks) + tail)
    build()

    print("== render / report")
    for f in sorted(os.listdir(ep)):
        if f.endswith(".html"):
            png(os.path.join(ep, "images", f[:-5] + ".png"), 1080, 1350)
    wjson(os.path.join(run_dir(T), "render.json"), {"cards": [{"file": f, "ok": True, "overflow": False, "font_ok": True}
                                                           for f in sorted(os.listdir(ep)) if f.endswith(".html")]})
    expect("report_run 생성", ["tools/report_run.py", "--cycle", T], True)
    expect("render 정상", stage("render"), True)
    png(os.path.join(ep, "images", "03-repo-ecc.png"), 1080, 1080)
    expect("render: PNG 크기 틀림", stage("render"), False)

    if not a.keep:
        for d in (run_dir(T), ep):
            shutil.rmtree(d, ignore_errors=True)
    ok = sum(results)
    print(f"\n== selftest {ok}/{len(results)} 기대대로" + ("" if ok == len(results) else " — 어긋난 항목을 확인하세요"))
    return 0 if ok == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
