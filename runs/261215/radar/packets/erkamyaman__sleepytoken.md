# erkamyaman/sleepytoken
https://github.com/erkamyaman/sleepytoken
설명: Spends your leftover AI tokens while you sleep, turning the ideas in your notes into projects.
유형: 프로젝트 · 언어: Rust · 별 1578 · 라이선스 mit · 파일 64개
보안 스캔: 해당 없음 None ()
사용성 부족 항목: CLAUDE.md/AGENTS.md

## 최상위 구조
.github, .gitignore, CHANGELOG.md, Cargo.lock, Cargo.toml, Formula, LICENSE, README.md, docs, npm, renovate.json, scripts, src, tests

## README (앞 3500자)
<p align="center">
  <img src="docs/assets/logo.png" width="300" alt="The sleepy token: an orange coin asleep in a nightcap">
</p>

<h1 align="center">sleepytoken</h1>

<p align="center"><b>You sleep. Your agents don't.</b><br>
Your AI usage resets at 3am with 40% still unused. sleepytoken spends it. It reads your notes and agent sessions, picks the ideas you never got to, and your coding agents build them overnight. No questions asked.</p>

<p align="center">
  <img src="https://img.shields.io/badge/macOS%20·%20Linux%20·%20Windows-native-2563EB" alt="Native binaries for macOS, Linux and Windows">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-555" alt="MIT license"></a>
  <a href="https://crates.io/crates/sleepytoken"><img src="https://img.shields.io/crates/v/sleepytoken?color=E4703E&label=crates.io" alt="crates.io version"></a>
  <a href="https://www.npmjs.com/package/sleepytoken"><img src="https://img.shields.io/npm/v/sleepytoken?color=E4703E&label=npm" alt="npm version"></a>
  <a href="https://github.com/erkamyaman/sleepytoken"><img src="https://img.shields.io/github/stars/erkamyaman/sleepytoken?style=social" alt="GitHub stars"></a>
</p>

<p align="center">
  <a href="https://trendshift.io/repositories/403871?utm_source=trendshift-badge&amp;utm_medium=badge&amp;utm_campaign=badge-trendshift-403871" target="_blank" rel="noopener noreferrer"><img src="https://trendshift.io/api/badge/trendshift/repositories/403871/daily?language=Rust" alt="erkamyaman%2Fsleepytoken | Trendshift" width="250" height="55"/></a>
</p>

<p align="center"><b><a href="#quick-start">Install</a></b> · <a href="https://github.com/erkamyaman/sleepytoken/releases">Releases</a> · <a href="#works-with">Agents</a> · <a href="#where-the-ideas-come-from">Idea sources</a> · <a href="#safety">Safety</a><br>
Made in Türkiye 🇹🇷 by <a href="https://github.com/erkamyaman">erKam Yaman</a> · <a href="https://github.com/sponsors/erkamyaman">❤️ Sponsor me</a></p>

<p align="center">
  <img src="docs/assets/night.gif" alt="An example night: three agents grill ideas into specs, Codex and Claude hit their limits, their work is saved and another agent takes over, they come back when their windows reset, and the morning report lists three finished tasks." width="820">
  <br>
  <sub>An example night (<code>docs/demo-night</code>), played back with <code>sleepytoken replay</code>.</sub>
</p>

<table>
  <tr>
    <td width="25%" valign="top">
      <b>Mine</b><br>
      Reads your Claude, Codex, Gemini and other agent sessions, your notes, TODO comments and issues, and ranks the ideas you keep coming back to.
    </td>
    <td width="25%" valign="top">
      <b>Pick</b><br>
      An agent reads the ranked ideas and picks tonight's work: unfinished, worth doing, and doable alone in a few hours.
    </td>
    <td width="25%" valign="top">
      <b>Grill</b><br>
      Each idea is grilled one decision at a time, and the agent answers every question itself from your own notes. Answers your notes can't back are marked as guesses. The result is a <code>SPEC.md</code>.
    </td>
    <td width="25%" valign="top">
      <b>Build</b><br>
      Every agent works in parallel. When one hits its limit, the next takes the task over from <code>NOTES.md</code>. When a window resets, that agent comes back.
    </td>
  </tr>
</table>

**Your subscriptions reset whether you used them or not.** Claude Pro and Max, ChatGPT Plus and Pro
(Codex), Gemini, Grok, Cursor and Copilot all give y

## 코드: src/usage.rs (앞 60줄)
use std::collections::HashSet;
use std::path::{Path, PathBuf};
use std::process::Command;
use std::time::Duration;

use chrono::{DateTime, Local, TimeZone};
use serde_json::Value;
use walkdir::WalkDir;

use crate::agents::{Agent, UsageKind};
use crate::limits;
use crate::util;

#[derive(Debug, Clone, Default)]
pub struct Usage {
    pub left_percent: Option<f64>,
    pub resets_at: Option<DateTime<Local>>,
    pub weekly_left_percent: Option<f64>,
    pub blocked_until: Option<DateTime<Local>>,
    pub note: Option<String>,
}

impl Usage {
    pub fn min_left_percent(&self) -> Option<f64> {
        match (self.left_percent, self.weekly_left_percent) {
            (Some(p), Some(w)) => Some(p.min(w)),
            (p, w) => p.or(w),
        }
    }
}

pub fn read(agent: &Agent) -> Usage {
    match agent.usage {
        UsageKind::Codex => codex(agent),
        UsageKind::Claude => claude(agent),
        UsageKind::Agy => agy(agent),
        UsageKind::Gemini => gemini(agent),
        UsageKind::None => Usage::default(),
    }
}

fn newest_files(agent: &Agent, count: usize, days: u32) -> Vec<PathBuf> {
    let mut files: Vec<(std::time::SystemTime, PathBuf)> = Vec::new();
    for dir in &agent.sessions {
        let root = util::expand(&dir.dir);
        for entry in WalkDir::new(&root).max_depth(6).into_iter().flatten() {
            let path = entry.path();
            let ext_ok = path
                .extension()
                .and_then(|e| e.to_str())
                .is_some_and(|e| dir.exts.iter().any(|x| x == e));
            if !ext_ok || !util::modified_within(path, days) {
                continue;
            }
            if let Ok(t) = std::fs::metadata(path).and_then(|m| m.modified()) {
                files.push((t, path.to_path_buf()));
            }
        }
    }
    files.sort_by_key(|f| std::cmp::Reverse(f.0));

## 코드: src/night.rs (앞 60줄)
use std::path::{Path, PathBuf};
use std::sync::Mutex;
use std::time::Duration;

use anyhow::{Result, bail};
use chrono::{DateTime, Local};

use crate::agents::{self, Agent, UsageKind};
use crate::awake::Awake;
use crate::config::Config;
use crate::events::Log;
use crate::ideas::{self, Candidate};
use crate::limits::Matcher;
use crate::prompts;
use crate::report;
use crate::runner::{self, Outcome, TickAction};
use crate::schedule::{self, Schedule};
use crate::sources;
use crate::tasks::{self, Phase, Status, Task};
use crate::ui;
use crate::usage::{self, Usage};
use crate::util;

pub struct Options {
    pub prompt: Option<String>,
    pub schedule: Schedule,
    pub only_agents: Option<Vec<String>>,
    pub reserve_override: Option<f64>,
    pub dry_run: bool,
    pub out: PathBuf,
    pub max_tasks: usize,
    pub first_pick: usize,
    pub picker: Option<String>,
    pub save_at: f64,
}

pub struct AgentState {
    pub agent: Agent,
    pub usage: Usage,
    pub blocked_until: Option<DateTime<Local>>,
    pub runs: u32,
    pub limits: u32,
    pub failures_in_row: u32,
    pub retired: bool,
    pub worked: chrono::Duration,
}

impl AgentState {
    pub(crate) fn record_run(&mut self, elapsed: chrono::Duration) {
        self.runs += 1;
        self.worked += elapsed;
    }
}

struct Shared {
    tasks: Vec<Task>,
    agents: Vec<AgentState>,
    candidates: Vec<Candidate>,
    done_titles: Vec<String>,
    refilling: bool,

## 이슈 (전체 184개, 열린 bug 라벨 0개, 최근 8개)
- [closed] `Please retry after 2026-12-31T19:00:00Z.` makes the agent wait 45 minutes, while `retry at` works (댓글 0, 2026-12-14)
- [closed] Any agent stops for the night when its reply mentions a "usage limit" (댓글 0, 2026-12-14)
- [closed] goose sessions are not read when `XDG_DATA_HOME` is set (댓글 0, 2026-12-14)
- [closed] A Codex prompt is counted again each time the session is compacted (댓글 0, 2026-12-14)
- [open] Any agent stops for the night when its reply mentions a "daily limit" or "monthly limit" (댓글 2, 2026-12-14)
- [open] goose `.jsonl` sessions never get a repository, since their folder is in `working_dir` (댓글 1, 2026-12-14)
- [closed] Prompts from Codex subagent sessions are listed as ideas (댓글 0, 2026-12-14)
- [open] Gemini, Qwen and agy stop for the night when their reply mentions a "quota limit" (댓글 0, 2026-12-14)