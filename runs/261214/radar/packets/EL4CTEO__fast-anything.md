# EL4CTEO/fast-anything
https://github.com/EL4CTEO/fast-anything
설명: Fix the 5% that's slow. Give it the command that feels slow: it profiles the run, tries changes in a private copy and proves the time saved, with the diff and the memory cost. CLI, MCP server and plug
유형: Skill · 언어: Rust · 별 7503 · 라이선스 apache-2.0 · 파일 497개
보안 스캔: SAFE 0 ()
사용성 부족 항목: 

## 최상위 구조
.agents, .claude-plugin, .codex-plugin, .gitattributes, .github, .gitignore, .mcp.json, .prettierignore, .prettierrc, CHANGELOG.md, CONTRIBUTORS.md, Cargo.lock, Cargo.toml, LICENSE-APACHE, LICENSE-MIT, README.md, clippy.toml, crates, docs, examples, fast-anything-llvm.cmd, fast-anything.cmd, package-lock.json, package.json, rustfmt.toml, scripts, skills, src, tests, tsconfig.json

## README (앞 3500자)
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/wordmark-gap-on-light.svg">
    <img src="docs/assets/wordmark-gap.svg" alt="Fast Anything" width="460">
  </picture>
</p>

<p align="center">
  <a href="https://trendshift.io/repositories/371252" target="_blank" rel="noopener noreferrer"><img src="https://trendshift.io/api/badge/trendshift/repositories/371252/daily?language=Rust" alt="EL4CTEO/fast-anything: Rust repository of the day on Trendshift" width="250" height="55"></a>
</p>

<p align="center">
  <a href="https://www.npmjs.com/package/@el4cteo/fast-anything"><img src="https://img.shields.io/npm/v/@el4cteo/fast-anything?color=f74c00&label=npm" alt="npm"></a>
  <a href="https://github.com/EL4CTEO/fast-anything/actions/workflows/ci.yml"><img src="https://github.com/EL4CTEO/fast-anything/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://github.com/EL4CTEO/fast-anything/stargazers"><img src="https://img.shields.io/github/stars/EL4CTEO/fast-anything?color=f74c00" alt="GitHub stars"></a>
  <img src="https://img.shields.io/badge/Python%20%C2%B7%20Node%20%C2%B7%20TypeScript%20%C2%B7%20Ruby%20%C2%B7%20Java%20%C2%B7%20Kotlin%20%C2%B7%20Go%20%C2%B7%20PHP%20%C2%B7%20C%20%C2%B7%20C%2B%2B%20%C2%B7%20CUDA%20%C2%B7%20Swift%20%C2%B7%20C%23%20%C2%B7%20R%20%C2%B7%20PowerShell-2563eb" alt="Python, Node, TypeScript, Ruby, Java, Kotlin, Go, PHP, C, C++, CUDA, Swift, C#, R, PowerShell">
  <img src="https://img.shields.io/badge/Claude%20Code-plugin-d97757" alt="Claude Code plugin">
  <img src="https://img.shields.io/badge/MCP-server-555" alt="MCP server">
  <a href="#license"><img src="https://img.shields.io/badge/license-MIT%20%7C%20Apache--2.0-555" alt="MIT or Apache-2.0"></a>
</p>

# Fast Anything

Give Fast Anything the command that feels slow. It profiles the run, tests changes in a private copy and shows you the diff, the time saved and the memory cost.

You or your coding agent can optimize in the current language, explore a port or compare both on the same workload.

[CLI guide](docs/cli.md) · [AI agents](docs/agents.md) · [Languages](docs/languages.md) · [Benchmarks](docs/benchmarks.md) · [Coming from V1](docs/migrating-from-v1.md)

![Fast Anything running a two-file TypeScript optimization in Windows Terminal](docs/demo.gif)

In this demo, `--bundle` indexes allowed accounts in one TypeScript file and reuses a currency formatter in another. Fast Anything checks each function separately, then times the entire invoice report. The recording skips waiting time. The table below comes from a separate run.

## Install

```sh
npm i -g @el4cteo/fast-anything
fast-anything doctor
```

You need Node 24.14 or newer and Git. The package brings a prebuilt worker for Windows x64, Linux x64 and arm64, and macOS. `doctor` lists the runtimes and compilers it found.

Version 3 is a rewrite. If you used 1.x, read [what changed](docs/migrating-from-v1.md) before upgrading.

## Try the demo

The package includes a small TypeScript invoice report. Copy it somewhere you can write, then let Fast Anything find and test two fixes.

```sh
cp -r "$(npm root -g)/@el4cteo/fast-anything/examples/ts-invoices" invoices
fast-anything go --bundle --cwd invoices
fast-anything diff --cwd invoices
```

For the guided menu, run `fast-anything` in your project folder.

## Use your own project

Pick a command that finishes and produces repeatable output. Here’s how to find and investigate a bottleneck in a [TypeScrip

## 코드: src/report.ts (앞 60줄)
import { join } from 'node:path';
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { basename } from 'node:path';
import { trialName, uncertainTiming } from './meta.js';
import { distribution, distributionStyle } from './report-timing.js';
import { opportunity, priorities, costName, outputWarnings } from './insights.js';
import { atomic, clean } from './system.js';
import { symbolId, type Attempt, type Session } from './model.js';
const esc = (x: unknown) =>
  clean(String(x))
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#39;');
const ms = (seconds: number) => (seconds * 1000).toFixed(1) + ' ms';
const pct = (n: number) => (n * 100).toFixed(1) + '%';
const style = `
:root{color-scheme:dark;--text:#f4f1ed;--muted:#a19f9d;--line:#343332;--orange:#ff7448;--green:#73e0b7}
*{box-sizing:border-box}body{margin:0 auto;padding:32px 5vw 80px;max-width:1260px;background:#141516;color:var(--text);font:15px/1.5 system-ui,sans-serif}
header,section>div:first-child,.row{display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap}
header{padding-bottom:22px;border-bottom:1px solid var(--line);font-size:18px;font-weight:650;letter-spacing:-.7px}b.logo{color:var(--orange);font-size:23px}
code,.label,small,th,button,td{font:13px/1.5 ui-monospace,Consolas,monospace}
code{overflow-wrap:anywhere}small,th,.label,p{color:var(--muted)}small,.label,th{font-size:11px;letter-spacing:1.5px;text-transform:uppercase}
h1{font-size:clamp(34px,6vw,78px);line-height:1.04;letter-spacing:-.065em;margin:12px 0 20px;overflow-wrap:anywhere}h2{font-weight:550;letter-spacing:-.8px;font-size:23px}
section{margin-top:42px;border-top:1px solid var(--line);padding-top:6px}
.hero{margin-top:52px;display:grid;grid-template-columns:2fr 1fr;gap:32px;align-items:end}
em{display:block;color:var(--green);font:600 clamp(42px,8vw,95px)/1 system-ui;letter-spacing:-.07em}
.badge{color:var(--green)}.badge:before{content:'●  '}.num{color:var(--orange);margin-right:12px}
.scroll{overflow:auto}table{width:100%;border-collapse:collapse;white-space:nowrap}th,td{text-align:left;padding:14px 15px 14px 0;border-bottom:1px solid #2a2a2a}td{font-size:14px}.good{color:var(--green)}.bad{color:var(--orange)}
.track{background:#242628;height:10px;overflow:hidden;flex:1;min-width:110px}.track i{display:block;height:100%;background:var(--orange)}
.row{margin:14px 0}.row code{width:32%;min-width:180px}.row span{font:13px ui-monospace,monospace;width:80px;text-align:right}
details{border-bottom:1px solid var(--line);padding:16px 0}summary{cursor:pointer}summary:hover,button:hover{color:white}button{background:transparent;color:var(--muted);border:1px solid #444;border-radius:6px;padding:5px 12px;cursor:pointer}
html{scroll-padding-top:18px}nav{display:flex;gap:8px 24px;flex-wrap:wrap;margin-top:18px}
nav a{font-size:14px;color:var(--muted);text-decoration:none;padding:4px 0;border-bottom:1px solid var(--line)}
nav a:hover,nav a:focus-visible{color:var(--text);border-color:var(--orange)}
.hero>div{min-width:0}.hero h1{font-size:clamp(32px,5vw,68px)}.hero em{font-size:clamp(38px,6vw,78px)}
.hero .neutral{color:var(--text)}.hero .tentative,.tentative{color:#f7bd63}.hero .stopped{color:#ff936d}
.hero p{margin:8px 0 0}.hero .command{display:block;color:#ceccc5}
code,td,em{font-variant-numeric:tabular-nums}.verdict{font-weight:550}
#trials{scroll-margin:15px}.raw{word-spacing:3px;font-size:13px}.raw strong{font-family:system-ui;word-spacing:normal;color:var(--text)}
.result-note{color:var(--text);font-size:15px;margin-top:0}
[hidden]{display:none!important}
#stack{display:flex;flex-direction:column-reverse;gap:2px;min-height:42px}.level{position:relative;height:29px}.frame{position:absolute;height:29px;overflow:hidden;white-space:nowrap;padding:5px 7px;border-radius:3px;text-align:left;background:#e26036;color:#1b100b;border:none}.frame:hover,.frame:focus{filter:brightness(1.2);color:#161616}
footer{margin-top:50px;color:#94918f;font:12px ui-monospace,monospace}p{overflow-wrap:anywhere}

:root{--text:#f3f0e7;--orange:#ff6a2b;--muted:#aaa9a4}
header svg{width:205px;max-width:60vw;height:auto}
.results{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:22px;border-block:1px solid var(--line);margin:28px 0;padding:24px 0}
.results strong{display:block;color:var(--text);font-size:15px;margin-top:8px;font-weight:540;overflow-wrap:anywhere}
article{margin:18px 0;padding:3px 0 3px 16px;border-left:2px solid var(--orange);overflow-wrap:anywhere}
article>code{color:var(--text);font-size:14px}article div{color:var(--muted);font-size:14px}
article p{margin:6px 0;color:var(--text)}article .tested{color:var(--green)}
:focus-visible{outline:2px solid var(--orange);outline-offset:3px}
@media(max-width:850px){.results{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:550px){.results{gap:15px;margin:18px 0;padding:16px 0}.results strong{font-size:14px;margin-top:3px}
nav{gap:6px 16px}.hero p{font-size:14px}section{margin-top:30px}
header{gap:8px;padding-bottom:15px}.results small{font-size:10px}}
@media(max-width:320px){.results{grid-template-columns:1fr}}

## 코드: src/engine.ts (앞 60줄)
import { existsSync, readFileSync, writeFileSync, mkdirSync, statSync } from 'node:fs';
import { join } from 'node:path';
import {
  symbolId,
  type Command,
  type Attempt,
  type Scan,
  type Session,
  type Result,
  type Choice,
  type View,
  type Options,
  type Progress,
  options,
  version,
} from './model.js';
import { atomic, bin, errorText, hash, launchEditor, tools, worker } from './system.js';
import { coverage, integrate, protectedSource } from './languages.js';
import { snapshot, copy } from './checkout.js';
import { Vault, commit, git, safe } from './workspace.js';
import { plan, brief, targets } from './planner.js';
import { recipe } from './recipes.js';
import { question, advise } from './advisor.js';
import { nonce } from './system.js';
import { focusContext, opportunity, priorities } from './insights.js';
import { guide } from './guidance.js';
import { report } from './report.js';

export function best(s: Session) {
  const passing = s.attempts.filter(
    (a) => (!s.comparison || s.comparison.includes(a.id)) && a.result?.status === 'keep' && a.result.timing,
  );
  const ordered = passing.sort((a, b) => b.result!.timing!.low - a.result!.timing!.low);
  const fastest = ordered[0];
  if (!fastest) return;
  // A new toolchain needs a measurable advantage over an in-language fix.
  return (
    ordered.find(
      (a) => a.choice.kind === 'local' && a.result!.timing!.high >= fastest.result!.timing!.low,
    ) ?? fastest
  );
}
function request(s: Session, state: string) {
  return {
    state,
    base: join(state, 'base'),
    argv: s.execution?.argv ?? s.request.argv,
    jsBuild: s.execution?.build,
    jsCheck: s.execution?.typecheck,
    jsImports: s.execution?.imports,
    jsConfig: s.execution?.config,
    jsLinks: s.modules,
    whole: s.request.whole,
    profileCommand: s.request.profileCommand,
    test: s.execution?.test ?? s.request.test,
    workload: s.request.workload,
  };
}
function select(s: Session, id?: string) {
  const a = id ? s.attempts.find((a) => a.id === id) : s.attempts.at(-1);

## SKILL.md: skills/fast-anything
---
name: fast-anything
description: Diagnose slow projects in any language with Fast Anything V3, including Python, Node, Go, Ruby, C++, Java and Rust. Use for profiling, finding a bottleneck or comparing optimization strategies before editing.
---

# Profile an application

Start from the user's real command and project root. Run `fast_inspect` first to find configured workloads, package scripts, workspaces and inferred checks without executing project code. Use `fast_doctor` to investigate missing tools. Call `fast_scan` with arguments, a named workload or a package script and workspace. For example, pass `{"script":"bench","workspace":"apps/report","compact":true}`. With the CLI, run `fast-anything scan --json -- python app.py` or the project's equivalent. Workloads run local code and can affect external services. Use disposable data for jobs that write.

For a fast first look at Python, JavaScript or TypeScript, pass `quick: true` to `fast_scan`. Call `fast_context` with the session and optional `focus`. Separate sampled callers from possible source dependencies. Read `opportunity.evidence`, `suggestion` and `caution` before choosing an experiment. A quick scan omits argument counts and maps only observed files. Use a full scan for stronger evidence about repeated inputs or project-wide dependencies.

If a value in `scan.stdoutChecks` is false, investigate the differing result before choosing a change. Treat an unavailable distinct-input count as unknown. Review `scan.stdoutPolicy` for configured exclusions.

Read `scan.level`. With `replay`, individual calls can be checked. With `profile`, time is attributed to functions but only complete workload behavior is compared. With `workload`, the files are possible edit locations without measured time attribution. For other runtimes use `--whole`, provide deterministic output and select `--focus path/to/source`. A separate profiler may be supplied as `profileCommand`.

Save the returned session ID. Read `outcome` and `actions`. Each action supplies a tool, arguments and an effect. Check that the selected action matches the user's request. Pass its structured arguments instead of interpreting terminal text. CLI `--compact` provides a shorter JSON response. A profiling request ends with findings. Inspect `fast_plan` using this session. A large inclusive time may come from a callee, a database or startup. Compare self time, call counts, distinct arguments and the evidence attached to each issue. If sampling at

## 이슈 (전체 102개, 열린 bug 라벨 0개, 최근 8개)
- [open] 3.0.0: PowerShell profile wrapper still passes unbound parameters, breaking [ValidateSet] (follow-up (댓글 0, 2026-12-13)
- [closed] PowerShell wrapper passes unbound parameters to the original, breaking [ValidateSet] (and other vali (댓글 1, 2026-12-11)
- [closed] Warning: fast-anything.com (with a hyphen) distributes malware posing as fast-anything v0.6.2b (댓글 2, 2026-12-09)
- [closed] Report tables break when a function ID contains a pipe (댓글 0, 2026-12-07)
- [closed] scan: 'port it' ignores self time, and a failing profiled command leaves no profile (댓글 0, 2026-12-07)
- [closed] Python/C# scan aborts with `path segment contains separator ':'` when the project path contains a co (댓글 0, 2026-12-07)
- [closed] Evidence-backed pilots for the remaining excluded targets: native ABI, shell builtins, and build ada (댓글 1, 2026-12-05)
- [closed] --agent codex fails on Codex CLI 0.173: 'codex exec --full-auto' is no longer accepted (댓글 1, 2026-12-05)