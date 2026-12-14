# erkamyaman/rust-anything
https://github.com/erkamyaman/rust-anything
설명: Rewrite your app in Rust, piece by piece, checked against the original at every step. Works with TypeScript, JavaScript, Python, Go, Ruby, Java, C, PHP, C#, Kotlin, PowerShell and Swift.
유형: Skill · 언어: Rust · 별 16597 · 라이선스 mit · 파일 3907개
보안 스캔: CAUTION 10 (MCP Rug Pull×6)
사용성 부족 항목: 

## 최상위 구조
.agents, .cargo, .claude-plugin, .coderabbit.yaml, .gitattributes, .githooks, .github, .gitignore, .mcp.json, ACCESSIBILITY.md, CHANGELOG.md, CLAUDE.md, CODE_OF_CONDUCT.md, CONTRIBUTING.md, Cargo.lock, Cargo.toml, DECISIONS.md, LICENSE-MIT, README.md, SECURITY.md, action.yml, crates, demo, directory, docs, evals, flake.nix, hk.pkl, mise.toml, npm, plugin, scripts, server.json, skills, src, tests, website

## README (앞 3500자)
<p align="center">
  <a href="https://rustanything.ai/">
    <img src="docs/assets/logo.png" width="140" height="140" alt="The Rust Anything crab">
  </a>
</p>

<h1 align="center">Rust Anything</h1>

<p align="center"><b>Check a Rust port against the program it replaces.</b></p>

<p align="center">
<a href="https://crates.io/crates/rust-anything"><img src="https://img.shields.io/crates/v/rust-anything?style=flat&colorA=111111&colorB=b34a1a&label=crates.io" alt="crates.io version"></a>
<a href="https://www.npmjs.com/package/rust-anything"><img src="https://img.shields.io/npm/v/rust-anything?style=flat&colorA=111111&colorB=b34a1a&label=npm" alt="npm version"></a>
<a href="https://github.com/erkamyaman/rust-anything/stargazers"><img src="https://img.shields.io/github/stars/erkamyaman/rust-anything?style=flat&colorA=111111&colorB=b34a1a&label=stars" alt="GitHub stars"></a>
<a href="https://discord.gg/FXhUEA8eBR"><img src="https://img.shields.io/badge/discord-join-111111?style=flat&colorA=111111&colorB=b34a1a" alt="Discord"></a>
<a href="#license"><img src="https://img.shields.io/badge/license-MIT-111111?style=flat&colorA=111111&colorB=b34a1a" alt="MIT license"></a>
<a href="https://rustanything.ai/"><img src="https://img.shields.io/endpoint?url=https%3A%2F%2Frustanything.ai%2Fbadge-downloads.json&style=flat" alt="Total downloads, crates.io and npm"></a>
</p>

Your coding agent writes Rust. Rust Anything records how the original behaves, replays the same inputs against the port and shows you where the two differ. It runs locally, with no account or telemetry.

**What a pass means.** `diff` compares the port with the recording under the selected rules. A passing `gate` means the port cleared the configured checks for behavior, build quality and tests. Where supported, `gate` also tries new inputs. Check the report for [accepted differences, known failures and skipped inputs](docs/how-it-works.md#what-loosens-a-verdict). Untested inputs can still behave differently.

## Install

With Cargo installed, run these commands one at a time in a project you trust.

```sh
cargo install rust-anything
rust-anything doctor
rust-anything analyze .
```

`doctor` checks your tools. If it reports only missing agent setup, you can still run `analyze` and try the example below. `analyze` [orders candidates by runtime dependency](docs/how-it-works.md#reading-a-recommendation) and flags risks without using a model or changing your code.

[npm, Homebrew, Scoop, Debian and Nix](docs/install.md) · [Connect your coding agent](docs/install.md#agents) · [Documentation](https://rustanything.ai/) · [Agent reference](https://rustanything.ai/llms.txt)

## Try it

A TypeScript function checks whether a string contains `@`. The first Rust port uses `starts_with`. It compiles and correctly rejects `"plain"`, but misses `"a@b"`.

```text
comparison: exact
1/2 cases match
- hasAt("a@b"): expected {"ok":true}, got {"ok":false}
  at return $ (value): expected true, got false
  from inputs (inputs.jsonl:1)
```

Change one line and replay the **same recording**.

```diff
-    Ok(text.starts_with('@'))
+    Ok(text.contains('@'))
```

```text
2/2 cases match
pass  held-out    50 fresh and 50 perturbed inputs match the original
Gate passed.
```

[Run the example from scratch](docs/examples/first-port.md) without an agent. The excerpts above show the two recorded calls and the 100 additional comparisons from one gate run.

**Would these tests catch a different bug?** Run `rust-anythin

## 코드: src/harness.rs (앞 60줄)
//! Steps 3 and 5's runtime half: record what the original code does, build the Rust module, and
//! replay the recorded cases against it.
//!
//! Both sides run in Node through small generated scripts, so the comparison sees exactly
//! what a JS caller sees. Values are encoded so `undefined`, `NaN`, `-0`, `Map`, `Set`,
//! `BigInt` and key order survive JSON.

pub mod sweep;

use crate::walk::Canonical;
use std::collections::BTreeMap;
use std::fmt::Write as _;
use std::path::{Path, PathBuf};
use std::process::Command;

use anyhow::{Context, Result, bail};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};

use crate::bridge::{Kind, Manifest, RType, param_type};
use crate::ts::exports::LocalType;
use crate::ts::shape::{self, Shape};

pub const CASES: &str = "cases.jsonl";
pub(crate) const WORK_DIR: &str = ".rust-anything";
pub(crate) const COVERAGE_DIR: &str = "coverage";

/// Strings that break naive ports: empty, case, whitespace, non-ASCII, astral, combining.
const STRINGS: &[&str] = &[
    "",
    "a",
    "ab",
    "abc",
    "hello",
    "hello world",
    "Hello World",
    "HELLO",
    "  padded  ",
    "a.b.c",
    "ns:key.path",
    "a:b:c",
    ":",
    ".leading",
    "trailing.",
    "a..b",
    "src/a/b.ts",
    "./x/**/*.json",
    "key_name-1",
    "{name} has {count} items",
    "line1\nline2",
    "tab\tseparated",
    "ünïcödé",
    "straße",
    "İstanbul",
    "ΣΊΣΥΦΟΣ",
    "日本語のテキスト",
    "emoji 👍🏽 mix",
    "😀",
    "a😀b😀c",
    "e\u{301}",

## 코드: src/gate.rs (앞 60줄)
//! Step 5: the definition of done for one port.
//!
//! fmt, clippy (warnings are errors), cargo tests, no unexplained `unsafe`, every function
//! ported, the built module exposes the original API, and the recorded behavior replays cleanly.

use std::collections::{BTreeSet, HashSet};
use std::path::{Path, PathBuf};
use std::process::Command;

use anyhow::{Context, Result};
use serde::{Deserialize, Serialize};

use crate::bridge::Manifest;
use crate::harness::{self, CASES, DiffOptions};
use crate::walk::Canonical;

#[derive(Debug, Serialize)]
pub struct Check {
    pub name: &'static str,
    pub passed: bool,
    pub detail: String,
    /// The next command or edit that clears a failed check.
    #[serde(skip_serializing_if = "Option::is_none")]
    pub fix: Option<String>,
}

/// Recovery guidance when an outside tool failed to start (structured `SpawnError`).
pub(crate) fn spawn_fix(err: &anyhow::Error) -> Option<String> {
    let spawn = err.downcast_ref::<crate::process::SpawnError>()?;
    Some(if spawn.missing {
        match crate::doctor::missing_command(&spawn.program) {
            Some(install) if !install.contains('\n') => {
                format!(
                    "install `{}` with `{install}`, or run `rust-anything doctor`",
                    spawn.program
                )
            }
            _ => format!(
                "run `rust-anything doctor` for how to install `{}`",
                spawn.program
            ),
        }
    } else {
        "run `rust-anything doctor` and check that the build tool can run".into()
    })
}

/// The fix for a failed `batch` check, distinguishing execution errors from mismatches.
fn batch_fix(batches: &[crate::batch_check::BatchDiff], crate_dir: &Path) -> Option<String> {
    let failed: Vec<_> = batches.iter().filter(|b| !b.ok()).collect();
    if failed.is_empty() {
        return None;
    }
    let c = crate_dir.display();
    let q = crate::app::cli_path(crate_dir);
    let has_error = failed.iter().any(|b| b.error.is_some());
    let has_mismatch = failed
        .iter()
        .any(|b| b.error.is_none() && (b.failed > 0 || b.rank_failed > 0));
    let has_collision = failed.iter().any(|b| {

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

<!-- skillu

## 이슈 (전체 971개, 열린 bug 라벨 7개, 최근 8개)
- [open] A Python unit on top of another: size never leaves the gated one out, N_ fails clippy, and a module  (댓글 0, 2026-12-14)
- [open] Java import comments can misclassify project BigDecimal as the JDK type (댓글 0, 2026-12-14)
- [open] Kotlin effect scan misses in-place java.util helpers such as `Arrays.sort(xs)` and `Collections.swap (댓글 0, 2026-12-13)
- [open] Refresh contributor cards after regular merges and grouped PRs (댓글 1, 2026-12-13)
- [open] Keep the previous npm packages intact when a platform binary is missing (댓글 1, 2026-12-13)
- [open] Show how to inspect recorded inputs on the website’s Coverage page (댓글 3, 2026-12-13)
- [open] Describe --json in six newer CLI commands and guard against blank help (댓글 0, 2026-12-13)
- [open] `coverage` counts an exactly representable Python `$int` as nonnumeric (댓글 1, 2026-12-13)