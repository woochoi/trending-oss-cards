# morluto/rea
https://github.com/morluto/rea
설명: Reverse engineer anything, Reimagine everything. RE anything from app behavior down to native binaries.   Discord:                  https://discord.gg/reatools
유형: Skill · 언어: TypeScript · 별 498692 · 라이선스 mit · 파일 10743개
보안 스캔: SAFE 0 ()
사용성 부족 항목: 

## 최상위 구조
"tests, .agents, .claude-plugin, .codex-plugin, .cursor-plugin, .git-blame-ignore-revs, .gitattributes, .github, .gitignore, .gitmodules, .husky, .jscpd.json, .npmrc, .nvmrc, .oxfmtrc.json, .oxlintrc.json, .release-please-manifest.json, AGENTS.md, CHANGELOG.md, CONTRIBUTING.md, DISCLAIMER.md, LICENSE, README.md, SECURITY.md, THIRD_PARTY_NOTICES.md, assets, bridge, docs, examples, install.sh, knip.json, knip.production.json, licenses, mcp.json, native, package-lock.json, package.json, patches, release-please-config.json, scripts

## README (앞 3500자)
<div align="center">

<img src="docs/assets/rea-logo.png" alt="REA: Reverse Engineer Anything logo" width="200">

# REA: Reverse Engineer Anything

**See a feature you like. Understand how it works, down to the binary level.**

Ask your coding agent about an app, a game or a website. REA lets it look inside,<br />
explain how a feature works, show the evidence, and build a version for your project.

[![GitHub stars](https://img.shields.io/github/stars/morluto/rea?style=flat-square&logo=github)](https://github.com/morluto/rea/stargazers)
[![Monthly npm downloads](https://img.shields.io/npm/dm/rea-agents?style=flat-square&label=npm%20downloads)](https://www.npmjs.com/package/rea-agents)
[![MIT license](https://img.shields.io/badge/license-MIT-f4c430?style=flat-square)](LICENSE)
[![skills.sh](https://skills.sh/b/morluto/rea?style=flat-square)](https://skills.sh/morluto/rea/reverse-engineer-anything)

<sub>**English** · [简体中文](docs/readme/README_zh.md) · [繁體中文](docs/readme/README_zh-TW.md) · [日本語](docs/readme/README_ja.md) · [한국어](docs/readme/README_ko.md) · [Türkçe](docs/readme/README_tr.md) · [Русский](docs/readme/README_ru.md) · [Tiếng Việt](docs/readme/README_vi.md) · [ไทย](docs/readme/README_th.md) · [Deutsch](docs/readme/README_de.md) · [Español](docs/readme/README_es.md) · [Français](docs/readme/README_fr.md) · [Українська](docs/readme/README_uk.md) · [Polski](docs/readme/README_pl.md) · [Português (Brasil)](docs/readme/README_pt-BR.md) · [العربية](docs/readme/README_ar.md) · [فارسی](docs/readme/README_fa.md) · [Bahasa Indonesia](docs/readme/README_id.md) · [Italiano](docs/readme/README_it.md) · [Ελληνικά](docs/readme/README_el.md) · [മലയാളം](docs/readme/README_ml.md) · [Roman Urdu](docs/readme/README_ur-Latn.md) · [Română](docs/readme/README_ro.md) · [Български](docs/readme/README_bg.md) · [हिन्दी](docs/readme/README_hi.md) · [Nederlands](docs/readme/README_nl.md) · [বাংলা](docs/readme/README_bn.md)</sub>

<a href="https://rea.tools/get-started/"><img alt="Get started" src="https://img.shields.io/badge/Get%20started-4493F8?style=for-the-badge" height="40"></a> <a href="https://discord.gg/GkcryMnJDM"><img alt="Join us on Discord" src="https://img.shields.io/badge/Join%20us%20on%20Discord-5865F2?style=for-the-badge&logo=discord&logoColor=white" height="40"></a> <a href="https://x.com/intent/follow?screen_name=reatools"><img alt="Follow REA on X" src="https://img.shields.io/badge/Follow%20us%20on%20X-000000?style=for-the-badge&logo=x&logoColor=white" height="40"></a>

<br />

<img src="docs/assets/readme/hero.jpg" alt="Your coding agent asks REA what /usr/bin/true does. REA opens it in Hopper, finds the entry point at 0x100000368, and shows the two instructions: mov w0, #0x0 and ret. The program reports success and exits." width="1000" />

<sub>REA opening a real program in Hopper for an agent. The answer comes with the instructions behind it.</sub>

</div>

## What REA does

See a feature in an app that you want in your own product? Ask your agent to
investigate it with REA. It can inspect the app without its source code,
explain how the feature works, show the evidence, and build a version for your
project.

REA connects your agent to tools for inspecting native binaries, JavaScript and
Electron apps, .NET assemblies, and websites. You can also use the same tools
from your terminal. Analysis runs on your computer, and results include the
evidence and limitations behind each conclusion.

## Get started

**[Follow the setup guide at re

## 코드: install.sh (앞 60줄)
#!/bin/bash
{
# Truncation guard: this brace group opens on line 2 and closes on the last
# line, so bash must read the entire file before it runs any command. On the
# `curl ... | bash` path, a download cut off anywhere before the final `}` is
# an unterminated compound command, which bash reports as a syntax error at
# EOF without running anything. Without the guard, a cut right after `set`
# would run the bare builtin and print every shell variable, and a cut right
# after `main` would run the installer without the caller's flags.
set -euo pipefail

PACKAGE="rea-agents"
REPOSITORY="morluto/rea"
numeric_identifier='(0|[1-9][0-9]*)'
prerelease_identifier="(${numeric_identifier}|[0-9A-Za-z-]*[A-Za-z-][0-9A-Za-z-]*)"
build_identifier='[0-9A-Za-z-]+'
version_pattern="${numeric_identifier}\\.${numeric_identifier}\\.${numeric_identifier}(-${prerelease_identifier}(\\.${prerelease_identifier})*)?(\\+${build_identifier}(\\.${build_identifier})*)?"
version="${REA_VERSION:-}"
version_requested=false
dry_run=false
start_setup=true
verbose=false

fail() {
  printf 'REA installation failed: %s\n' "$1" >&2
  exit 1
}

# Bash can return status 0 while parsing an incomplete [[ condition. Keep that
# grammar in a constant quoted expression so truncated downloads fail while
# parsing the outer brace group. eval parses only this literal; the arguments
# are expanded as data by the conditional, not interpolated into shell code.
matches() {
  eval '[[ "$1" =~ $2 ]]'
}

# Resolve the current host's Node.js tarball label pair; a label we cannot map
# is kept verbatim so the operator can still read it. Falls back on the raw
# `uname` outputs rather than inventing a label the Node.js release index does
# not publish, so a mismatch is obvious instead of silently wrong.
node_host_labels() {
  case "$(uname -m)" in
    arm64|aarch64) node_arch_label="arm64" ;;
    x86_64|amd64) node_arch_label="x64" ;;
    *) node_arch_label="$(uname -m)" ;;
  esac
  case "$(uname -s)" in
    Darwin) node_os_label="darwin" ;;
    Linux) node_os_label="linux" ;;
    *) node_os_label="$(uname -s | tr '[:upper:]' '[:lower:]')" ;;
  esac
}

# Exit with actionable remediation when the active Node.js is unsupported.
# The engine floor stays in sync with package.json#engines.node — change both.
fail_node_version() {
  local observed="$1"
  node_host_labels
  printf 'REA installation failed: Node.js %s is unsupported.\n\n' "$observed" >&2
  printf 'REA requires Node.js 22.x (>=22.23.4), 24.x (>=24.22.1), or 26.12.1+. Install one via:\n' >&2

## 코드: bridge/hopper_bridge.py (앞 60줄)
"""Authenticated REA adapter executed on Hopper's dedicated Python thread.

The bootstrap injects ``REA_SOCKET`` and a random ``REA_TOKEN`` before executing
this file with Hopper's supported ``--python`` launcher option. Keep all Hopper
API access on this thread: moving dispatch to a worker can deadlock Hopper.
"""

from itertools import islice
import json
import hmac
import os
import re
import socket
from typing import Any, Optional, Protocol, Sequence

BAD_ADDRESSES = (-1, 0xFFFFFFFFFFFFFFFF, None)
# The native label setter truncates NSString names at this UTF-16 extent.
HOPPER_SYMBOL_NAME_UTF16_UNITS = 1024
# Request JSON payload budget in bytes, excluding the trailing LF.
# REA_BRIDGE_MAX_REQUEST_BYTES selects it. Unset stays 16777216.
# 7464 is the authenticated Cutter frame of the largest bounded symbol name.
# Cutter's 64-receipt recovery status is smaller with a null path. A path
# that does not fit is null, not an older descriptor path.
# 536870887 is Node's 536870888-character string ceiling minus the framing LF.
# The ceiling is the encoded payload; JSON expansion is measured before it.
# Encoded JSON allowance, in bytes, shared by one instruction list, one
# native-caller list, and one caller-scan page. This release has no runtime override.
CALLER_SCAN_ALLOWANCE_BYTES = 512 * 1024
_BRIDGE_MAX_REQUEST_BYTES_SETTING = "REA_BRIDGE_MAX_REQUEST_BYTES"
DEFAULT_BRIDGE_MAX_REQUEST_BYTES = 16 * 1024 * 1024
MINIMUM_BRIDGE_MAX_REQUEST_BYTES = 7464
MAXIMUM_BRIDGE_MAX_REQUEST_BYTES = 536870887
# Until a connection proves the token, its frame stays small. The client
# opens every connection with a health request carrying a 64-character hex
# token, so 4 KiB leaves ample room while keeping an unauthenticated peer
# from making the bridge buffer or parse a full-size request. This mirrors
# the Cutter bridge hello ceiling. The request envelope itself is unchanged:
# the token is read from the parsed frame, so field order and spacing stay
# whatever the client sent, and parsing is bounded by this ceiling until
# authentication succeeds.
PREAUTH_FRAME_MAX_BYTES = 4 * 1024


def _bridge_max_request_bytes_constraint():
    return (
        "REA_BRIDGE_MAX_REQUEST_BYTES must be a positive decimal integer "
        "from %d to %d bytes; the default is %d bytes (16 MiB). "
        "A value below %d bytes cannot carry the largest admitted "
        "symbol-name command, and a larger value is refused so the encoded "
        "payload plus its framing LF stays one string under Node's "
        "single-string ceiling."
        % (
            MINIMUM_BRIDGE_MAX_REQUEST_BYTES,
            MAXIMUM_BRIDGE_MAX_REQUEST_BYTES,
            DEFAULT_BRIDGE_MAX_REQUEST_BYTES,
            MINIMUM_BRIDGE_MAX_REQUEST_BYTES,
        )
    )



## SKILL.md: .agents/skills/rea-analysis-optimization
---
name: rea-analysis-optimization
description: Optimize REA providers and shared analysis workflows for agent context, latency, CPU, and memory while preserving correctness and Evidence. Use for analysis bottlenecks and cache or query design; CI/test-suite optimization belongs to rea-ci-tests-audit.
---

# REA analysis optimization

Find a concrete source of unnecessary work, change it at its owner, and verify
equivalent completed investigations. A useful outcome can also be a measured
decision to leave an implementation alone.

Follow the checkout's [performance priorities](../../../AGENTS.md#performance),
[tool design](../../../docs/development/tool-design.md), and
[testing guide](../../../docs/development/testing.md). This skill supplies an optimization
workflow, not additional permission to execute targets, publish, or merge.
Use the current contracts, provider prerequisites, and user authorization.

Reserve performance measurements for changes that target performance or have a
concrete regression concern. Routine cleanup uses correctness checks and does
not require this optimization workflow or synthetic benchmarks merely because
helper calls, imports, or representations change.

Read [the Kuna case study](references/kuna-case-study.md) when selecting a
reuse strategy or interpreting a benchmark. Its pinned observations illustrate
tradeoffs; they are not current-provider guarantees or universal speedups.

## Pin the question and the correctness oracle

Describe the analyst's completed task, including the facts and relationships
needed to answer it, requested detail, source access, and meaningful unknowns.
Choose a representative real artifact and a small or empty case. Record the
baseline revision, target digest, engine identity, options, host, and entrypoint.
Use a separate checkout for changes without disturbing other work.

Establish an oracle independent of the changed implementation: source-built
fixture expectations, independently mapped file bytes, or a native producer
paired with checks of its interpretation. Comparing two wrappers around the
same faulty decoder does not establish correctness. Preserve address widths,
same-address alternatives, unresolved endpoints, coverage, and source linkage.
An empty result proves absence only within the actually examined scope.

## Locate the earliest unnecessary work

Trace one public CLI or MCP task through shared application code to its producer.
Measure relevant phases: admission and identity checks

## 이슈 (전체 5100개, 열린 bug 라벨 31개, 최근 8개)
- [open] [Bug] Windows setup refuses a user-owned symbolic link to client configuration (댓글 0, 2026-12-14)
- [closed] [Bug] Windows: capture decoder heap test aborts when its child environment omits SystemRoot (댓글 0, 2026-12-14)
- [closed] [Bug] macOS pkg inventory reports complete coverage when a directory record carries heap data that i (댓글 1, 2026-12-14)
- [closed] [Bug] Overwrite export silently clobbers a destination created or replaced while the output is being (댓글 0, 2026-12-14)
- [closed] [Bug] Security Issue (댓글 3, 2026-12-13)
- [closed] [Bug] User config edit overwrites rea.json with no preserved original when the backup path is a dire (댓글 3, 2026-12-13)
- [closed] [Bug] inspect_evtx_archive reports complete coverage when a record sits between the last record and  (댓글 2, 2026-12-13)
- [closed] [Feature] Point DOS users to an exporter for overlay programs and disk images (댓글 3, 2026-12-13)