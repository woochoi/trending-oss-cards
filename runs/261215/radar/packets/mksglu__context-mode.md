# mksglu/context-mode
https://github.com/mksglu/context-mode
설명: Free, local plugin that keeps tool output out of your coding agent's context window. Sandbox and SQLite FTS5 search, 99% fewer bytes in context. Works with Claude Code, Codex, Pi, OMP, OpenCode, Gemin
유형: Skill · 언어: JavaScript · 별 40351 · 라이선스 noassertion · 파일 887개
보안 스캔: SAFE 7 (MCP Rug Pull×1)
사용성 부족 항목: 허용형 라이선스, CLAUDE.md/AGENTS.md

## 최상위 구조
.agents, .claude, .claude-plugin, .codex-plugin, .gitattributes, .github, .gitignore, CONTRIBUTING.md, LICENSE, README.md, bench, build, docs, e2e, gemini-extension.json, hooks, package.json, plugins, qwen-extension.json, scripts, skills, src, stats.json, tests, tsconfig.json

## README (앞 3500자)
# Context Mode

**A free, local plugin for 11 coding agents. It keeps tool output out of your agent's context window and keeps all usage data on your machine. The plugin is free forever.**

[![npm downloads](https://img.shields.io/npm/dt/context-mode?label=npm%20downloads)](https://www.npmjs.com/package/context-mode) [![GitHub stars](https://img.shields.io/github/stars/mksglu/context-mode?style=flat&color=yellow)](https://github.com/mksglu/context-mode) [![Discord](https://img.shields.io/discord/1478479412700909750?label=Discord&logo=discord&color=5865f2)](https://discord.gg/DCN9jUgN5v) [![License: ELv2](https://img.shields.io/badge/License-ELv2-blue.svg)](LICENSE)

**39K GitHub stars · 1.1M npm downloads** (read 2026-12-14, [stats.json](stats.json)) · on the Hacker News front page and GitHub Trending: [charts and sources](#adoption-stars-and-npm-downloads)

> The Context Mode plugin is free and local, with its source open on GitHub. **Context Mode Gateway** is a separate hosted service with its own account and subscription. It takes the same idea from tool output to the whole conversation: Gateway Recall keeps long sessions searchable, and Gateway Memory shares what your agents learn across sessions and tools. [See how the Gateway works](https://contextmode.ai/docs/how-saving-works?utm_source=github&utm_medium=readme&utm_content=quote)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/readme/hero-dark.png">
  <img src="docs/assets/readme/hero-light.png" alt="Context Mode plugin: free and local, zero telemetry, the plugin keeps your data on your machine. Bench of 2026-11-01: 99.4% of output bytes saved (median of 36 rows with 10 KB or more of raw output). A full debugging session (row g-session-total): 281,261 B raw to 3,266 B in context, about 70K to 817 tokens (an estimate at 4 B per token). Resume after compaction (row e-long-session): a 442,893 B transcript to a 2,019 B block, about 111K to 505 tokens (an estimate). Runs in 10 coding agents with 9 MCP tools.">
</picture>

**Contents:** [Why](#why) · [Adoption](#adoption-stars-and-npm-downloads) · [Install](#install) · [Try it](#try-it) · [Use cases](#use-cases) · [Benchmarks](#benchmarks) · [How it works](#how-it-works) · [Tools](#tools) · [Security and privacy](#security-and-privacy) · [Context Mode Gateway](#context-mode-gateway) · [License](#license) · [Community](#community)

## Why

A coding agent reads files, runs commands and fetches pages, and every result goes into its context window.
The Context Mode plugin runs that work in a local sandbox, keeps the full output in a SQLite index on your machine, and gives the agent the part it asks for.

- **The plugin is free forever.** Use it at home and at work, free of charge, under a source-available license.
- **Runs on your machine.** The hooks, the sandbox and search run as local processes next to your agent.
- **The plugin keeps your data on your machine.** Every index lives in `~/.context-mode`: one `context.db` per project.
- **Zero telemetry.** The plugin keeps all usage data on your machine. [Security and privacy](#security-and-privacy) lists each network call it makes.
- **Works offline after install.** Sandbox runs, file indexing and search use local SQLite and your own runtimes.
- **Code Mode.** The agent writes a short script instead of reading the data, and only what the script prints reaches the context: see [How it works, step 5](#code-mode).
- **Small replies.** On the 36 bench rows with 1

## 코드: build/manifests.ts (앞 60줄)
// build/manifests.ts — manifest + hook config generation (docs/architecture/modules/13-build-release.md §3; impl/10 §1.5;
// DECISIONS-r9 R1, R4; DEVIATIONS D-M3-arch-4, D-M3-A7-1..5). Build-time only: reads adapters/table.ts rows and
// writes files; never shipped as code. M6 adds the release-only part: `version` from plan.mjs via build.mjs --version
// (D-M6-arch-3, D-M6-B2-1); hashes are build/hash.mjs.
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import path from "node:path";
import { ADAPTERS, hasReplace } from "../src/adapters/table.ts";
import { FAILURE_EVENT as CLAUDE_FAILURE_EVENT } from "../src/adapters/claude-code.ts";
import type { AgentId } from "../src/core/contracts/agents.ts";
import { KIRO_TOOL_MATCHERS, NODE_MIN, RELEASE_SUMS_FILE, SERVER_KEY } from "../src/core/contracts/constants.ts";
import type { AdapterRow } from "../src/core/contracts/types.ts";

// Build-tool literals (same rule as build.mjs DEFAULT_OUT/BUNDLES; DEVIATIONS D-M3-A7-5).
const DEV_VERSION = "0.0.0-dev"; // impl/13 §3.1 step 2: non-release builds
// D-PKG-META-1: the repo package.json is the one source of the shared release fields (description, keywords, license,
// homepage, bugs, repository). The release version comes from build.mjs --version; engines from NODE_MIN.
const DEV_PACKAGE_JSON = fileURLToPath(new URL("../package.json", import.meta.url));
// D-NPM-NAMES-1: scripts/release/npm-names.json names the npm package; the bin stays SERVER_KEY in every config.
const NPM_NAMES_JSON = fileURLToPath(new URL("../scripts/release/npm-names.json", import.meta.url));
export const NPM_MAIN: string = (JSON.parse(readFileSync(NPM_NAMES_JSON, "utf8")) as { main: string }).main;
interface DevMeta { author: string; description: string; keywords: string[]; license: string; homepage: string; bugs: JsonObject; repository: JsonObject }
function devMeta(): DevMeta {
  const pkg = JSON.parse(readFileSync(DEV_PACKAGE_JSON, "utf8")) as Record<string, unknown>;
  for (const key of ["author", "description", "license", "homepage"]) {
    if (typeof pkg[key] !== "string" || pkg[key] === "") throw new Error("package.json: " + key + " must be a non-empty string");
  }
  if (!Array.isArray(pkg.keywords) || pkg.keywords.length === 0) throw new Error("package.json: keywords must be a non-empty array");
  for (const key of ["bugs", "repository"]) {
    if (pkg[key] === null || typeof pkg[key] !== "object" || Array.isArray(pkg[key])) throw new Error("package.json: " + key + " must be an object");
  }
  return pkg as unknown as DevMeta;
}
const NODE_COMMAND = "node";
const SERVER_BUNDLE = "server.mjs";
const HOOK_BUNDLE = "hook.mjs";
const AGENT_FLAG = "--agent";
const MS_PER_SECOND = 1000;
const OWN_TOOL_GLOB = "ctx_.*";
const MCP_ANY_GLOB = "mcp__.*";
const TOOL_EVENTS: readonly string[] = ["PreToolUse", "PostToolUse"]; // canonical events that carry the matcher
const HOOKS_DIR = "hooks";
// D-M3-F-5: Claude Code runs plugin hooks and the plugin MCP server with cwd = the user's project, so a bare
// "hook.mjs"/"server.mjs" is not found (live: MODULE_NOT_FOUND, server "failed"). The host expands this
// variable to the plugin dir in both places (v1 hooks.json and plugin.json used it the same way).
const PLUGIN_ROOT_VAR: Readonly<Partial<Record<AgentId, string>>> = { "claude-code": "${CLAUDE_PLUGIN_ROOT}", qwen: "${CLAUDE_PLUGIN_ROOT}" };
// D-FU-RM-QWEN-1: Qwen expands ${extensionPath} and ${/} in qwen-extension.json (server path), but in hook commands
// it replaces only ${CLAUDE_PLUGIN_ROOT}. So the server path and the hook command use different variables.
const SERVER_PATH_PREFIX: Readonly<Partial<Record<AgentId, string>>> = { qwen: "${extensionPath}${/}", gemini: "${extensionPath}${/}" };
// D-FU-RM-GEMINI-1: Gemini expands ${extensionPath} and ${/} in the manifest and in hook commands, and reads hooks only
// from <ext>/hooks/hooks.json. So its hook command names the extension path directly.
const HOOK_PATH_PREFIX: Readonly<Partial<Record<AgentId, string>>> = { gemini: "${extensionPath}${/}" };
const bundleArg = (row: AdapterRow, file: string): string => {
  const root = PLUGIN_ROOT_VAR[row.id];
  return root === undefined ? file : root + "/" + file;
};
const serverArg = (row: AdapterRow): string => {
  const prefix = SERVER_PATH_PREFIX[row.id];
  return prefix === undefined ? bundleArg(row, SERVER_BUNDLE) : prefix + SERVER_BUNDLE;
};

## 코드: src/setup/engine.ts (앞 60줄)
// src/setup/engine.ts
// ADR-0019 section 3 steps: preflight, detect, plan, apply, verify, rollback per agent, summary. No UI here.
// Owner decisions D3 (hook overhead budget) and D4 (v1 forms replaced by the absolute form).
import { geminiSettingsGate } from "./gemini-gate.ts";
import { zcodeConfigGate } from "./zcode-gate.ts";
import { piInstalledIn, piSettingsGate, piUserSettings } from "./pi-gate.ts";
import { vscodeSettingsGate } from "./vscode-gate.ts";
import { qwenHooksOff, qwenLinkGone, qwenUserDir } from "./qwen-gate.ts";
import { CODEX_TRUST_PATH, CODEX_UNTRUSTED_FIX, codexTrustEntries, listPluginHooks, pluginTrustEntries, untrustedPluginHooksDetail } from "./codex-trust.ts";
import type { PluginHook } from "./codex-trust.ts";
import { listCopilotHooks } from "./copilot-hooks.ts";
import { spawn, spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { closeSync, existsSync, mkdirSync, mkdtempSync, openSync, readFileSync, readSync, readdirSync, realpathSync, rmSync, statSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";

import { claudeDirOf, codexDirOf, codexPluginHomeOf, copilotDirOf, dataRootOf, geminiDirOf, kiroDirOf, opencodeCacheDirOf, opencodeDirOf, piAgentDirOf } from "../core/project/config-dir.ts";
import { AGENT_HOME_DIR, HOST_PLUGINS_DIR_NAME, INSTALLED_PLUGINS_FILE, D2_NODE_DETAIL, D2_NODE_FIX, D2_SQLITE_DETAIL, D2_SQLITE_FIX, DB_FILE_NAME, MCP_ENV_FIELD, MCP_ENV_VARS_FIELD, MCP_TOOLS_FIELD, SETUP_MANIFEST_FILE, NATIVE_INSTALL, OPENCODE_CONFIG_FILES, OPENCODE_PLUGIN_KEY, OPENCODE_PLUGINS_KEY, OPENCODE_PLUGIN_PATH, PI_NPM_UPDATE_ARGS, PROJECTS_DIR_NAME, SERVER_KEY, HOST_SEP_TOKEN, TOOL_ORDER, UPGRADE_KEEP_ASIDE_REASONS, UPGRADE_REPORT_ONLY_REASONS, V1_REASON } from "../core/contracts/constants.ts";
import { CtxError, formatError } from "../core/contracts/errors.ts";
import { nodeTooOld } from "../core/hooks/fallback.ts";
import { ADAPTERS, getAdapter } from "../adapters/table.ts";
import type { AgentId, HostConfigFormat, V1Finding } from "../core/contracts/types.ts";
import { detectV1, opencodeBareLoadsV1 } from "../core/ops/detect-v1.ts";
import { liveClaudeInstall } from "../core/ops/plugin-root.ts";
import { channelOf, compareVersions } from "../core/ops/doctor-env.ts";
import { isNativeOpencodeEntry, opencodeMcpOwn, OPENCODE_PACKAGE_DIR_HINT, opencodeDirPlugin, opencodeDirPlugins, opencodePluginDirs, opencodeProjectDir } from "../core/ops/doctor-config.ts";
import { atomicWriteFile, renameWithRetry, unlinkWithRetry } from "../core/ops/atomic-file.ts";
import { editHostConfigText, hostConfigValueAt, parseHostConfig } from "../core/ops/host-config.ts";
import { OMP_DISABLED_SERVERS_KEY, ompImportFiles, ompImportsUs } from "../core/ops/omp-import.ts";
import { hostLayout, hostText, withLayout } from "../core/ops/host-text.ts";
import { AGENT_FLAG, BACKUP_DIR, COMMAND_SKILLS, HOOK_BUNDLE, SERVER_BUNDLE, LOCK_FILE, SKILL_FILE, assertWritable, buildRegistry, configEdits, hookCommandString, renderSkill } from "./registry.ts";
import type { CheckRow, HookFile, HookInstall, NativePlugin, SetupContext } from "./registry.ts";
import { envValue, pathEntries, spawnForm, spawnShim, whichBin, winCmdLine } from "./spawn-bin.ts";
export { spawnForm, spawnShim, whichBin, winCmdLine };
import { SAMPLE_FILE, hookExitLine, hookSample, sampleText, sampleVerdict } from "./hook-sample.ts";

export const OVERHEAD_P95_MS = 15; // D3: hook wall minus bare node wall, p95, same host and run
/** CI-only knob: shared runners add jitter the D3 budget was not measured on. Unset means the 15 ms budget. */
function overheadBudgetMs(env: SetupContext["env"]): number {
  const n = Number(env.CM_HOOK_OVERHEAD_BUDGET_MS);
  return Number.isFinite(n) && n >= OVERHEAD_P95_MS ? n : OVERHEAD_P95_MS;
}
const HOOK_SAMPLES = 9;
const HOOK_ROUNDS = 5; // noise only adds time: a real overhead over budget fails every round
const P95 = 0.95;
const VERIFY_TIMEOUT_MS = 10_000;
const INSTALL_TIMEOUT_MS = 120_000; // D-SETUP-SLOW-1: a first run of an agent CLI can unpack its own package before `mcp add` answers
const MANIFEST = SETUP_MANIFEST_FILE;
const MANIFEST_DONE = "manifest.removed.json";
const FILES = "files";
const V1_HOOK_MARK = "context-mode hook";

export type AgentStatus = "PASS" | "FAIL" | "SKIPPED";
export interface Change { file?: string; path?: string; before?: unknown; after?: unknown; command?: string[]; }
export interface Check { name: string; ok: boolean; warn?: boolean; detail?: string; overheadP95Ms?: number; wallP95Ms?: number; bareP95Ms?: number; }
export interface AgentResult {
  id: AgentId; status: AgentStatus; reason?: string; v1: V1Finding[]; changes: Change[]; checks: Check[]; rolledBack?: boolean;
  /** OPEN-ITEMS H8, #1335: the host CLI file setup and doctor ran for this agent (absolute PATH file that passed the check). */
  bin?: string;

## SKILL.md: .claude/skills/release
---
name: release
description: Release context-mode v2 from the v2 branch. Runs the checks and the live test, shows the next version and notes, then starts the release workflow and watches it.
disable-model-invocation: true
---
Release context-mode v2 (ADR-0013). Starting the skill is the approval for this release; the preview in step 6 is for information, not a second approval. Stop and report at the first step that fails; do not retry a failed step with a different method.

1. Check the start state. Run `git branch --show-current` and `git status --porcelain`. The branch must be `v2` and the tree must be clean; if not, stop and report what is dirty. Run `gh auth status` and `git pull --ff-only`.
2. Run the E2E cases: `node e2e/cases/run.mjs`. If a row is `FAIL`, stop and report the failing case ids.
3. Run the v1 KEEP-PASS unit tests (GS4). `npm ci` installs the dev toolchain only (ADR-0013 "Trust boundary"); users never run npm. Then run `npx vitest run`. If one of the 131 tracked tests fails, stop and show its name.
4. Run the live test: `node e2e/live/run.mjs --all` (Sonnet 5, effort low, ADR-0017) and show its table. If a row is `FAIL`, stop. Then update the live-skip streak in `e2e/live/skip-streak.json` (`{ "streak": <n> }`): if the table has one or more `SKIPPED` rows, add 1 to `streak`; if it has none, reset it to 0. If the file changed, commit it on `v2` and push. If `streak` is now `LIVE_SKIP_LIMIT` (3) or more, refuse to continue: report which cases were skipped and the note on each row.
5. v1 migration checkpoint (GS10). The cases `e2e/live/cases/v1-migration-*.json` ran in step 4 (their `covers` paths include `v1-transition`, so `--all` selects them). Do not run them again; confirm each one is `PASS` in the step 4 table, and stop if one is not.
6. Preview. Run `node scripts/release/plan.mjs --dry-run`. Show the owner the next version and the release notes. If it says there is nothing to release, stop.
7. Start the release: `gh workflow run release.yml --ref v2 -f sha=$(git rev-parse HEAD)`.
8. Follow the new run with `gh run watch` and report each job status as it changes. At the end, report in one short table: version, release commit on `release`, GitHub Release URL, live test (passed, or skipped), and the smoke-install result per agent.

`skip-live`: if the owner types `/release skip-live`, skip steps 4 and 5 (the streak file does not change) and in step 6 run `node scripts/release/plan.mjs --dry-run --skip-live`, so the release notes carr

## 이슈 (전체 819개, 열린 bug 라벨 17개, 최근 8개)
- [open] ctx_doctor claude-code: D2 node FAIL (댓글 1, 2026-12-15)
- [open] D7 project/worktree FAIL: MCP server --agent omp/pi never resolves a project (pi:ctx.cwd missing) (댓글 0, 2026-12-15)
- [open] [Feature]: WorkBuddy (Tencent) host support — MCP-only route verified, needs a host id (댓글 2, 2026-12-14)
- [open] Three README "Security and privacy" lines promise more than the code does (댓글 2, 2026-12-14)
- [open] Read of an ~11 KB markdown file returns only its last 3 lines as if complete (댓글 1, 2026-12-14)
- [open] [Bug] OpenCode: message boundary ID markers (@<digits>@) leak into the rendered chat transcript (댓글 2, 2026-12-14)
- [open] First ctx_* call takes 12 – 18 minutes: retention scans the whole FTS tables once per expired source (댓글 2, 2026-12-14)
- [open] ctx_search: a stem or accent match (failing -> failed, deploiement -> déploiement) gets the chunk's  (댓글 1, 2026-12-14)