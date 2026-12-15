# hejingzhouai/geminidock
https://github.com/hejingzhouai/geminidock
설명: GeminiDock：把 macOS 本机 Gemini.app（任务模式）变成纯后台、零弹窗的 CLI 与 MCP 子代理，供 Antigravity / Codex / Claude Code / Cursor 直接调用 | Turn macOS Gemini.app into a zero-popup background subagent via MCP & CLI
유형: Skill · 언어: Python · 별 777 · 라이선스 mit · 파일 35개
보안 스캔: SAFE 0 ()
사용성 부족 항목: 

## 최상위 구조
.github, .gitignore, AGENTS-snippet.md, CHANGELOG.md, LICENSE, MAIN-USE.md, README.en.md, README.md, README.txt, ax_helper.swift, colab_mcp_bridge.py, docs, examples, gemini-app-run, install.sh, mcp_server.py, run_status.py, scripts, setup-colab.sh, setup-mcp.sh, skills, test_colab_mcp_bridge.py, test_gemini_app_run.py, test_mcp_server.py, uninstall.sh

## README (앞 3500자)
[简体中文](README.md) | **English**

# GeminiDock

[![macOS CI](https://github.com/hejingzhouai/geminidock/actions/workflows/ci.yml/badge.svg)](https://github.com/hejingzhouai/geminidock/actions/workflows/ci.yml)
[![Platform: macOS 15+ Apple Silicon](https://img.shields.io/badge/macOS-15%2B%20(Apple%20Silicon)-000000?logo=apple&logoColor=white)](docs/setup.md)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B%20(Zero%20Deps)-3776AB?logo=python&logoColor=white)](docs/setup.md)
[![Swift AX Helper](https://img.shields.io/badge/Swift-Native%20AX%20API-F05138?logo=swift&logoColor=white)](docs/reference.md)
[![MCP Ready](https://img.shields.io/badge/MCP-Stdio%20Server-10B981)](docs/agents.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

Turn the native macOS **`/Applications/Gemini.app` (Task Mode)** into a zero-popup background CLI and MCP subagent — so **Antigravity**, **Codex (CLI & ChatGPT Desktop)**, **Claude Code**, **Cursor**, or **OpenClaw** can delegate coding, testing, docs, and repo research to Gemini App in the background, collect `result.md`, and follow up inside the same conversation without stealing focus or interrupting your desktop.

> [!IMPORTANT]
> **Platform Requirements**: Because Google's official `/Applications/Gemini.app` is an `arm64`-only macOS 15+ app, GeminiDock **only supports Apple Silicon Macs (M1–M4+) running macOS 15 (Sequoia)+**. Intel Macs and Windows are not supported (Windows users can look at Gemini Web-based workflows such as [GemLatch](https://github.com/DicSeek/gemlatch)).

---

## How It Works & Risk Notes

- **Not a reverse proxy / no traffic interception**: GeminiDock never intercepts traffic, extracts cookies/tokens, forwards API calls, or bypasses rate limits. It strictly uses macOS Accessibility APIs (`AXUIElement`) to submit prompts into pre-warmed background conversations in your locally signed-in `/Applications/Gemini.app` and polls `<project>/.gemini-task/<id>/result.md`.
- **Responsible usage**: Treat your subscription quota as a normal ceiling — do not rotate multiple accounts to evade limits or run abusive burst scripts. No automation tool can guarantee future vendor policy changes; use at your own discretion.
- **Model capability & recommended split**: Gemini.app Task Mode currently does **not** allow adjusting thinking effort. It works best for focused single-file or localized edits, unit tests, documentation, codebase exploration, and web lookup (`google:search` / `google:browse`). Keep large cross-file refactors, architecture design, high-effort debugging, and host network commands (`git push`, `npm install`) in your primary agent.
- **Multi-account safe**: Automatically reads `active_user_alias` from `~/Library/Application Support/com.google.GeminiMacOS/account_config` (or `GEMINI_APP_RUN_USER_ALIAS`) and strictly isolates connected folders per account.

---

## Quick Start (4 Steps)

```bash
# 1. Clone and install (Apple Silicon + macOS 15+, compiles native Swift AX helper locally)
git clone https://github.com/hejingzhouai/geminidock.git
cd geminidock
bash install.sh --add-path

# 2. Wire up Antigravity / Codex / Claude Code / Cursor automatically
bash scripts/setup-agent.sh --agent all

# 3. Grant Accessibility permission in System Settings -> Privacy & Security -> Accessibility
#    Add ~/.local/share/geminidock/gemini-ax-helper AND your host app(s):
#    Antigravity.app / ChatGPT.app (Codex) / Warp.app / Terminal.app / Cursor.app
#    (If a h

## 코드: colab_mcp_bridge.py (앞 60줄)
#!/usr/bin/env python3
"""Universal stdio MCP bridge for official googlecolab/colab-mcp (zero third-party deps, Python 3.9+).

Why this bridge exists:
1. Official googlecolab/colab-mcp only registers `open_colab_browser_connection` at startup and
   dynamically reveals notebook/GPU tools via `notifications/tools/list_changed` after the browser
   connects. Hosts that cache `tools/list` at startup (such as Antigravity, Codex, or Cursor) would
   otherwise never see the unlocked notebook tools.
2. This bridge launches the official locally installed `colab-mcp` binary as a child process,
   forwards native tools and `notifications/tools/list_changed` transparently for dynamic clients
   (Claude Code / Gemini CLI / Windsurf), AND exposes 4 static meta-tools (`colab_connect`,
   `colab_status`, `colab_list_tools`, `colab_call_tool`) so every MCP host works out of the box.
"""

from __future__ import annotations

import collections
import json
import os
import shutil
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
SERVER_INFO = {"name": "geminidock-colab-mcp", "version": "1.0.0"}
PROTOCOL_VERSION = "2024-11-05"

_STANDARD_PATHS = [
    "/opt/homebrew/bin",
    "/opt/homebrew/sbin",
    "/usr/local/bin",
    str(Path.home() / ".local" / "bin"),
    "/usr/bin",
    "/bin",
    "/usr/sbin",
    "/sbin",
]

BRIDGE_TOOL_NAMES = frozenset({
    "colab_connect",
    "colab_status",
    "colab_list_tools",
    "colab_call_tool",
})

BRIDGE_TOOLS: list[dict[str, Any]] = [
    {
        "name": "colab_connect",
        "description": (
            "打开并连接浏览器中的 Google Colab 会话（底层调用官方 colab-mcp 的 "
            "open_colab_browser_connection），等待用户在浏览器中确认授权后，自动拉取并返回所有已解锁的 "
            "Colab Notebook/GPU 工具及其参数 Schema。适合把 Python/GPU/TPU 算力计算任务卸载到 Colab 执行。"
        ),
        "inputSchema": {
            "type": "object",

## 코드: mcp_server.py (앞 60줄)
#!/usr/bin/env python3
"""Stdio MCP server for gemini-app-run with concurrent non-blocking dispatch, model selection, and timeout safety."""

from __future__ import annotations

import concurrent.futures
import json
import os
import shutil
import subprocess
import sys
import threading
import time
import uuid
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
_DEFAULT_BIN = SCRIPT_DIR / "gemini-app-run"
CLI_BIN = Path(
    os.environ.get("GEMINI_APP_RUN_BIN")
    or (str(_DEFAULT_BIN) if _DEFAULT_BIN.exists() else (shutil.which("gemini-app-run") or str(_DEFAULT_BIN)))
)
STATE_DIR = Path(os.environ.get("GEMINI_APP_RUN_STATE_DIR", "/tmp/gemini-app-run-state"))

_STANDARD_PATHS = [
    "/opt/homebrew/bin",
    "/opt/homebrew/sbin",
    "/usr/local/bin",
    str(Path.home() / ".local" / "bin"),
    "/usr/bin",
    "/bin",
    "/usr/sbin",
    "/sbin",
]

DEFAULT_WAIT_SECONDS = 145.0
BACKGROUND_PROBE_SECONDS = 2.5
MAX_SYNC_WAIT_SECONDS = 165.0
BRIEF_TTL_SECONDS = 86400.0

_SEQ_LOCK = threading.Lock()
_SEQ_COUNTER = 0
_STDOUT_LOCK = threading.Lock()


def _next_stamp() -> str:
    global _SEQ_COUNTER
    with _SEQ_LOCK:
        _SEQ_COUNTER += 1
        seq = _SEQ_COUNTER
    return f"{int(time.time())}-{os.getpid()}-{seq}-{uuid.uuid4().hex[:8]}"


def _reap_detached_proc(proc: subprocess.Popen, out_path: Path | None = None) -> None:
    """Wait on detached background child in a daemon thread so no zombie (<defunct>) accumulates."""
    try:
        proc.wait()
    except Exception:
        pass
    finally:

## SKILL.md: skills/colab-gpu
---
name: colab-gpu
description: 通过官方 googlecolab/colab-mcp 与 GeminiDock 桥接层，将 Python 数据分析、GPU/TPU 模型训练、微调、评测、批量 ASR/OCR 或音视频处理任务卸载到 Google Colab Notebook 中执行。
---

# 用 Google Colab 当 GPU 算力工作节点（`colab-mcp`）

当用户需要把重算力 Python 脚本、PyTorch/JAX 实验、数据分析、批量媒体处理或需要 NVIDIA GPU / TPU 的任务卸载到 Google Colab 运行时，使用已配置的 `colab-mcp` 工具。

## 适用范围与合规红线

- **适用**：
  - 需要云端 GPU/TPU 的 Python 脚本执行、训练、微调、推理评测与 Benchmark；
  - 大体量数据处理、批量 OCR / 语音转写 / 音视频转码；
  - 交互式 Notebook 编写、逐 Cell 调试与图表产出。
- **禁止（违反 Google Colab 服务条款，会导致封号）**：
  - 不要在 Colab 上搭建常驻对外暴露的 LLM API 反代（如用 ngrok / cloudflared 把 Ollama / vLLM 暴露给外部调用）；
  - 不要编写绕过空闲断开的保活脚本（keep-alive / 模拟点击）。

## 标准操作流程（兼容所有 MCP 宿主）

`colab-mcp` 通过 GeminiDock 桥接层同时暴露 4 个静态工具和原生动态工具。即使当前宿主客户端不支持 `notifications/tools/list_changed` 自动刷新工具列表，也始终可以通过静态工具稳定完成全流程：

1. **检查或建立 Colab 连接**：
   - 先调用 `colab_status` 看是否已连上浏览器中的 Colab 会话；
   - 若 `connected` 为 `false`，调用 `colab_connect`（会打开系统默认浏览器访问 Colab 授权页并等待最多 60 秒）。
   - 如果超时未连接，提示用户在刚打开的浏览器标签页登录 Google 账号并点击「允许连接」，确认后再重新调用 `colab_connect`。

2. **确认运行时与工具参数**：
   - `colab_connect` 成功后会直接返回已解锁的全部 Colab 工具及其 `inputSchema`（随时也可调用 `colab_list_tools` 重新获取）。
   - 如任务需要 GPU/TPU，提醒用户在 Colab 网页右上角「代码执行程序 → 更改运行时类型」切换到目标 GPU/TPU，或先跑一个检测 cell（`!nvidia-smi`）确认显卡就绪。

3. **写入并运行 Cell**：
   - 通过 `colab_call_tool(name=..., arguments=...)` 调用已解锁的 Notebook 工具（常见如 `add_code_cell`、`run_code_cell`、`get_cells`、`update_cell`、`delete_cell`、`add_text_cell`，具体以 `colab_list_tools` 返回为准）。
   - 耗时较长的训练或批处理 cell，调大 `colab_call_tool` 的 `timeout_sec`（默认 `300` 秒，最高 `1800` 秒）。
   - 执行完毕后读取输出并整理关键指标、报错堆栈或产物路径返回给用户。

## 常见排查

- **`colab_status` 报未找到 `colab-mcp`**：提示用户运行 `bash setup-colab.sh`。
- **浏览器关闭或切走后报错断开**：重新调用 `colab_connect` 重新建立本地 WebSocket 握手。
- **GPU 不可用**：检查 Colab 页面当前运行时类型是否为 GPU（默认新建空白笔记本常为 CPU）。


## 이슈 (전체 3개, 열린 bug 라벨 0개, 최근 8개)
- [closed] MCP：长时间 dispatch / followup 阻塞同一连接的 status，建议支持异步受理与按 ID 回收 (댓글 1, 2026-12-14)
- [closed] 关联反重力报CPU错误，但我是M1 (댓글 2, 2026-12-13)
- [closed] Bug/体验改进：主动重启保护输入框草稿、prepare-pool 槽位误判 busy 及首次建槽体验 (댓글 1, 2026-12-13)