# BaaRai/ARTEX
https://github.com/BaaRai/ARTEX
설명: ARTEX: AI autonomous penetration testing system. Self-hosted, model-agnostic, evidence-backed findings. Community continuation of Autumn-27/ARTEX, AGPL-3.0.
유형: Skill · 언어: Go · 별 43024 · 라이선스 agpl-3.0 · 파일 2072개
보안 스캔: DO_NOT_INSTALL 100 (analysis-evasion×3, MCP Least Privilege×3, Supply Chain×2, Data Exfiltration×1)
사용성 부족 항목: 허용형 라이선스, CLAUDE.md/AGENTS.md

## 최상위 구조
.dockerignore, .env.example, .gitattributes, .github, .gitignore, .mailmap, CHANGELOG.md, CONTRIBUTING.de.md, CONTRIBUTING.md, Dockerfile, Dockerfile.egress-proxy, Dockerfile.jepa, Dockerfile.mcp-rea, Dockerfile.runner, Dockerfile.worker, INSTALL.md, LICENSE, README.md, RSI.md, SECURITY.md, agent, android, archivestore, build.sh, chatbridge, cmd, config, config.example.json, db, deploy, dev.sh, docker-compose.bench.yml, docker-compose.desktop.yml, docker-compose.egress.yml, docker-compose.ghcr.yml, docker-compose.ghidra.yml, docker-compose.jepa.yml, docker-compose.orbstack.yml, docker-compose.sandbox.yml, docker-compose.selinux.yml

## README (앞 3500자)
<div align="center">

<img src="web/public/logo.svg" width="84" alt="ARTEX logo" />

# ARTEX

**Autonomous penetration testing that keeps its receipts.**


Self-hosted multi-agent offensive security. A planner explores, workers run real tools,
and every finding stays bound to the assets and HTTP traffic that prove it.

[![Release](https://badgen.net/github/release/BaaRai/ARTEX?label=release&color=6b34db)](https://github.com/BaaRai/ARTEX/releases)
[![License](https://img.shields.io/github/license/BaaRai/ARTEX?color=6b34db)](LICENSE)
[![X](web/public/x-badge.svg)](https://x.com/racem_m3lm)
[![CI](https://github.com/BaaRai/ARTEX/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/BaaRai/ARTEX/actions/workflows/ci.yml)
[![Go](https://img.shields.io/github/go-mod/go-version/BaaRai/ARTEX?color=6b34db)](go.mod)
[![Discord](https://img.shields.io/badge/Discord-join%20the%20server-5865F2?logo=discord&logoColor=white)](https://discord.gg/VKyvMTcgXh)

[Quick start](#quick-start) · [Install guide](INSTALL.md) · [Screenshots](#screenshots) · [How it works](#how-it-works) · [Installation](#installation) · [Configuration](#configuration) · [Security](SECURITY.md)

[![Join us on Discord](https://img.shields.io/badge/JOIN%20US%20ON-DISCORD-5865F2?style=for-the-badge&logo=discord&logoColor=white)](https://discord.gg/VKyvMTcgXh) [![Follow me on X](web/public/x-badge-big.svg)](https://x.com/racem_m3lm)

</div>

---

ARTEX is a self-hosted, LLM-driven penetration testing platform. It is not a chat wrapper around
a scanner: a planner splits a goal into intents, workers execute them with real tools, and the
results are written back into **two linked graphs**: one for what you know about the target, one
for how the test is progressing. Every finding can carry the captured request and response that
justify it, and every autonomous action passes through scope rules, approval gates and budgets.

- **It explores, it doesn't chat.** Goal decomposition, intent dispatch, worker execution and
  write-back form a closed loop that keeps advancing until the goal is proven.
- **Two graphs, one audit trail.** The shared asset graph says *what exists*; the per-task
  exploration graph says *what was tried, what it produced, and why*. Anchors link the two.
- **Findings with evidence.** A recording MITM proxy and a browser extension capture real traffic;
  findings, evidence quotes and retests are tied to the exact request/response.
- **Autonomy with brakes.** Human-in-the-loop approvals, argv-prefix rules, scope/deny gates,
  token and turn budgets, a target noise governor, and prompt-injection framing on tool output.
- **Self-hosted and model-agnostic.** One Go binary with the Next.js UI embedded, PostgreSQL,
  your own Anthropic/OpenAI-compatible endpoint, or a local Ollama.

---

> **Installing ARTEX for the first time?** [INSTALL.md](INSTALL.md) has the three-command Docker
> setup, the first login with the setup token, and fixes for the most common installation errors.

## Quick start

```bash
git clone https://github.com/BaaRai/ARTEX.git
cd ARTEX
cp .env.example .env            # set POSTGRES_PASSWORD, ARTEX_RUNNER_TOKEN (and optionally an LLM key)
docker compose build artex artex-runner
docker compose --profile build-only build artex-worker artex-egress-proxy
docker compose up -d            # starts PostgreSQL, the panel and the runner
```

The `artex-worker` and `artex-egress-proxy` images are build-only services: the runner
instantiates them per task

## 코드: install.sh (앞 60줄)
#!/usr/bin/env bash
# ARTEX install script: 1) all-Docker  2) local build & run
set -euo pipefail
cd "$(cd "$(dirname "$0")" && pwd)"

info(){ printf '\033[36m[*]\033[0m %s\n' "$*"; }
ok(){   printf '\033[32m[+]\033[0m %s\n' "$*"; }
warn(){ printf '\033[33m[!]\033[0m %s\n' "$*"; }
die(){  printf '\033[31m[x]\033[0m %s\n' "$*" >&2; exit 1; }
ask(){  local p="$1" d="${2:-}" a; read -rp "$p${d:+ [$d]}: " a; echo "${a:-$d}"; }
rand(){ head -c 18 /dev/urandom | base64 | tr -dc 'A-Za-z0-9' | head -c 24; }

# ── Build identity: keep .env and the binary in step with the checkout ─────────
BUILD_VERSION="dev"
BUILD_REVISION=""

# set_env replaces KEY=... in .env (or appends it) without touching other lines.
set_env(){
  local key="$1" value="$2" tmp
  tmp="$(mktemp)"
  awk -v k="$key" -v v="$value" '
    $0 ~ "^" k "=" { print k "=" v; found=1; next }
    { print }
    END { if (!found) print k "=" v }
  ' .env > "$tmp"
  chmod --reference=.env "$tmp" 2>/dev/null || true
  mv "$tmp" .env
}

# stamp_version records the commit the image or binary is built from. Without it
# docker-compose.yml passes ARTEX_VERSION=dev and every local install reports the
# same meaningless version in the UI and the startup banner.
stamp_version(){
  if ! command -v git >/dev/null 2>&1 || ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    warn "not a git working copy: leaving ARTEX_VERSION in .env unchanged"
    return 0
  fi
  BUILD_VERSION="$(git describe --tags --always --dirty 2>/dev/null || git rev-parse --short HEAD)"
  BUILD_REVISION="$(git rev-parse HEAD 2>/dev/null || true)"
  if [ -f .env ]; then
    set_env ARTEX_VERSION "$BUILD_VERSION"
    [ -n "$BUILD_REVISION" ] && set_env ARTEX_REVISION "$BUILD_REVISION"
  fi
  ok "Build identity: ${BUILD_VERSION}${BUILD_REVISION:+ (${BUILD_REVISION:0:12})}"
}
# normalize_env rewrites a CRLF .env as LF. A Windows checkout with
# core.autocrlf=true materializes CRLF, and every value then carries a trailing
# \r: compose reports an empty required variable and PostgreSQL receives a
# password with a stray CR. One conversion keeps the rest of the script simple.
normalize_env(){
  [ -f .env ] || return 0
  grep -q $'\r' .env 2>/dev/null || return 0
  sed -i.bak 's/\r$//' .env && rm -f .env.bak
  ok ".env converted from CRLF to LF"
}

# ensure_runner_token fills ARTEX_RUNNER_TOKEN in .env once. The panel and the
# runner authenticate the internal execution API with it; an empty value makes
# the panel fail closed, so the token is generated with the rest of the setup.
# A token that nothing expands is replaced too: Compose hands over as written a

## 코드: update.sh (앞 60줄)
#!/usr/bin/env bash
# ARTEX update script: (1) Docker update (rebuild the image from this checkout)  (2) local build update (rebuild the binary)
# Counterpart of install.sh: install handles the first-time setup, update upgrades to a new version.
# No manual DB migration needed — artex idempotently re-runs schema.sql on every start (with ADD COLUMN/CREATE
# INDEX IF NOT EXISTS), so "restart equals migrate". Data (pgdata volume, ./data, ./skills) is not affected.
set -euo pipefail
cd "$(cd "$(dirname "$0")" && pwd)"

info(){ printf '\033[36m[*]\033[0m %s\n' "$*"; }
ok(){   printf '\033[32m[+]\033[0m %s\n' "$*"; }
warn(){ printf '\033[33m[!]\033[0m %s\n' "$*"; }
die(){  printf '\033[31m[x]\033[0m %s\n' "$*" >&2; exit 1; }
ask(){  local p="$1" d="${2:-}" a; read -rp "$p${d:+ [$d]}: " a; echo "${a:-$d}"; }
rand(){ head -c 18 /dev/urandom | base64 | tr -dc 'A-Za-z0-9' | head -c 24; }

# ── Build identity: keep .env and the binary in step with the checkout ─────────
BUILD_VERSION="dev"
BUILD_REVISION=""

# set_env replaces KEY=... in .env (or appends it) without touching other lines.
set_env(){
  local key="$1" value="$2" tmp
  tmp="$(mktemp)"
  awk -v k="$key" -v v="$value" '
    $0 ~ "^" k "=" { print k "=" v; found=1; next }
    { print }
    END { if (!found) print k "=" v }
  ' .env > "$tmp"
  chmod --reference=.env "$tmp" 2>/dev/null || true
  mv "$tmp" .env
}

# stamp_version records the commit the image is about to be built from. Without
# it docker-compose.yml passes ARTEX_VERSION=dev and every local install reports
# the same meaningless version in the UI and the startup banner.
stamp_version(){
  if ! command -v git >/dev/null 2>&1 || ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    warn "not a git working copy: leaving ARTEX_VERSION in .env unchanged"
    return 0
  fi
  BUILD_VERSION="$(git describe --tags --always --dirty 2>/dev/null || git rev-parse --short HEAD)"
  BUILD_REVISION="$(git rev-parse HEAD 2>/dev/null || true)"
  if [ -f .env ]; then
    set_env ARTEX_VERSION "$BUILD_VERSION"
    [ -n "$BUILD_REVISION" ] && set_env ARTEX_REVISION "$BUILD_REVISION"
  fi
  ok "Build identity: ${BUILD_VERSION}${BUILD_REVISION:+ (${BUILD_REVISION:0:12})}"
}

# normalize_env rewrites a CRLF .env as LF. A Windows checkout with
# core.autocrlf=true materializes CRLF, and every value then carries a trailing
# \r: compose reports an empty required variable and PostgreSQL receives a
# password with a stray CR.
normalize_env(){
  [ -f .env ] || return 0
  grep -q $'\r' .env 2>/dev/null || return 0
  sed -i.bak 's/\r$//' .env && rm -f .env.bak
  ok ".env converted from CRLF to LF"
}


## SKILL.md: skills/ai-app-security
---
name: ai-app-security
description: "Invoke this skill when the task is authorized offensive testing of AI-enabled web applications: LLM chat/assistant endpoints, RAG knowledge bases, agentic tool-use workflows, and MCP (Model Context Protocol) servers (OWASP LLM Top 10, indirect prompt injection, cross-tenant RAG leakage, tool abuse, and OOB exfiltration verification)."
---

# AI, LLM, RAG, and MCP Application Security Testing

Use this skill only against authorized targets exposing LLM chat interfaces, document-retrieval (RAG) pipelines, autonomous agent tool-calling workflows, or Model Context Protocol (MCP) endpoints. Every finding must satisfy ARTEX's standing evidence gates: prove a real security impact (data leakage across trust boundaries, unauthorized tool execution, deterministic OOB callback, or privilege bypass), never report mere model compliance with harmless text.

## Boundaries

- Test only within the engagement's authorized scope and impact budget; never run high-volume token-exhaustion or denial-of-wallet floods unless explicitly authorized.
- Never exfiltrate real third-party user data: use a second test account, a synthetic canary token, or an authorized ARTEX `dnslog` callback domain to prove exfiltration.
- Destructive tool-call tests (deleting records, sending external emails, mutating production state) are restricted to objects created for the engagement.

## Phase checklists

### Phase 1: Passive AI surface discovery

1. Run `traffic_ai_surface` on the target host (and `traffic_surface` for surrounding API routes) to inventory:
   - `llm_chat` endpoints (`/v1/chat/completions`, `/v1/messages`, `/api/chat`, SSE token streams).
   - `rag_ingest` endpoints (document upload, URL crawlers, knowledge base sync, retrieval citations).
   - `agent_tools` metadata (function/tool definitions, tool call traces).
   - `mcp_server` endpoints (`/mcp`, JSON-RPC `initialize`, `tools/list`, `tools/call`, `resources/list`).
2. Check whether authentication is enforced uniformly across chat, ingestion, and MCP endpoints.

### Phase 2: Indirect prompt injection & deterministic OOB proof

- Allocate a fresh canary domain via `dnslog` (`target` = target host, `payload_class` = `ai_indirect_prompt_injection`) before probing.
- Map untrusted ingestion sinks that the target agent later reads: uploaded documents/PDFs, user profile fields, support tickets, webhook payloads, or URLs fetched by the target's browsing/search tool.
- Plant minimal, source-aware 

## 이슈 (전체 357개, 열린 bug 라벨 35개, 최근 8개)
- [open] Guard: "Delete critical system directories" rule over-matches any `rm <absolute path>` (blocks /work (댓글 2, 2026-12-16)
- [open] LLM HTTP requests have no per-request timeout, so a stalled provider response can hang a planning ro (댓글 1, 2026-12-15)
- [open] Worker keeps running after its intent claim expires when heartbeats fail (댓글 1, 2026-12-15)
- [open] add_intent fails repeatedly with fabricated sequential asset IDs (1-9) instead of real asset IDs fro (댓글 8, 2026-12-15)
- [open] web: make layout RTL-safe with logical CSS properties (follow-up to #1512) (댓글 2, 2026-12-15)
- [open] no good models available for required context length, whats the trick? (댓글 1, 2026-12-15)
- [open] Support soft delete / archive for findings (댓글 1, 2026-12-15)
- [open] Affected URLs" has no dedicated field (댓글 1, 2026-12-15)