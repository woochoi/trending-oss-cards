# NousResearch/hermes-agent
https://github.com/NousResearch/hermes-agent
설명: The agent that grows with you
유형: Skill · 언어: Python · 별 273095 · 라이선스 noassertion · 파일 31865개
보안 스캔: CAUTION 41 (Excessive Agency×3, Supply Chain×2, Memory Poisoning×1, Data Exfiltration×1)
사용성 부족 항목: 허용형 라이선스, 이슈 과부하 아님

## 최상위 구조
.coderabbit.yaml, .dockerignore, .env.example, .envrc, .gitattributes, .github, .gitignore, .hadolint.yaml, .mailmap, .npmrc, .nvmrc, .oxfmtrc.json, .python-version, AGENTS.md, CONTRIBUTING.es.md, CONTRIBUTING.md, Dockerfile, LICENSE, README.es.md, README.md, README.ur-pk.md, README.zh-CN.md, SECURITY.es.md, SECURITY.md, SOUL.md, acp_adapter, activate, activate.fish, activate.ps1, agent, approval, apps, assets, batch_runner.py, bots, browser, cli-config.yaml.example, cli.py, contributors, cron

## README (앞 3500자)
<p align="center">
  <img src="assets/banner.png" alt="Hermes Agent" width="100%">
</p>

# Hermes Agent ☤
<p align="center">
  <a href="https://hermes-agent.nousresearch.com/">Hermes Agent</a> | <a href="https://hermes-agent.nousresearch.com/">Hermes Desktop</a>
</p>
<p align="center">
  <a href="https://hermes-agent.nousresearch.com/docs/"><img src="https://img.shields.io/badge/Docs-hermes--agent.nousresearch.com-FFD700?style=for-the-badge" alt="Documentación"></a>
  <a href="https://discord.gg/NousResearch"><img src="https://img.shields.io/badge/Discord-5865F2?style=for-the-badge&logo=discord&logoColor=white" alt="Discord"></a>
  <a href="https://github.com/NousResearch/hermes-agent/blob/main/LICENSE"><img src="https://img.shields.io/badge/Licencia-MIT-green?style=for-the-badge" alt="Licencia: MIT"></a>
  <a href="https://nousresearch.com"><img src="https://img.shields.io/badge/Creado%20por-Nous%20Research-blueviolet?style=for-the-badge" alt="Creado por Nous Research"></a>
  <a href="README.md"><img src="https://img.shields.io/badge/Lang-English-blue?style=for-the-badge" alt="English"></a>
  <a href="README.zh-CN.md"><img src="https://img.shields.io/badge/Lang-中文-red?style=for-the-badge" alt="中文"></a>
  <a href="README.ur-pk.md"><img src="https://img.shields.io/badge/Lang-اردو-green?style=for-the-badge" alt="اردو"></a>
</p>

**El agente de IA con mejora continua creado por [Nous Research](https://nousresearch.com).** Es el único agente con un bucle de aprendizaje integrado: crea habilidades a partir de la experiencia, las mejora durante el uso, se impulsa a sí mismo a persistir el conocimiento, busca en sus propias conversaciones pasadas y construye un modelo cada vez más profundo de quién eres a lo largo de las sesiones. Ejecútalo en un VPS de $5, un clúster de GPUs o infraestructura sin servidor que cuesta casi nada cuando está inactivo. No está atado a tu laptop — habla con él desde Telegram mientras trabaja en una VM en la nube.

Usa cualquier modelo que quieras — [Nous Portal](https://portal.nousresearch.com), [OpenRouter](https://openrouter.ai) (más de 200 modelos), [NovitaAI](https://novita.ai), [NVIDIA NIM](https://build.nvidia.com) (Nemotron), [Xiaomi MiMo](https://platform.xiaomimimo.com), [z.ai/GLM](https://z.ai), [Kimi/Moonshot](https://platform.moonshot.ai), [MiniMax](https://www.minimax.io), [Hugging Face](https://huggingface.co), OpenAI, o tu propio endpoint. Cambia con `hermes model` — sin cambios de código, sin dependencias.

<table>
<tr><td><b>Una interfaz de terminal real</b></td><td>TUI completa con edición multilínea, autocompletado de comandos, historial de conversaciones, interrupción y redirección, y salida de herramientas en streaming.</td></tr>
<tr><td><b>Vive donde tú vives</b></td><td>Telegram, Discord, Slack, WhatsApp, Signal y CLI — todo desde un único proceso gateway. Transcripción de notas de voz, continuidad de conversación entre plataformas.</td></tr>
<tr><td><b>Un bucle de aprendizaje cerrado</b></td><td>Memoria curada por el agente con recordatorios periódicos. Creación autónoma de habilidades tras tareas complejas. Las habilidades mejoran solas durante el uso. Búsqueda FTS5 de sesiones con resumención por LLM para recuperación entre sesiones. Modelado de usuario dialéctico <a href="https://github.com/plastic-labs/honcho">Honcho</a>. Compatible con el estándar abierto de <a href="https://agentskills.io">agentskills.io</a>.</td></tr>
<tr><td><b>Automatizaciones programadas</b></td><td>Planificador cr

## 코드: run_agent.py (앞 60줄)
#!/usr/bin/env python3
"""AIAgent: the tool-calling agent runner (conversation loop, tool execution, session lifecycle).

    from run_agent import AIAgent
    agent = AIAgent(base_url="http://localhost:30000/v1", model="claude-opus-4-20250514")
    response = agent.run_conversation("Tell me about the latest Python updates")
"""

# hermes_bootstrap must be the very first import (UTF-8 stdio on Windows; no-op on POSIX).
try:
    import hermes_bootstrap
except ModuleNotFoundError as exc:  # partial `hermes update` left the bootstrap unregistered
    if exc.name != "hermes_bootstrap" and not "hermes_bootstrap".startswith(f"{exc.name}."):
        raise  # the bootstrap exists but cannot load: skipping it would skip PM activation

import sys

# `hermes-agent` runs this module without hermes_cli.main, which repairs a `hermes update` killed
# while git wrote the new tree; do it here, before importing anything else from the checkout.
if "hermes_cli.main" not in sys.modules:
    from hermes_cli import _early_recovery

    if _early_recovery.restore_interrupted_pull():
        _early_recovery.relaunch_after_restore()

import json
import logging
logger = logging.getLogger(__name__)
import os
import re
import time
import threading
import uuid
import warnings
from typing import List, Dict, Any, Optional, Callable
from datetime import datetime
from pathlib import Path

from agent.session_source import CLI_FAMILY_SOURCES, session_source_for
from hermes_constants import get_hermes_home
from hermes_cli._startup_fast import project_root_str


def _launch_cwd_for_session(source: str) -> Optional[str]:
    """cwd to stamp on a new session row (``hermes -c`` / ``--resume``), or None.

    Only local CLI sessions record one: gateway/cron/remote backends (non-"local" ``TERMINAL_ENV``) have no
    stable host cwd for the agent's tools.
    """
    if source not in CLI_FAMILY_SOURCES or (os.environ.get("TERMINAL_ENV") or "local").strip().lower() not in ("", "local"):
        return None
    try:
        return os.getcwd()
    except OSError:  # cwd was unlinked out from under us
        return None


def _gateway_origin_json(agent: "AIAgent") -> Optional[str]:
    """Gateway routing ``origin_json`` for a session row; None when the agent carries no gateway identity.


## 코드: hermes_constants.py (앞 60줄)
"""Shared constants for Hermes Agent.

Import-safe, stdlib-only — importable from anywhere without circular-import risk.
"""

import contextlib
import contextvars
import errno
import os
import re
import shutil
import stat
import sys
from collections.abc import Callable, Mapping, MutableMapping
from pathlib import Path
from typing import Any

_profile_fallback_warned: bool = False

# TUI busy-indicator styles (CLI /statusbar indicator, TUI gateway config, /help registry).
# Keep in sync with INDICATOR_STYLES / DEFAULT_INDICATOR_STYLE in ui-tui/src/app/interfaces.ts.
INDICATOR_STYLES: tuple[str, ...] = ("ascii", "emoji", "kaomoji", "unicode")
DEFAULT_INDICATOR_STYLE: str = "kaomoji"

# Browser-hosted attachments are staged on the Hermes host and then read back
# as a base64 data URL for the normal remote attachment RPC. Keep the upload
# and read-back boundaries identical so a successful picker/drop can always be
# attached afterward.
WEBAPP_ATTACHMENT_MAX_BYTES: int = 16 * 1024 * 1024


def set_hermes_home_override(path: str | Path | None):
    """Set a context-local Hermes home override (``None``: the process home); returns a token for
    :func:`reset_hermes_home_override`.

    Deliberately does not mutate ``os.environ`` (shared by every thread in the process). The
    override is one field of the runtime scope state (``hermes_scope``), so with a scope bound a
    call naming another profile moves the whole scope (local) or raises ``ScopeSwitchRefused``
    (hosted); see ``agent.runtime_scope.legacy_switch``. New code binds a scope instead
    (``agent.runtime_scope.bind_profile_scope``).
    """
    from hermes_scope import current_scope, push_state
    path = _expand_hermes_home(str(path)) if path else path
    if current_scope() is not None:
        from agent.runtime_scope import legacy_switch
        switched = legacy_switch(path)
        if switched is not None:
            return switched
    return push_state(home=None if path is None else str(path))


def reset_hermes_home_override(token) -> None:
    """Undo the ``set_hermes_home_override`` that returned *token*."""
    token.reset()


def get_hermes_home_override() -> str | None:
    """Return the active context-local Hermes home override, if any.

    Read through ``sys.modules``, not an import: this module is on the boot path (launchers,

## SKILL.md: optional-skills/autonomous-ai-agents/agent-merge-conflict-arbiter
---
name: agent-merge-conflict-arbiter
description: "Neutral arbiter for merge conflicts between two agents."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Multi-Agent, Git, Merge-Conflict, Kanban, Arbitration]
    related_skills: [hermes-agent]
---

# Agent Merge-Conflict Arbiter

Resolve a git merge conflict between two AGENTS' branches as an impartial third
party. Agents resolving conflicts against a peer's work reliably either
overwrite the peer or abandon their own change — they lack the peer's context
and are biased toward their own side. This skill is the fix: a neutral
reconciler that receives both diffs plus both sides' stated intents and
produces a merged result, like a merge-queue arbiter.

## When to Use

- Two agent branches/worktrees collide during a parallel campaign (kanban
  engineering pipeline, parallel-PR wave, multi-worktree refactor).
- `git merge` or `git rebase` halts on conflicts between two agents' work and
  neither original agent should self-adjudicate.
- Do NOT use for conflicts within a single agent's own work, or for trivial
  lockfile/generated-file conflicts (regenerate those instead).

## Prerequisites

- A repo checkout containing the halted merge, or the two branch names plus
  permission to run the merge yourself.
- Both sides' intent sources: kanban completion summaries (`terminal` running
  `hermes kanban show <task-id>`), PR bodies, or at minimum each branch's
  commit messages.
- The project's build/test command, if one exists.

## How to Run

**Standalone** — a human (or agent) invokes this skill inside the conflicted
repo: load the skill, then follow the Procedure top to bottom.

**Spawned neutral agent** — the preferred shape in multi-agent campaigns:

- `delegate_task`: spawn a subagent whose task message contains the repo path,
  both branch names, and both sides' intent summaries verbatim, plus an
  instruction to follow this skill.
- Kanban-native: create a reconciliation card assigned to a **third profile**
  (not either worker's profile) with BOTH conflicted cards linked as parents —
  `kanban_create(title="reconcile branch-a x branch-b", assignee="reconciler",
  parents=["t_a", "t_b"])`. The parent links carry both sides' completion
  summaries into the reconciler's context automatically; the card body should
  name the repo path and the two branches.

## Quick Reference

| Hunk class | Definition | Resolution |
|---|---|---|
| disjoint-i

## 이슈 (전체 45509개, 열린 bug 라벨 0개, 최근 8개)
- [open] [Bug]: worker.adopt scans the whole session_admissions table inside the writer mutex (no index on ge (댓글 0, 2026-12-16)
- [open] Desktop v1: a new chat started right after switching chats is created on the PREVIOUS gateway/profil (댓글 0, 2026-12-16)
- [open] [Bug]: Gateway fails to discover plugins at startup — _start_impl() not invoked (댓글 0, 2026-12-16)
- [open] [Feature]: Desktop: remember the selected Kanban board separately for each chat window (댓글 0, 2026-12-16)
- [open] [Feature]: Desktop: restore Kanban’s “Open in split → Right” from the classic sidebar in the redesig (댓글 0, 2026-12-16)
- [open] [Feature]: Please do not get rid of classic interface (댓글 0, 2026-12-16)
- [open] [Feature][Mobile iOS beta] Markdown file preview: tapping a .md file opens the source viewer (댓글 1, 2026-12-16)
- [open] feat(plugins): add allow_fallback, fallback_chain, reasoning_config, and max_retries options to Plug (댓글 0, 2026-12-16)