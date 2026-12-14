#!/usr/bin/env python3
"""check_deliverable — 작업 항목의 산출물을 '결정적으로' 검사한다 (모델 판단 없이 같은 입력엔 같은 결과).

비개발 업무에는 인수 테스트가 없다. 대신 인터뷰에서 합의한 완료 기준 중 기계가 확인할 수 있는 부분을
검사 목록(checks)으로 만들어 둔다. 판단이 필요한 부분은 루브릭 리뷰어가 맡는다.

사용법
  python3 scripts/check_deliverable.py W01            # work_items.json 의 W01 검사 실행
  python3 scripts/check_deliverable.py W01 --report   # 결과를 artifacts/checks/W01.txt 에도 저장

검사 유형 (work_items.json 의 items[].checks[])
  exists            {"type":"exists"}                                 산출물 파일 존재 (path 생략 시 deliverable)
  sections          {"type":"sections","required":["요약","지표"]}     제목(#) 줄에 각 단어가 있어야 함
  words             {"type":"words","min":200,"max":1200}             단어(공백 구분) 수 범위
  forbidden         {"type":"forbidden","phrases":["확인 필요"]}       금지 표현
  pattern           {"type":"pattern","regex":"\\[출처:","min_count":3,"label":"출처 표기"}
  no_placeholders   {"type":"no_placeholders"}                        harness.json 의 자리표시자 표식 금지
  json_valid        {"type":"json_valid"}                             JSON 으로 읽혀야 함
  csv_columns       {"type":"csv_columns","required":["id","분류"]}    CSV 헤더에 필수 열
  command           {"type":"command","run":"make test"}              명령 종료 코드 0 (개발 업무의 테스트 등)
"""

import argparse
import csv
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import harnesslib as hl  # noqa: E402


def _read(p):
    with open(p, encoding="utf-8", errors="replace") as f:
        return f.read()


def run_check(check, item, cfg):
    """(ok, 한 줄 설명) 을 돌려준다."""
    ctype = check.get("type")
    target = hl.render(check.get("path") or item.get("deliverable") or "", cfg)
    full = hl.path(target) if target else ""
    label = check.get("label") or ctype

    if ctype == "command":
        cmd = check["run"]
        if cmd.split()[0] == "python3":
            cmd = '"' + sys.executable + '"' + cmd[len("python3"):]
        proc = subprocess.run(cmd, shell=True, cwd=hl.ROOT, capture_output=True, text=True,
                              timeout=check.get("timeout", 600))
        tail = (proc.stdout + proc.stderr).strip().splitlines()[-3:]
        return proc.returncode == 0, f"command `{check['run']}` → exit {proc.returncode} {' | '.join(tail)}"

    if not target:
        return False, f"{label}: 검사할 파일 경로가 없습니다 (deliverable 또는 path 필요)"
    if not os.path.exists(full):
        return False, f"{label}: {target} 이(가) 없습니다"
    if ctype == "exists":
        return True, f"exists: {target}"

    text = _read(full)
    if ctype == "sections":
        headings = [re.sub(r"^#{1,6}\s+", "", ln.strip()) for ln in text.splitlines() if re.match(r"^\s*#{1,6}\s+\S", ln)]
        missing = [s for s in check.get("required", []) if not any(h == s or h.startswith(s + " ") or h.startswith(s)
                                                                 and not re.match(r"[0-9A-Za-z가-힣]", h[len(s):len(s) + 1] or " ")
                                                                 for h in headings)]
        return not missing, ("sections: 모두 있음" if not missing else f"sections: 빠진 제목 {missing}")
    if ctype == "words":
        n = len(text.split())
        lo, hi = check.get("min", 0), check.get("max", 10 ** 9)
        return lo <= n <= hi, f"words: {n} (허용 {lo}~{hi if hi < 10 ** 9 else '∞'})"
    if ctype == "forbidden":
        found = [p for p in check.get("phrases", []) if p in text]
        return not found, ("forbidden: 없음" if not found else f"forbidden: 금지 표현 {found}")
    if ctype == "pattern":
        n = len(re.findall(check["regex"], text))
        need = check.get("min_count", 1)
        return n >= need, f"{label}: {n}회 (최소 {need})"
    if ctype == "no_placeholders":
        markers = check.get("markers") or cfg.get("placeholder_markers", [])
        found = [m for m in markers if m in text]
        return not found, ("no_placeholders: 없음" if not found else f"no_placeholders: 남은 표식 {found}")
    if ctype == "json_valid":
        try:
            json.loads(text)
            return True, "json_valid: OK"
        except ValueError as e:
            return False, f"json_valid: {e}"
    if ctype == "csv_columns":
        with open(full, encoding="utf-8-sig", newline="") as f:
            header = next(csv.reader(f), [])
        missing = [c for c in check.get("required", []) if c not in header]
        return not missing, ("csv_columns: 모두 있음" if not missing else f"csv_columns: 빠진 열 {missing}")
    return False, f"알 수 없는 검사 유형 '{ctype}'"


def check_item(item, cfg=None):
    cfg = cfg or hl.config()
    results = []
    for check in item.get("checks", []):
        try:
            results.append(run_check(check, item, cfg))
        except Exception as e:  # 검사 자체의 오류도 실패로 보고한다
            results.append((False, f"{check.get('type')}: 검사 오류 {e}"))
    return all(ok for ok, _ in results), results


def format_results(item, results):
    lines = [f"[{item['id']}] {item['title']} — 산출물: {hl.render(item.get('deliverable', '-'))}"]
    for ok, msg in results:
        lines.append(f"  {'PASS' if ok else 'FAIL'}  {msg}")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("id")
    ap.add_argument("--report", action="store_true", help="artifacts/checks/<ID>.txt 에 저장")
    args = ap.parse_args()
    cfg = hl.config()
    data = hl.read_json(hl.path(cfg["work_file"]))
    item = next((i for i in data["items"] if i["id"] == args.id), None)
    if not item:
        hl.fail(f"{args.id} 항목이 없습니다", "id 오타일 수 있습니다", "python3 scripts/work_gate.py status 로 확인하세요")
    ok, results = check_item(item, cfg)
    text = format_results(item, results)
    print(text)
    if args.report:
        d = hl.path(cfg["checks_dir"])
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, f"{item['id']}.txt"), "w", encoding="utf-8") as f:
            f.write(text + "\n")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
