# erkamyaman/rust-anything
https://github.com/erkamyaman/rust-anything
설명: Rewrite your app in Rust, piece by piece, checked against the original at every step. Works with TypeScript, JavaScript, Python, Go, Ruby, Java, C, PHP, C#, Kotlin, PowerShell and Swift.
유형: Skill · 언어: Rust · 별 15054 · 라이선스 mit · 파일 3761개
보안 스캔: CAUTION 10 (MCP Rug Pull×6)
사용성 부족 항목: 

## 최상위 구조
.agents, .cargo, .claude-plugin, .coderabbit.yaml, .gitattributes, .githooks, .github, .gitignore, .mcp.json, ACCESSIBILITY.md, CHANGELOG.md, CLAUDE.md, CODE_OF_CONDUCT.md, CONTRIBUTING.md, Cargo.lock, Cargo.toml, DECISIONS.md, LICENSE-MIT, README.md, SECURITY.md, action.yml, demo, directory, docs, evals, flake.nix, hk.pkl, mise.toml, npm, plugin, scripts, server.json, skills, src, tests, website

## README (앞 3500자)
<p align="center">
  <a href="https://rustanything.ai/">
    <img src="docs/assets/logo.png" width="140" height="140" alt="The Rust Anything crab">
  </a>
</p>

<h1 align="center">Rust Anything</h1>

<p align="center"><b>Port your app to Rust with your coding agent, and prove the port still behaves the same. Free and open source, runs on your machine, no account.</b></p>

<p align="center">
<a href="https://crates.io/crates/rust-anything"><img src="https://img.shields.io/crates/v/rust-anything?style=flat&colorA=111111&colorB=b34a1a&label=crates.io" alt="crates.io version"></a>
<a href="https://www.npmjs.com/package/rust-anything"><img src="https://img.shields.io/npm/v/rust-anything?style=flat&colorA=111111&colorB=b34a1a&label=npm" alt="npm version"></a>
<a href="https://github.com/erkamyaman/rust-anything/stargazers"><img src="https://img.shields.io/github/stars/erkamyaman/rust-anything?style=flat&colorA=111111&colorB=b34a1a&label=stars" alt="GitHub stars"></a>
<a href="https://discord.gg/FXhUEA8eBR"><img src="https://img.shields.io/badge/discord-join-111111?style=flat&colorA=111111&colorB=b34a1a" alt="Discord"></a>
<a href="#license"><img src="https://img.shields.io/badge/license-MIT-111111?style=flat&colorA=111111&colorB=b34a1a" alt="MIT license"></a>
<a href="https://rustanything.ai/"><img src="https://img.shields.io/endpoint?url=https%3A%2F%2Frustanything.ai%2Fbadge-downloads.json&style=flat" alt="Total downloads, crates.io and npm"></a>
<a href="https://crates.io/crates/rust-anything"><img src="https://img.shields.io/crates/d/rust-anything?style=flat&colorA=111111&colorB=b34a1a&label=crates.io%20downloads" alt="crates.io downloads"></a>
<a href="https://www.npmjs.com/package/rust-anything"><img src="https://img.shields.io/npm/d18m/rust-anything?style=flat&colorA=111111&colorB=b34a1a&label=npm%20downloads" alt="npm downloads"></a>
</p>

**14.6K GitHub stars · 1.2K forks · 108 contributors** · #1 Rust repository of the day and the week on Trendshift

> Rust Anything has no translator inside. Your coding agent writes the Rust. Rust Anything records what the original code does, replays every recorded case against the port, and only calls the port done when every case matches. [Docs](https://rustanything.ai/)

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/how-it-works-dark.svg">
    <img src="docs/assets/how-it-works-light.svg" width="880" alt="analyze plans what to port; rust-anything go bridges, records, lets your agent port and gates the result">
  </picture>
</p>

**Contents:** [Why](#why) · [Install](#install) · [Try it](#try-it) · [Results](#results) · [How it works](#how-it-works) · [Languages](#languages) · [Commands](#commands) · [Security and privacy](#security-and-privacy) · [Consulting](#consulting) · [Sponsors](#sponsors) · [License](#license) · [Community](#community)

## Why

Coding agents made rewriting cheap. The hard part is the question after: is the Rust version the same? Same output, same errors, same edge cases.

- **Done means same behavior, not "it compiles".** `gate` passes only when every recorded case matches, and `cargo fmt`, `clippy`, `cargo test`, an `unsafe` check and a stub check pass.
- **One function at a time.** Callers keep the same API, the rest of the app stays where it is, and `disable` switches back.
- **Whole apps too.** A Rust front door sits in front of a CLI or server and sends each request to Rust or to the original, so the app works at ev

## 코드: src/app.rs (앞 60줄)
//! App-level record and replay for CLIs, in any language: the program is a black box.
//!
//! `record` runs the original on cases (the app's own examples, an inputs file, semantic traps)
//! twice, marks what differs between the two runs as noise, and writes each case as trycmd files
//! in `rust/app-cases/`. `replay` runs any build against those files and reports what differs.

use crate::walk::Canonical;
use std::collections::{BTreeMap, BTreeSet, HashMap};
use std::io::Write;
use std::path::{Component, Path, PathBuf};
use std::process::{Command, Stdio};
use std::sync::atomic::{AtomicUsize, Ordering};
use std::time::{Duration, Instant};

use anyhow::{Context, Result, bail, ensure};
use regex::Regex;
use serde::{Deserialize, Serialize};
use serde_json::Value;
use toml_edit::{DocumentMut, Item, Table, value};

use crate::analyze::par_map;
use crate::obligations::stack_for;

pub const CASES_DIR: &str = "rust/app-cases";
pub const CONFIG_FILE: &str = "rust-anything.json";
pub const REPORT_FILE: &str = "replay-report.md";
pub const FALLBACK_ENV: &str = "RUST_ANYTHING_FALLBACK_LOG";
/// The variable that makes a generated front door journal its fallbacks (`obligations fallbacks`
/// reads the file). The writer is `front_door_journal.rs.in`, which spells the same name.
pub const JOURNAL_ENV: &str = "RUST_ANYTHING_FALLBACK_JOURNAL";
pub const BUILTIN_NORMALIZERS: [&str; 3] = ["timestamps", "uuids", "key-order"];
pub(crate) const SCHEMA: &str = "rust-anything/app-cases@1";
pub(crate) const MAX_TRAPS: usize = 300;
pub(crate) const FRESH_DIR: &str = "files";
const REMOVED_EXT: &str = "removed";
const MAX_INPUT_FILE: u64 = 1 << 20;
const TIMESTAMP: &str = r"\b(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun) (?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) \d{2} \d{4} \d{2}:\d{2}:\d{2} GMT[+-]\d{4}(?: \([^)\n]*\))?|\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(?::\d{2}(?:[.,]\d+)?)?(?:Z|[+-]\d{2}:?\d{2})?|\b\d{2}:\d{2}:\d{2}(?:[.,]\d+)?\b";
const UUID: &str =
    r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b";

pub(crate) const INT_TRAPS: [&str; 8] = [
    "-7",
    "0",
    "-1",
    "2147483648",
    "9007199254740993",
    "9223372036854775807",
    "-9223372036854775808",
    "18446744073709551616",
];
pub(crate) const FLOAT_TRAPS: [&str; 7] = [
    "-0.0",
    "0.1",
    "0.30000000000000004",
    "1e21",
    "1e-7",
    "5e-324",
    "1.7976931348623157e308",
];
pub(crate) const STRING_TRAPS: [&str; 10] = [

## 코드: src/mcp.rs (앞 60줄)
//! MCP server over stdio: every step as a tool, for any agent.
//!
//! Newline-delimited JSON-RPC 2.0, as the MCP stdio transport specifies. The protocol surface
//! is small (initialize, server/discover, tools/list, tools/call, prompts/list, prompts/get, ping,
//! progress and cancellation), so it is implemented directly on serde_json instead of pulling in
//! an SDK. Clients of 2026-07-28 send no `initialize`: each request carries its version in
//! `_meta`, and its result says `resultType` and names the server.
//!
//! Each tools/call runs on its own thread, so ping and notifications/cancelled are answered
//! while a long call runs; one writer thread owns stdout and writes whole lines. A cancelled
//! call has the processes it started killed, and the end of input waits a little for cancelled
//! calls to stop.

use std::collections::HashMap;
use std::io::{BufRead, Write};
use std::path::{Path, PathBuf};
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::mpsc::Sender;
use std::sync::{Arc, Mutex, PoisonError};
use std::thread::JoinHandle;
use std::time::{Duration, Instant};

use anyhow::{Context, Result};
use serde_json::{Value, json};

use crate::{analyze, app, bridge, delivery, front_door, gate, harness, lift, obligations, shadow};

const PROTOCOL_VERSION: &str = "2025-06-18";
const SUPPORTED_PROTOCOL_VERSIONS: &[&str] = &[PROTOCOL_VERSION, "2025-03-26", "2024-11-05"];
/// The revision without `initialize`, whose requests carry the version in `_meta`.
const STATELESS_PROTOCOL_VERSION: &str = "2026-07-28";
const VERSION_KEY: &str = "io.modelcontextprotocol/protocolVersion";
const CAPABILITIES_KEY: &str = "io.modelcontextprotocol/clientCapabilities";
const SERVER_INFO_KEY: &str = "io.modelcontextprotocol/serverInfo";
const INSTRUCTIONS: &str = "Rewrite TypeScript/JavaScript, Python, C, Go, Ruby, Java, Kotlin, PHP, C#, \
    PowerShell or Swift apps in Rust, one verified piece at a time. Loop per unit: analyze -> bridge -> \
    record -> (port src/port.rs) -> build -> diff -> shadow (skip for PHP, C#, PowerShell, \
    and Swift) -> gate. Never mark a port done before gate passes. Read rust/RULES.md (`rules`) \
    before porting; when the user corrects behavior, add it with `rules`.";

pub fn serve() -> Result<()> {
    serve_io(std::io::stdin().lock(), std::io::stdout())
}

/// In-flight tools/call requests by id, each with its cancellation.
type Running = Arc<Mutex<HashMap<String, Arc<Cancel>>>>;

/// How long the server, at the end of its input, waits for cancelled calls to stop before it
/// exits.
const CANCELLED_GRACE: Duration = Duration::from_secs(5);

/// One tools/call's cancellation: the flag `notifications/cancelled` sets, and the process
/// groups the call started, which a cancellation kills.
#[derive(Default)]
struct Cancel {
    flag: AtomicBool,
    groups: Mutex<Vec<u32>>,
}

impl Cancel {

## SKILL.md: directory/skills/rust-anything
---
name: rust-anything
description: Port or migrate TypeScript/JavaScript, Python, C, Go, Ruby, Java, Kotlin, PHP, C#, PowerShell and Swift to Rust with the rust-anything CLI, from one hot function up to a whole app rewritten as a pure Rust app - profile, plan, bridge one unit at a time, record the original's behavior, port, diff, bench, shadow and gate; batch hot loops so they run in Rust on all cores. Also writes a new CLI app in Rust spec first, checked against cases the user approved. Use when asked to rewrite, port or migrate code or an app to Rust, to plan such a migration, to make slow code faster with Rust, or to build a new command-line tool in Rust.
---

# Migration to Rust with rust-anything

rust-anything gives you ground truth; you write the Rust. Port one unit at a time, even when the
goal is the whole app, and call a unit's port done only when `gate` passes. A whole app is done
only when `rust-anything obligations <repo> --check` also lists nothing and `app lift` has passed.

**Whole app to a pure Rust app** (the user wants the app rewritten in Rust, with the original kept
only as reference): read [whole-app.md](whole-app.md) first and follow it. It grills the user on
the decisions, researches the dependencies, records the whole app, puts a Rust front door in front
of the original, runs the steps below for every unit, then lifts the app to a standalone Rust
binary (or, for a library, one pure Rust crate). CLIs, HTTP servers and libraries.

**A new app in Rust** (nothing to port: the user wants a new command-line tool): read
[new-app.md](new-app.md) and follow it. The user's approved cases stand in for the original:
`rust-anything new` starts the app with a spec, the user approves its cases, and `spec check`
decides when it is done.

The language is detected; `--lang` overrides it. The steps are the same for every language; the
bridge and the traps differ, and the original's callers keep their API. **Before writing a port,
read the file for the unit's language** in [languages/](languages/): how its constructs map to
Rust, and the traps that made recorded cases differ.
[typescript.md](languages/typescript.md) (TS and JS), [python.md](languages/python.md),
[go.md](languages/go.md), [ruby.md](languages/ruby.md), [java.md](languages/java.md),
[kotlin.md](languages/kotlin.md), [c.md](languages/c.md), [php.md](languages/php.md),
[csharp.md](languages/csharp.md), [powershell.md](languages/powershell.md),
[swift.md](languages/swift.md).

Tools: the 

## 이슈 (전체 865개, 열린 bug 라벨 0개, 최근 8개)
- [open] explore on a Python class writes its call sequences in JavaScript: `new Toggle(false).name(undefined (댓글 0, 2026-12-08)
- [open] app drift on a server recording whose `http/` folder is gone ends in "run `rust-anything app record` (댓글 0, 2026-12-08)
- [open] app lift tells a CLI recorded with `--normalize key-order` to "also run `rust-anything app replay` i (댓글 0, 2026-12-08)
- [open] drift-report.md says to record again with `rust-anything app record <repo>`, which deletes every cas (댓글 0, 2026-12-08)
- [open] app shadow with no recording says "record the server first (`rust-anything app record --http`)", wit (댓글 0, 2026-12-08)
- [open] explore says "stopped at 3 states (`--explore-states`)", a flag `explore` refuses: its own are `--st (댓글 0, 2026-12-08)
- [open] C: `getppid()`, `getgid()`, `geteuid()` and `getegid()` are not seen as reading the environment, whi (댓글 0, 2026-12-08)
- [open] PHP: a function that reads or writes `$GLOBALS['rate']` is bridged, while the same function with `gl (댓글 0, 2026-12-08)