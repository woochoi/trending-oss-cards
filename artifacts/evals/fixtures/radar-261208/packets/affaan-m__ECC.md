# affaan-m/ECC
https://github.com/affaan-m/ECC
설명: The agent harness performance optimization system. Skills, instincts, memory, security, and research-first development for Claude Code, Codex, Opencode, Cursor and beyond.
유형: Skill · 언어: JavaScript · 별 318819 · 라이선스 mit · 파일 4951개
보안 스캔: SAFE 8 (Agent Snooping×1)
사용성 부족 항목: 

## 최상위 구조
.adal, .agents, .antigravity-plugin, .claude, .claude-plugin, .codebuddy, .coderabbit.yaml, .codex, .codex-plugin, .cursor, .env.example, .gemini, .gitattributes, .github, .gitignore, .gitleaksignore, .grok-plugin, .hermes, .kimi, .kiro, .markdownlint.json, .mcp.json, .npmignore, .openclaw, .opencode, .pi, .pr, .prettierrc, .qoder-plugin, .qwen, .tool-versions, .trae, .vscode, .yarnrc.yml, .zed, AGENTS.md, CHANGELOG.md, CLAUDE.md, CODE_OF_CONDUCT.md, COMMANDS-QUICK-REF.md

## README (앞 3500자)
<p align="center">
  <img src="assets/hero.png" alt="ECC - the agent harness operating system" width="100%" />
</p>

<p align="center">
  <a href="https://www.star-history.com/affaan-m/ecc">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/badge?repo=affaan-m/ECC&type=trending&theme=dark" />
      <img src="https://api.star-history.com/badge?repo=affaan-m/ECC&type=trending" alt="GitHub Trending Repository of the Day" height="46" />
    </picture>
  </a>
  <a href="https://www.star-history.com/affaan-m/ecc">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/badge?repo=affaan-m/ECC&type=rank&theme=dark" />
      <img src="https://api.star-history.com/badge?repo=affaan-m/ECC&type=rank" alt="Star History Global Rank" height="46" />
    </picture>
  </a>
</p>

<p align="center">
  <strong>Language:</strong>
  <a href="README.md">English</a> |
  <a href="docs/ar/README.md">العربية</a> |
  <a href="docs/pt-BR/README.md">Português (Brasil)</a> |
  <a href="README.zh-CN.md">简体中文</a> |
  <a href="docs/zh-TW/README.md">繁體中文</a> |
  <a href="docs/ja-JP/README.md">日本語</a> |
  <a href="docs/ko-KR/README.md">한국어</a> |
  <a href="docs/tr/README.md">Türkçe</a> |
  <a href="docs/ru/README.md">Русский</a> |
  <a href="docs/vi-VN/README.md">Tiếng Việt</a> |
  <a href="docs/th/README.md">ไทย</a> |
  <a href="docs/de-DE/README.md">Deutsch</a> |
  <a href="docs/es/README.md">Español</a> |
  <a href="docs/uk-UA/README.md">Українська</a> |
  <a href="docs/pl/README.md">Polski</a> |
  <a href="docs/bn/README.md">বাংলা</a> |
  <a href="docs/it-IT/README.md">Italiano</a>
</p>

<p align="center">
  <a href="https://discord.gg/36yGMHGFbR"><img src="https://img.shields.io/discord/1496644400590094540?logo=discord&logoColor=white&label=Discord&color=5865F2" alt="Discord" /></a>
  <a href="https://ecc.tools"><img src="https://img.shields.io/badge/Website-ecc.tools-E07856?logo=googlechrome&logoColor=white" alt="Website" /></a>
  <a href="https://github.com/apps/ecc-tools"><img src="https://img.shields.io/badge/GitHub%20App-ECC%20Tools-181717?logo=github&logoColor=white" alt="GitHub App" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="MIT license" /></a>
</p>

<p align="center">
  <a href="https://github.com/affaan-m/ECC"><img src="https://img.shields.io/github/stars/affaan-m/ECC?style=flat" alt="GitHub stars" /></a>
  <a href="https://github.com/affaan-m/ECC/forks"><img src="https://img.shields.io/github/forks/affaan-m/ECC?style=flat" alt="GitHub forks" /></a>
  <a href="https://github.com/affaan-m/ECC/graphs/contributors"><img src="https://img.shields.io/github/contributors/affaan-m/ECC?style=flat" alt="Contributors" /></a>
  <a href="https://github.com/marketplace/ecc-tools"><img src="https://img.shields.io/endpoint?url=https%3A%2F%2Fapi.ecc.tools%2Fbadge%2Finstalls&logo=github" alt="GitHub App installs" /></a>
</p>

<p align="center">
  <a href="https://www.npmjs.com/package/ecc-universal"><img src="https://img.shields.io/npm/dw/ecc-universal?label=ecc-universal&logo=npm" alt="ecc-universal npm downloads" /></a>
  <a href="https://www.npmjs.com/package/ecc-agentshield"><img src="https://img.shields.io/npm/dw/ecc-agentshield?label=ecc-agentshield&logo=npm" alt="ecc-agentshield npm downloads" /></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/-Shell-4EAA25?logo=gnu-bash&logoColor=white" alt="Shell" />

## 코드: ecc_dashboard.py (앞 60줄)
#!/usr/bin/env python3
"""
ECC Dashboard GUI
Cross-platform TkInter application for managing ECC components
"""

import sys

try:
    import tkinter as tk
    from tkinter import ttk, scrolledtext, messagebox
except ImportError:
    sys.stderr.write(
        "ECC Dashboard requires Tkinter, which is missing from this Python install.\n"
        "Install it, then re-run `npm run dashboard`:\n"
        "  Debian/Ubuntu: sudo apt-get install python3-tk\n"
        "  Fedora:        sudo dnf install python3-tkinter\n"
        "  macOS (brew):  brew install python-tk\n"
        "  Windows:       re-run the python.org installer and enable 'tcl/tk and IDLE'\n"
        "Alternatively, use the browser dashboard (no Tkinter needed): npm run dashboard:web\n"
    )
    sys.exit(1)

import os
import json
from pathlib import Path
from typing import Dict, List, Optional
import logging
import webbrowser

from scripts.lib.ecc_dashboard_runtime import launch_terminal, maximize_window

logger = logging.getLogger(__name__)

# ============================================================================
# DATA LOADERS - Load ECC data from the project
# ============================================================================

def get_project_path() -> str:
    """Get the ECC project path - assumes this script is run from the project dir"""
    return os.path.dirname(os.path.abspath(__file__))


def load_agents(project_path: str) -> List[Dict]:
    """Load agents by scanning the agents/ directory.

    Parses YAML frontmatter (name, description) from each agent file.
    The directory is the source of truth; AGENTS.md is hand-maintained
    and drifts out of sync.
    """
    agents_dir = os.path.join(project_path, "agents")
    agents: List[Dict] = []

    if os.path.isdir(agents_dir):
        for item in sorted(os.listdir(agents_dir)):
            if not item.endswith('.md'):
                continue
            agent_path = os.path.join(agents_dir, item)
            name = os.path.splitext(item)[0]
            description = ''

## 코드: install.sh (앞 60줄)
#!/usr/bin/env bash
# install.sh — Legacy shell entrypoint for the ECC installer.
#
# This wrapper resolves the real repo/package root when invoked through a
# symlinked npm bin, then delegates to the Node-based installer runtime.

# Re-exec under bash if invoked via a POSIX sh (e.g. `sh install.sh`), since
# the rest of this script relies on bash features (`set -o pipefail`, `[[`).
# Probe actual shell capability instead of trusting $BASH_VERSION, which is
# just an environment variable and could be inherited/spoofed under sh.
if ! (eval '[[ 1 == 1 ]]' >/dev/null 2>&1); then
    exec bash "$0" "$@"
fi

set -euo pipefail

SCRIPT_PATH="$0"
while [ -L "$SCRIPT_PATH" ]; do
    link_dir="$(cd "$(dirname "$SCRIPT_PATH")" && pwd)"
    SCRIPT_PATH="$(readlink "$SCRIPT_PATH")"
    [[ "$SCRIPT_PATH" != /* ]] && SCRIPT_PATH="$link_dir/$SCRIPT_PATH"
done
SCRIPT_DIR="$(cd "$(dirname "$SCRIPT_PATH")" && pwd)"

# Auto-install Node dependencies when running from a git clone.
# SECURITY: --ignore-scripts blocks preinstall/postinstall RCE from a
# compromised dependency. ECC deps are pure JS (no native build step).
if [ ! -d "$SCRIPT_DIR/node_modules" ]; then
    echo "[ECC] Installing dependencies..."
    (cd "$SCRIPT_DIR" && npm install --ignore-scripts --no-audit --no-fund --loglevel=error)
fi

# On MSYS2/Git Bash, convert the POSIX path to a Windows path so Node.js
# (a native Windows binary) receives a valid path instead of a doubled one
# like G:\g\projects\... that results from Git Bash's auto path conversion.
if command -v cygpath >/dev/null 2>&1; then
    NODE_SCRIPT="$(cygpath -w "$SCRIPT_DIR/scripts/install-apply.js")"
else
    NODE_SCRIPT="$SCRIPT_DIR/scripts/install-apply.js"
fi

exec node "$NODE_SCRIPT" "$@"


## SKILL.md: .agents/skills/agent-introspection-debugging
---
name: agent-introspection-debugging
description: Structured self-debugging workflow for AI agent failures using capture, diagnosis, contained recovery, and introspection reports. Use when an agent run fails and you need a reproducible diagnosis instead of a retry.
license: MIT
---

# Agent Introspection Debugging

Use this skill when an agent run is failing repeatedly, consuming tokens without progress, looping on the same tools, or drifting away from the intended task.

This is a workflow skill, not a hidden runtime. It teaches the agent to debug itself systematically before escalating to a human.

## When to Activate

- Maximum tool call / loop-limit failures
- Repeated retries with no forward progress
- Context growth or prompt drift that starts degrading output quality
- File-system or environment state mismatch between expectation and reality
- Tool failures that are likely recoverable with diagnosis and a smaller corrective action

## Scope Boundaries

Activate this skill for:
- capturing failure state before retrying blindly
- diagnosing common agent-specific failure patterns
- applying contained recovery actions
- producing a structured human-readable debug report

Do not use this skill as the primary source for:
- feature verification after code changes; use `verification-loop`
- framework-specific debugging when a narrower ECC skill already exists
- runtime promises the current harness cannot enforce automatically

## Four-Phase Loop

### Phase 1: Failure Capture

Before trying to recover, record the failure precisely.

Capture:
- error type, message, and stack trace when available
- last meaningful tool call sequence
- what the agent was trying to do
- current context pressure: repeated prompts, oversized pasted logs, duplicated plans, or runaway notes
- current environment assumptions: cwd, branch, relevant service state, expected files

Minimum capture template:

```markdown
## Failure Capture
- Session / task:
- Goal in progress:
- Error:
- Last successful step:
- Last failed tool / command:
- Repeated pattern seen:
- Environment assumptions to verify:
```

### Phase 2: Root-Cause Diagnosis

Match the failure to a known pattern before changing anything.

| Pattern | Likely Cause | Check |
| --- | --- | --- |
| Maximum tool calls / repeated same command | loop or no-exit observer path | inspect the last N tool calls for repetition |
| Context overflow / degraded reasoning | unbounded notes, repeated plans, oversized logs | inspect recent c

## 이슈 (전체 1012개, 열린 bug 라벨 18개, 최근 8개)
- [open] GateGuard: facts the agent states in its reply before the first Edit/Write are never credited, so ev (댓글 0, 2026-12-06)
- [open] GateGuard: read-only PowerShell with 5+ nested blocks is denied as destructive (powershell.scan-dept (댓글 0, 2026-12-05)
- [open] Cursor target writes invalid rule frontmatter (paths: instead of globs:, one file with no frontmatte (댓글 0, 2026-12-05)
- [open] mcp-health-check: a workspace MCP entry shadows the home config and the skipped probe blocks the ser (댓글 0, 2026-12-05)
- [open] skill-stocktake: scan.sh fails with "Argument list too long" once the inventory JSON exceeds 128 KiB (댓글 0, 2026-12-03)
- [open] Compatibility with the opencode V2 (댓글 0, 2026-12-03)
- [open] Feature: Add Workflow for Manual Version Bumps (댓글 0, 2026-12-02)
- [open] [Feedback] Clarify which failures HTTPX retries in the search-first example (댓글 0, 2026-12-02)