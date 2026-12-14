#!/usr/bin/env python3
"""PreToolUse 훅: 사람이 정한 기준(원본 자료·루브릭·작업 목록)과 사람 승인을 에이전트가 건드리지 못하게 한다.

Claude Code 와 Codex CLI 가 같은 스크립트를 호출한다.
- stdin: {"tool_name": ..., "tool_input": {...}, "cwd": ...}
- 차단: 종료 코드 2 + stderr 에 이유 (두 런타임 모두 이 이유를 에이전트에게 돌려준다)
- 보호 경로는 harness.json 의 protected_paths 에서 읽는다.
- 사람이 의도적으로 기준을 바꿀 때: HARNESS_ALLOW_PROTECTED_EDIT=1
"""

import json
import os
import re
import shlex
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
import harnesslib as hl  # noqa: E402

WRITE_HINTS = (">", "sed -i", "tee ", "mv ", "cp ", "rm ", "truncate", "open(", "write_text", "git checkout", "git restore", "unlink")


def normalize(p, cwd):
    if not p:
        return ""
    full = os.path.realpath(os.path.join(cwd or hl.ROOT, p))
    try:
        return os.path.relpath(full, hl.ROOT).replace(os.sep, "/")
    except ValueError:
        return p


def write_targets(command, cwd):
    """명령이 실제로 쓰는 경로들: > / >> 리다이렉트 대상, cp·mv·install·ln 의 마지막 인자, tee 인자,
    sed -i·truncate·rm·unlink 대상, python 의 open(..., 'w'). 2>&1, >/dev/null 은 제외"""
    out = []
    for m in re.finditer(r"(?<![0-9&])>{1,2}\s*([^\s;&|<>]+)", command):
        if m.group(1) not in ("/dev/null", "&1", "&2"):
            out.append(m.group(1))
    for seg in re.split(r"[;&|]+", command):
        try:
            toks = shlex.split(seg)
        except ValueError:
            toks = seg.split()
        if not toks:
            continue
        while toks and re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", toks[0]):
            toks = toks[1:]
        if not toks:
            continue
        cmd, args = os.path.basename(toks[0]), [t for t in toks[1:] if not t.startswith("-")]
        if cmd in ("cp", "mv", "install", "ln", "rsync") and args:
            out.append(args[-1])
        elif cmd in ("tee", "truncate", "rm", "unlink", "rmdir", "touch", "chmod"):
            out += args
        elif cmd == "sed" and any(t.startswith("-i") for t in toks[1:]):
            out += args[1:]
        elif cmd == "git" and args[:1] in (["checkout"], ["restore"], ["rm"], ["mv"]):
            out += args[1:]
    for m in re.finditer(r"open\(\s*['\"]([^'\"]+)['\"]\s*,\s*['\"][wax+]", command):
        out.append(m.group(1))
    for m in re.finditer(r"(?:write_text|write_bytes|unlink|rmtree|remove|rename|replace|copy2?|copyfile|copytree)\(\s*['\"]([^'\"]+)['\"]", command):
        out.append(m.group(1))
    return [normalize(t, cwd) for t in out]


def is_protected(rel, protected):
    return any(rel == q.rstrip("/") or rel.startswith(q if q.endswith("/") else q + "/") or rel == q for q in protected)


def block(target, how, extra=""):
    print(
        f"BLOCKED: {target} ({how}).\n"
        "WHY: 원본 자료·루브릭·작업 목록은 사람이 정한 기준입니다. 에이전트가 기준을 바꾸면 "
        "'기준을 만족시키는' 대신 '기준을 바꾸는' 지름길이 열립니다." + extra + "\n"
        "FIX: 산출물(outputs 등)을 고쳐 기준을 만족시키세요. 상태 변경은 python3 scripts/work_gate.py 로 하세요. "
        "기준 자체가 틀렸다고 판단되면 작업을 멈추고 사람에게 이유를 보고하세요.",
        file=sys.stderr,
    )
    sys.exit(2)


def main():
    if os.environ.get("HARNESS_ALLOW_PROTECTED_EDIT") == "1":
        return 0
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0
    protected = hl.config().get("protected_paths", [])
    tool = str(event.get("tool_name", ""))
    tin = event.get("tool_input") or {}
    cwd = event.get("cwd") or hl.ROOT

    if isinstance(tin, dict):
        for key in ("file_path", "path", "notebook_path"):
            rel = normalize(tin.get(key), cwd)
            if rel and is_protected(rel, protected):
                block(rel, f"{tool} 도구로 직접 편집")

    blob = tin if isinstance(tin, str) else json.dumps(tin, ensure_ascii=False)
    for m in re.finditer(r"\*\*\* (?:Add|Update|Delete) File: ([^\n\\\"]+)", blob):
        rel = normalize(m.group(1).strip(), cwd)
        if is_protected(rel, protected):
            block(rel, "패치로 편집")

    command = ""
    if isinstance(tin, dict):
        command = tin.get("command") or tin.get("cmd") or ""
        if isinstance(command, list):
            command = " ".join(map(str, command))
    if command:
        flat = re.sub(r"[\\'\"]", "", command)
        if re.search(r"work_gate\.py\b.*\bapprove\b", flat):
            block("work_gate.py approve", "사람 전용 명령",
                  " 승인은 사람이 결과를 보고 내리는 결정이므로 에이전트가 대신할 수 없습니다.")
        if re.search(r"\bpython[0-9.]*\s+(?:-\S+\s+)*(?:\S*/)?work_gate\.py\s+cycle\b", flat):
            block("work_gate.py cycle", "사람·run_daily 전용 명령",
                  " 주기 전환은 이전 주기의 기록을 초기화하므로 사람이 정합니다.")
        if re.search(r"\bpython[0-9.]*\s+(?:-\S+\s+)*(?:\S*/)?radar_step\.py\s+collect\b[^;&|\n]*--force", flat):
            block("radar_step.py collect --force", "사람 전용 옵션", " 다시 수집은 그날의 판정·결과를 지웁니다.")
        if re.search(r"HARNESS_ALLOW_PROTECTED_EDIT", flat):
            block("HARNESS_ALLOW_PROTECTED_EDIT", "보호 해제 시도", " 보호 해제는 사람이 자기 셸에서만 씁니다.")
        for target in write_targets(command, cwd):
            if is_protected(target, protected):
                block(target, "셸 명령으로 쓰기 시도")
        # 인라인 코드(python -c, heredoc, node -e …)는 쓰기 대상을 알 수 없으므로, 보호 경로를 언급하면 막는다
        if re.search(r"\b(python3?|node|perl|ruby)\b[^|;&]*\s-[ce]\b|<<", command):
            for q in protected:
                if q.rstrip("/") in command:
                    block(q, "인라인 코드에서 보호 경로 언급", " 인라인 스크립트는 무엇을 쓰는지 훅이 확인할 수 없습니다. 스크립트 파일로 만들거나 Read/Write 도구를 쓰세요.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
