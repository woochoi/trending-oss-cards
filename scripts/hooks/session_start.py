#!/usr/bin/env python3
"""SessionStart 훅: 새 세션이 '출근 루틴'을 건너뛰지 않도록 현재 상태를 컨텍스트로 넣는다 (stdout)."""

import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import harnesslib as hl  # noqa: E402


def section(text, title):
    m = re.search(rf"^## {re.escape(title)}\s*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    return m.group(1).strip() if m else "(없음)"


def main():
    cfg = hl.config()
    status = subprocess.run([sys.executable, hl.path("scripts", "work_gate.py"), "status"], cwd=hl.ROOT,
                            capture_output=True, text=True)
    progress = ""
    if os.path.exists(hl.path(cfg["progress_file"])):
        with open(hl.path(cfg["progress_file"]), encoding="utf-8") as f:
            progress = f.read()
    print(f"[하네스 출근 브리핑 — {cfg.get('title') or cfg.get('name', '')}]")
    print((status.stdout + status.stderr).strip())
    print("\n[PROGRESS — 다음 단계]")
    print(section(progress, "다음 단계"))
    gates = cfg.get("approval_gates") or []
    if gates:
        print("\n[사람 승인 지점 — 여기서는 반드시 멈추고 묻는다]\n- " + "\n- ".join(gates))
    print("\n규칙: 한 번에 한 항목(WIP=1). 완료는 work_gate.py verify 로만. 기준 파일은 고치지 않는다.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
