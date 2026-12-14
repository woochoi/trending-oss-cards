# clipy-recorder/clipy
https://github.com/clipy-recorder/clipy
설명: Open-source, AI-native screen recorder. Record your screen and talk; AI agents like Claude Code, Codex and Cursor get the transcript, key moments and screenshots.
유형: Skill · 언어: Rust · 별 2741 · 라이선스 apache-2.0 · 파일 669개
보안 스캔: CAUTION 14 (Excessive Agency×2, Privilege Escalation×1)
사용성 부족 항목: CLAUDE.md/AGENTS.md

## 최상위 구조
.claude-plugin, .devcontainer, .github, .gitignore, CODE_OF_CONDUCT.md, CONTRIBUTING.md, LICENSE, NOTICE, README.md, SECURITY.md, desktop, docs, examples, package.json, packages, plugins, pnpm-lock.yaml, pnpm-workspace.yaml, scripts

## README (앞 3500자)
<p align="center">
	<img width="150" height="150" src=".github/assets/clipy-logo.png" alt="Clipy logo">
</p>

<h1 align="center">Clipy</h1>

<p align="center">
	The open-source, AI-native screen recorder. Let any AI agent, from ChatGPT and Claude to Claude Code, Codex and Cursor, watch any video and see your screen.
</p>

<p align="center">
	<a href="#give-your-ai-agent-eyes-in-30-seconds">Quick start</a>
	 |
	<a href="https://clipy.online/docs/clipy-local">Clipy Local docs</a>
	 |
	<a href="https://arecformat.org/spec">AREC format</a>
	 |
	<a href="https://github.com/clipy-recorder/clipy/discussions">Discussions</a>
	 |
	<a href="CONTRIBUTING.md">Contribute</a>
	 |
	<a href="https://clipy.online">Website</a>
</p>

<p align="center">
	<a href="https://www.npmjs.com/package/@clipy/cli"><img src="https://img.shields.io/npm/v/@clipy/cli?label=%40clipy%2Fcli" alt="npm"></a>
	<a href="LICENSE"><img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="License: Apache-2.0"></a>
	<a href="https://github.com/clipy-recorder/clipy/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22"><img src="https://img.shields.io/github/issues/clipy-recorder/clipy/good%20first%20issue?label=good%20first%20issues&color=7057ff" alt="Good first issues"></a>
	<a href="https://github.com/clipy-recorder/clipy/discussions"><img src="https://img.shields.io/github/discussions/clipy-recorder/clipy?label=discussions" alt="Discussions"></a>
</p>

<p align="center">
    <a href="https://x.com/clipyhq">X</a>
    |
    <a href="https://www.linkedin.com/company/clipyonline/">LinkedIn</a>
    |
    <a href="https://www.producthunt.com/products/clipy-2">Product Hunt</a>
    |
    <a href="https://www.facebook.com/people/Clipy/61571411081419/">Facebook</a>
    |
    <a href="https://apps.apple.com/app/clipy-screen-recorder/id6836756677">iPhone & iPad</a>
    |
    <a href="https://play.google.com/store/apps/details?id=online.clipy.android">Android</a>
</p>

<p align="center">
	<a href="https://chromewebstore.google.com/detail/clipy-screen-recorder-for/kpoeghpnpjdaglohmnemgkljahinendl"><img src=".github/assets/add-to-chrome.svg" width="400" alt="Add Clipy to Chrome, free to start"></a>
</p>

<p align="center">
	<b>Highly recommended: start with the Chrome extension.</b><br>
	It is the quickest way to get a feel for Clipy. Record a bug, share the link, and see how your team and your AI agent act on it. Free to start.
</p>

## Table of contents

- [Give your AI agent eyes in 30 seconds](#give-your-ai-agent-eyes-in-30-seconds)
- [How it works](#how-it-works)
- [What Clipy is](#what-clipy-is)
- [Watch: Clipy open source in 90 seconds](#watch-clipy-open-source-in-90-seconds)
- [Why Clipy](#why-clipy)
- [Screenshots](#screenshots)
- [Get Clipy](#get-clipy)
- [Record with the Clipy app](#record-with-the-clipy-app)
- [Try Clipy and help shape it](#try-clipy-and-help-shape-it)
- [Self-hosting](#self-hosting)
  - [Troubleshooting](#troubleshooting)
  - [Deployment options](#deployment-options)
  - [Build the desktop app](#build-the-desktop-app)
- [Drive it from an agent](#drive-it-from-an-agent)
- [Try the moment planner](#try-the-moment-planner)
- [What is in this repository](#what-is-in-this-repository)
- [Where your data goes](#where-your-data-goes)
- [FAQ](#faq)
- [Contribute](#contribute)
- [License](#license)

## Give your AI agent eyes in 30 seconds

In Claude Code:

```text
/plugin marketplace add clipy-recorder/clipy
/plugin install watch@clipy
```

Then hand it

## 코드: desktop/tailwind.config.js (앞 60줄)
/** @type {import('tailwindcss').Config} */
// Mirrors Clipy's "Flash" design system.
// Keep semantic token names aligned with the web app so a designer reviewing
// either side reads the same vocabulary (ink/flash/stone/spark/link).
// A recorder sheet colour: RGB channels from `--rc-<name>`, times an optional
// `--rc-<name>-a` alpha. The channels keep opacity modifiers working
// (`bg-surface/60`); the alpha lets glass make a token see-through (rows on
// frosted glass) without touching any component.
const sheet = (name) => `rgb(var(--rc-${name}) / calc(<alpha-value> * var(--rc-${name}-a, 1)))`;

export default {
  content: [
    "./index.html",
    "./src/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {
      fontFamily: {
        // Gabarito is the single brand face (display + UI, design-system
        // §4). Preflight applies this to <html>, so every view inherits.
        sans: [
          '"Gabarito Variable"',
          "ui-sans-serif",
          "system-ui",
          "-apple-system",
          "sans-serif",
        ],
      },
      colors: {
        flash: {
          50: "#FFF1EC",
          400: "#FF7352",
          500: "#FF4D29",
          600: "#E63C1C",
        },
        spark: {
          50: "#FFF6E0",
          400: "#FFC44D",
          500: "#FFB020",
        },
        link: {
          500: "#00C2FF",
        },
        ink: {
          600: "#363D4E",
          700: "#252B3A",
          800: "#1A1F2D",
          900: "#11151F",
          950: "#0A0D16",
        },
        stone: {
          100: "#EEF0F5",
          300: "#C3C8D4",
          400: "#9CA3B5",
          500: "#7B8192",
        },
        // Recorder sheet (Loom-shaped panel). Mirrors the web app's light
        // tokens in styles/globals.css. Each one is a CSS variable, set in
        // src/styles.css, so the popover can change look per recording mode:
        // light for Cloud, dark for Local AI (`data-recorder-look`). Every

## 코드: desktop/vite.config.ts (앞 60줄)
import { readdirSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { defineConfig, type Plugin } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "tailwindcss";
import autoprefixer from "autoprefixer";
import tailwindConfig from "./tailwind.config.js";

const root = dirname(fileURLToPath(import.meta.url));
const src = join(root, "src");

/**
 * Two editions build from this one source:
 *
 * - the official app, `vite build` (any mode but `oss`);
 * - the local edition, `vite build --mode oss`: no Clipy account, no upload,
 *   no updater, Local recording only.
 *
 * The edition reaches the code as literal constants (`src/lib/edition.ts`),
 * so every edition branch folds away at build time and the official bundle
 * is byte for byte what it was before the local edition existed.
 */
const LOCAL_MODE = "oss";

/** Local edition stubs live here. The official build never imports them. */
const LOCAL_DIR = "edition-local";

/**
 * Cloud-only modules the local edition replaces with a small stub, keyed by
 * path under `src/`. The stubs keep the same exports (their types are checked
 * against the real files), so shared code needs no import changes, and the
 * real files can stay out of the open-source export. NativeStudio and the
 * Studio helpers are why the local build never reaches the monorepo's
 * `lib/animation-editor`.
 */
const LOCAL_STUBS: Record<string, string> = {
  "routes/Login.tsx": "Login.tsx",
  "routes/ShareLink.tsx": "ShareLink.tsx",
  "routes/ProGateCard.tsx": "ProGateCard.tsx",
  "routes/NativeStudio.tsx": "NativeStudio.tsx",
  "components/UpgradePrompt.tsx": "UpgradePrompt.tsx",
  "lib/studioScreenCharmUi.ts": "studioScreenCharmUi.ts",
};

const stubTargets = new Map(
  Object.entries(LOCAL_STUBS).map(([from, to]) => [
    resolve(src, from),
    resolve(src, LOCAL_DIR, to),
  ]),
);

/**
 * `resolve.alias` keyed by resolved file rather than by import specifier, so
 * `./routes/Login`, `./Login` and `../routes/Login` all land on the stub.
 */
function localEditionStubs(): Plugin {
  return {
    name: "clipy-local-edition-stubs",
    enforce: "pre",

## SKILL.md: plugins/record/skills/record
---
name: record
description: Record the user's screen with Clipy so they can show you something instead of typing it, then read the recording and act on it. Use when the user runs /record, says "let me show you", "record my screen", "I'll record it", or shares the path to a recording.arec file.
argument-hint: "[what to do with the recording] | stop | cancel | <path to recording.arec>"
tags: [screen-recording, record, video, transcript, arec, claude-code]
allowed-tools: Read
---

# Record the screen

The user wants to show you something on their screen. You start a Clipy
recording, they talk you through it, they tell you when they are done, and you
read the recording and act on it.

Their input: `$ARGUMENTS`

Read it like this:

- `stop` or `done`: the user is finished. Go to step 4.
- `cancel`: discard the recording. Run `clipy session abort`, say it was
  discarded, and stop.
- A path ending in `.arec`: the user already made a recording. Read that file
  and go to step 5.
- Anything else, or nothing: what the user wants done with the recording
  (for example "fix the bug I'm about to show you"). Keep it for step 6 and
  start at step 1.

If you picked this skill up on your own, take the same from the user's latest
message.

## 1. This works on a Mac or a Windows PC

Recording runs through the Clipy desktop app on macOS and Windows. On Linux,
tell the user `/record` needs the Mac or Windows app for now, that they can
share a video file or a link with `/watch` instead, and stop.

## 2. Find the CLI

Run `command -v clipy`. If it prints a path, run `clipy --version`. Use `clipy`
in the commands below when the version is 0.20.0 or later. Otherwise, or when
`command -v` prints nothing, use `npx -y @clipy/cli@0.24.0` in place of
`clipy` (it needs Node.js 18.17 or later). Do not install anything globally
without asking.

## 3. Start the recording

```bash
clipy session start --local --source mac-screen --mic --max 600 --title "<a short title for what the user is showing>" --json
```

On a Mac with more than one screen, record the screen Claude Code is on, not
the primary one: run `lsappinfo find bundleid=$__CFBundleIdentifier` (it prints
the app running Claude Code, as `ASN:…-"Claude":`) and
`clipy sources --local --source mac-screen --json` (the same app the recording uses),
take that app's largest window, find the display that holds its centre, and add
`--display <that display's id>` to the command. With one screen, or when it is
not clear, leave `--display` 

## 이슈 (전체 316개, 열린 bug 라벨 21개, 최근 8개)
- [open] [M09] mergeChunkTokens retains tokens outside extracted audio bounds (댓글 1, 2026-12-12)
- [open] [M09] boundInteractions drops key edges when auto-repeat overlaps a Control hold (댓글 1, 2026-12-12)
- [open] Add Nix development shells for Clipy Local (댓글 1, 2026-12-11)
- [open] bug(clipy-local-stt): process_alive(0) calls libc::kill(0, 0) on Unix and always returns true (댓글 0, 2026-12-11)
- [open] bug(clipy-local-stt): trim_whole_piece collapses all-quiet chunks to zero-length, causing merge_piec (댓글 0, 2026-12-11)
- [open] headless `record --local --url` fails with "ffmpeg could not convert …webm to MP4" — the .webm is ne (댓글 0, 2026-12-07)
- [closed] [M09] Holding Space repeatedly toggles playback in the local recording viewer (댓글 0, 2026-12-05)
- [closed] Clipboard editor discards an unsaved draft when Escape dismisses input-method composition (댓글 0, 2026-12-03)