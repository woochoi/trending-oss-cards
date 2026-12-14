# EL4CTEO/fast-anything
https://github.com/EL4CTEO/fast-anything
설명: Don't rewrite it in Rust. Rewrite the 5% that's slow: profile your app, port the hot functions with your coding agent, prove they behave the same. Python, JS/TS, Ruby, Java, Kotlin, Go, PHP, C/C++, C#
유형: Skill · 언어: Rust · 별 6990 · 라이선스 apache-2.0 · 파일 175개
보안 스캔: SAFE 0 ()
사용성 부족 항목: CLAUDE.md/AGENTS.md

## 최상위 구조
.agents, .claude-plugin, .codex-plugin, .github, .gitignore, .mcp.json, CHANGELOG.md, CONTRIBUTORS.md, Cargo.lock, Cargo.toml, LICENSE-APACHE, LICENSE-MIT, README.md, commands, docs, examples, npm, rustfmt.toml, scripts, skills, src, tests

## README (앞 3500자)
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/EL4CTEO/fast-anything/main/docs/assets/wordmark.png">
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/EL4CTEO/fast-anything/main/docs/assets/wordmark-light.png">
    <img src="https://raw.githubusercontent.com/EL4CTEO/fast-anything/main/docs/assets/wordmark.png" alt="fast-anything" width="520">
  </picture>
</p>

<p align="center"><b>Don't rewrite it in Rust. Rewrite the 5% that's slow.</b></p>

<p align="center">
  <a href="https://trendshift.io/repositories/371252" target="_blank" rel="noopener noreferrer"><img src="https://trendshift.io/api/badge/trendshift/repositories/371252/daily?language=Rust" alt="EL4CTEO/fast-anything: Rust repository of the day on Trendshift" width="250" height="55"></a>
</p>

<p align="center">
  <a href="https://www.npmjs.com/package/@el4cteo/fast-anything"><img src="https://img.shields.io/npm/v/@el4cteo/fast-anything?color=f74c00&label=npm" alt="npm"></a>
  <a href="https://crates.io/crates/fast-anything"><img src="https://img.shields.io/crates/v/fast-anything?color=f74c00" alt="crates.io"></a>
  <a href="https://github.com/EL4CTEO/fast-anything/actions/workflows/ci.yml"><img src="https://github.com/EL4CTEO/fast-anything/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <img src="https://img.shields.io/badge/Python%20%C2%B7%20Node%20%C2%B7%20TypeScript%20%C2%B7%20Ruby%20%C2%B7%20Java%20%C2%B7%20Kotlin%20%C2%B7%20Go%20%C2%B7%20PHP%20%C2%B7%20C%20%C2%B7%20C%2B%2B%20%C2%B7%20CUDA%20%C2%B7%20Swift%20%C2%B7%20C%23%20%C2%B7%20R%20%C2%B7%20PowerShell-2563eb" alt="Python, Node, TypeScript, Ruby, Java, Kotlin, Go, PHP, C, C++, CUDA, Swift, C#, R, PowerShell">
  <img src="https://img.shields.io/badge/Claude%20Code-plugin-d97757" alt="Claude Code plugin">
  <img src="https://img.shields.io/badge/MCP-server-555" alt="MCP server">
  <a href="#license"><img src="https://img.shields.io/badge/license-MIT%20%7C%20Apache--2.0-555" alt="MIT or Apache-2.0"></a>
</p>

Most of an app's runtime sits in a few functions. **fast-anything** finds them, has your coding agent port *only those* to Rust, proves the port returns the same results on real recorded calls, and swaps it in. Reversible, one function at a time.

<p align="center"><img src="https://raw.githubusercontent.com/EL4CTEO/fast-anything/main/docs/assets/demo.gif" alt="fast-anything go --agent claude -- python app.py" width="820"></p>

## Install

```sh
npm i -g @el4cteo/fast-anything      # or: cargo install fast-anything
```

The command is `fast-anything`. Scanning needs only your app's runtime; porting needs Rust ([rustup](https://rustup.rs)). `fast-anything doctor` checks both.

## Use

```sh
fast-anything go --agent claude -- python app.py
```

Use the command you normally run your app with (`node app.ts`, `go run .`, `gradle run`, `dotnet run`, `pwsh app.ps1`, …). `--agent` takes `claude`, `codex` or any command that reads a prompt on stdin.

Step by step:

| command | what it does |
|---|---|
| `scan [--] <cmd>` | profiles the app and ranks functions by time and portability |
| `port [id]` | records real calls and creates a one-function Rust crate with a `TASK.md` |
| `verify` | builds the port and replays every recorded call against it |
| `enable` / `disable` | switches the Rust in or out |
| `check` | replays enabled ports and checks whole-app correctness and performance for CI |
| `bench` | time

## 코드: src/node.rs (앞 60줄)
//! Node.js backend (JavaScript and TypeScript): V8 CPU profile, call recording through a temporary
//! block appended to the module, a napi-rs crate, and a reversible shim that rebinds the function.

use crate::backend::{self, Profile, Recording};
use crate::hotspot::Hotspot;
use crate::python::DISABLE_ENV;
use crate::state::{Ctx, Port, Verify};
use crate::util::{combined, forward_slashes, output, relative, rust_ident, slug, tail};
use anyhow::{Context, Result, bail, ensure};
use serde_json::{Value, json};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::{Command, Output, Stdio};
use std::time::Duration;

const RUNNER: &str = include_str!("node/runner.mjs");
const RECORDER: &str = include_str!("node/recorder.cjs");
const STOP: &str = include_str!("node/stop.cjs");

pub fn is_node(program: &str) -> bool {
    Runtime::of(program).is_some()
}

/// The JavaScript runtime the app runs on. Bun and Deno run the same ports: they load Node-API
/// addons, and write the same .cpuprofile files as Node with --cpu-prof.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Runtime {
    Node,
    Bun,
    Deno,
}

impl Runtime {
    pub fn of(program: &str) -> Option<Runtime> {
        match crate::util::program_stem(program).as_str() {
            "node" | "nodejs" => Some(Runtime::Node),
            "bun" => Some(Runtime::Bun),
            "deno" => Some(Runtime::Deno),
            _ => None,
        }
    }

    fn name(self) -> &'static str {
        match self {
            Runtime::Node => "node",
            Runtime::Bun => "bun",
            Runtime::Deno => "deno",
        }
    }

    /// The app's own arguments: without the "run" of  bun run app.ts  or  deno run -A app.ts.
    fn app_args(self, args: &[String]) -> &[String] {
        match args.first() {
            Some(a) if a == "run" && self != Runtime::Node => &args[1..],
            _ => args,
        }
    }

    /// Arguments that run the app with fast-anything's options first.
    fn with(self, options: &[&str], args: &[String]) -> Vec<String> {

## 코드: src/python.rs (앞 60줄)
//! Python backend: profile with cProfile, record real calls, scaffold a PyO3 crate, build it,
//! replay the recordings against it, and swap it in with a small reversible shim.

use crate::backend::{self, Profile, Recording};
use crate::hotspot::Hotspot;
use crate::state::{Ctx, Port, Verify};
use crate::util::{combined, forward_slashes, output, relative, rust_ident, tail};
use anyhow::{Context, Result, bail, ensure};
use serde_json::{Value, json};
use std::fs;
use std::path::{Path, PathBuf};
use std::process::{Command, Output, Stdio};
use std::time::Duration;

const RUNNER: &str = include_str!("python/runner.py");
const HOOK: &str = include_str!("python/sitecustomize.py");
const PYO3: &str = "0.30";
/// rust-numpy, for NDArray parameters and results; its versions follow PyO3's.
const NUMPY: &str = "0.30";
pub const DISABLE_ENV: &str = "FAST_ANYTHING_DISABLE";

pub fn is_python(program: &str) -> bool {
    let stem = crate::util::program_stem(program);
    stem == "py" || stem.starts_with("python") || stem.starts_with("pypy")
}

/// Tools that run a command inside a project's virtualenv: `uv run app.py`, `poetry run python app.py`.
const ENV_RUNNERS: &[&str] = &["uv", "poetry", "pipenv", "pdm", "hatch", "rye"];

/// `uv run [python] app.py ...` (and the other ENV_RUNNERS) as `<the env's python> app.py ...`, so
/// every later run uses the same interpreter and packages. `query` runs the runner's own python
/// and returns what it prints. None when the command doesn't start with a runner.
pub fn unwrap_env_runner(command: &[String], query: impl Fn(&[&str]) -> Result<String>) -> Result<Option<Vec<String>>> {
    let runner = crate::util::program_stem(command.first().map(String::as_str).unwrap_or_default());
    if !ENV_RUNNERS.contains(&runner.as_str()) || command.get(1).map(String::as_str) != Some("run") {
        return Ok(None);
    }
    let mut rest = &command[2..];
    if rest.first().is_some_and(|a| is_python(a)) {
        rest = &rest[1..];
    }
    let shown = command[..2].join(" ");
    match rest.first().map(String::as_str) {
        None => bail!("name the script after {shown}, e.g.  fast-anything scan -- {shown} app.py"),
        Some(a) if a.starts_with('-') && a != "-m" => bail!(
            "fast-anything can't pass options to {shown}. Get its interpreter with  {shown} python -c \"import sys; print(sys.executable)\"  and scan with that: fast-anything scan -- <that python> app.py"
        ),
        Some(a) if a != "-m" && !a.ends_with(".py") => bail!(
            "{a} isn't a .py script. Run the code it starts as  {shown} python -m <module>  or  {shown} python <script>.py"
        ),
        _ => {}
    }
    let mut ask = command[..2].iter().map(String::as_str).collect::<Vec<_>>();
    // -X utf8: a piped stdout is in the ANSI code page on Windows, and the path is read back as UTF-8
    ask.extend(["python", "-X", "utf8", "-c", "import sys; print(sys.executable)"]);
    let exe = query(&ask)?.trim().to_string();
    ensure!(!exe.is_empty(), "{shown} didn't say which python it uses");
    Ok(Some(std::iter::once(exe).chain(rest.iter().cloned()).collect()))
}


## SKILL.md: skills/fast-anything
---
name: fast-anything
description: Speed up a slow Python, Node.js/TypeScript, Ruby, Java, Kotlin, Go, PHP, C, C++, CUDA, Swift, C#, R or PowerShell app by porting its hottest pure functions to Rust and proving each port gives the same results on real recorded calls. Use when the user wants their Python code faster, asks about hot paths or profiling, or says "rewrite the slow part in Rust".
---

# fast-anything

The `fast-anything` CLI measures, records, builds, checks and swaps. You write the Rust.
(The same steps are MCP tools: `fast_scan`, `fast_port`, `fast_verify`, `fast_enable`, `fast_bench`, `fast_report`; `fast_languages` and `fast_doctor` say what it speaks and what is installed.)

## Loop

1. **Scan**: `fast-anything scan -- python app.py`, using the command the user runs their app with
   (a representative workload, not the test suite). Pick the top function marked "port it".
   Skip anything under 2% of the run: porting it can't make a visible difference. A row marked
   "time is in callees/I/O" has a high total but under 2% self time: the run waits on a database,
   the network or a library, which a port can't speed up.
2. **Port**: `fast-anything port <id>`. It re-runs the app, records up to 500 real calls, and creates
   `.fast/ports/<id>/` with a stub and a `TASK.md`. Read TASK.md fully: it names the editable file and can
   contain real argument and return values from the workload. If the workload has sensitive data, record with a
   representative workload using synthetic or sanitized values.
3. **Write the Rust** in the editable file TASK.md names (`src/lib.rs` for Python and JavaScript/TypeScript, `src/port.rs` for every other language; the other file is generated glue):
   - Same semantics: Unicode code points (`.chars()`), except that JavaScript, Java, Kotlin, C# and PowerShell count UTF-16 units (`encode_utf16()`) and Swift iterates grapheme clusters (follow the language note in TASK.md); integer ranges, float operation order, error cases.
   - Fast: borrow, no needless allocation, ASCII fast paths, `with_capacity`.
   - Keep the function and module names. Run `cargo check` in the crate.
4. **Verify**: `fast-anything verify <id>` builds in release mode and replays every recorded call.
   On mismatch, read the failing call, fix, verify again. Never edit the recordings.
5. **Enable**: `fast-anything enable <id>`, then `fast-anything bench` and `fast-anything report`.
6. Tell the user the end-to-end speedup, the per-call speedup, and 

## 이슈 (전체 99개, 열린 bug 라벨 0개, 최근 8개)
- [open] Report tables break when a function ID contains a pipe (댓글 0, 2026-12-07)
- [closed] scan: 'port it' ignores self time, and a failing profiled command leaves no profile (댓글 0, 2026-12-07)
- [closed] Python/C# scan aborts with `path segment contains separator ':'` when the project path contains a co (댓글 0, 2026-12-07)
- [open] Evidence-backed pilots for the remaining excluded targets: native ABI, shell builtins, and build ada (댓글 0, 2026-12-05)
- [closed] --agent codex fails on Codex CLI 0.173: 'codex exec --full-auto' is no longer accepted (댓글 1, 2026-12-05)
- [closed] Report says a helper was ported when the Rust port still calls Python (댓글 1, 2026-12-02)
- [closed] Bun scan marks a function taking a SQLite Database as worth porting (댓글 1, 2026-12-02)
- [closed] Python scan reports no hotspots when -C points to a symbolic link (댓글 1, 2026-12-02)