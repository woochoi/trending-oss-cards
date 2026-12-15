# heygen-com/hyperframes
https://github.com/heygen-com/hyperframes
설명: Open-source AI video editor: edit your own footage, or create and remake any video with Claude Code, Codex or the free Studio app. Write HTML, render MP4. By HeyGen.
유형: Skill · 언어: TypeScript · 별 104331 · 라이선스 apache-2.0 · 파일 11857개
보안 스캔: DO_NOT_INSTALL 58 (MCP Rug Pull×6, analysis-evasion×4, MCP Least Privilege×1)
사용성 부족 항목: 

## 최상위 구조
.agents, .claude, .claude-plugin, .codex-plugin, .cursor-plugin, .editorconfig, .env.example, .fallowrc.jsonc, .gitattributes, .github, .gitignore, .oxfmtrc.json, .oxlintrc.json, .prettierignore, ADOPTERS.md, AGENTS.md, CLAUDE.md, CODE_OF_CONDUCT.md, CONTRIBUTING.md, CREDITS.md, DESIGN.md, DOCS_GUIDELINES.md, Dockerfile.test, Dockerfile.test.dockerignore, LICENSE, README.md, SECURITY.md, TRIAGE.md, assets, bun.lock, commitlint.config.js, context7.json, docs, examples, gemini-extension.json, knip.config.ts, lefthook.yml, package.json, packages, plans

## README (앞 3500자)
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/logo/dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/logo/light.svg">
    <img alt="HyperFrames" src="docs/logo/light.svg" width="300">
  </picture>
</p>

<p align="center">
  <a href="https://skills.sh/heygen-com/hyperframes"><img src="https://img.shields.io/endpoint?style=flat&url=https%3A%2F%2Fskills.sh%2Fapi%2Fbadge%2Fheygen-com%2Fhyperframes" alt="Skills downloads"></a>
  <a href="https://www.star-history.com/heygen-com/hyperframes"><picture><source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/badge?repo=heygen-com/hyperframes&type=rank&theme=dark"><img alt="GitHub top repository global rank" src="https://api.star-history.com/badge?repo=heygen-com/hyperframes&type=rank" height="36"></picture></a>
  <a href="https://www.npmjs.com/package/hyperframes"><img src="https://img.shields.io/npm/v/hyperframes.svg?style=flat" alt="npm version"></a>
  <a href="https://www.npmjs.com/package/hyperframes"><img src="https://img.shields.io/npm/dm/hyperframes.svg?style=flat" alt="npm downloads"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-Apache%202.0-blue.svg" alt="License"></a>
  <a href="https://nodejs.org"><img src="https://img.shields.io/badge/node-%3E%3D22.19-brightgreen" alt="Node.js"></a>
  <a href="https://discord.gg/fzbdWyjphr"><img src="https://img.shields.io/badge/Discord-Join-5865F2?logo=discord&logoColor=white" alt="Discord"></a>
</p>

<p align="center"><b>The open-source AI video editor: create, edit, remake.</b></p>

<p align="center">Write HTML. Render video. Built for agents.</p>

<p align="center">
  <a href="https://hyperframes.studio/agent?src=github-readme-top&utm_source=github&utm_medium=readme&utm_content=top"><img src="docs/readme/try-in-browser.svg" height="56" alt="Try it free in your browser"></a>&nbsp;&nbsp;
  <a href="https://hyperframes.studio/studio/download?src=github-readme-download-top&utm_source=github&utm_medium=readme&utm_content=download-top"><img src="docs/readme/download-app.svg" height="56" alt="Download for Mac, Windows and Linux"></a>
</p>

<p align="center">
  <a href="https://hyperframes.heygen.com/quickstart?utm_source=github&utm_medium=readme">Quickstart</a> ·
  <a href="https://hyperframes.heygen.com/examples?utm_source=github&utm_medium=readme">Showcase</a> ·
  <a href="https://hyperframes.heygen.com/catalog/blocks/data-chart?utm_source=github&utm_medium=readme">Catalog</a> ·
  <a href="https://hyperframes.heygen.com/introduction?utm_source=github&utm_medium=readme">Docs</a> ·
  <a href="https://discord.gg/fzbdWyjphr">Discord</a> ·
  <a href="https://x.com/HyperFrames_">X</a> ·
  <a href="https://www.youtube.com/@HyperFrames_Official">YouTube</a>
</p>

<p align="center"><a href="https://static.heygen.ai/hyperframes-oss/site/studio-launch-nib-sf-audio.mp4"><picture><source type="image/avif" srcset="https://static.heygen.ai/hyperframes-oss/readme/2026-11/hero-studio-intro-26s-v3.avif"><img src="https://static.heygen.ai/hyperframes-oss/readme/2026-11/hero-studio-intro-v1.webp" width="800" alt="HyperFrames Studio, the AI video editor: ask for a launch video, get an editable project, then mark one word and the agent changes just that"></picture></a></p>

HyperFrames is HeyGen's AI video editor for people and agents. Describe a video, bring your own footage, or remake a video you love, and get a real project you can change down to the

## 코드: knip.config.ts (앞 60줄)
import type { KnipConfig } from "knip";

const config: KnipConfig = {
  workspaces: {
    "packages/cli": {
      entry: ["src/cli.ts", "src/api.ts"],
    },
    "packages/core": {
      entry: ["src/index.ts", "src/lint/index.ts", "src/compiler/index.ts"],
    },
    "packages/engine": {
      entry: ["src/index.ts"],
    },
    "packages/producer": {
      entry: ["src/index.ts", "src/server.ts"],
    },
    "packages/studio": {
      entry: ["src/index.ts", "src/styles/tailwind-preset.ts"],
    },
  },
};

export default config;


## 코드: commitlint.config.js (앞 60줄)
export default {
  extends: ["@commitlint/config-conventional"],
};


## SKILL.md: .agents/skills/captions-overlay
---
name: captions-overlay
description: Overlay doctrine for captions in HyperFrames videos — the caption MODEL (drop / rail / embed) and the rule that captions are an OVERLAY composited on top of the film, never a reserved bottom band you shift content up to avoid. Load when adding captions/subtitles to a talking-head or launch video, when deciding whether a phrase should be dropped, ride the verbatim rail, or be promoted to a scarce embedded climax, when laying out a composition that will carry captions (do NOT reserve a keep-out band), or when centering a composition on the true frame center under captions. Applies ON TOP of the `/hyperframes` skill's references/captions.md.
metadata:
  internal: true
---

# Captions Overlay Doctrine

> **Overlay doctrine — supplements the upstream `/hyperframes` skill's `references/captions.md`. Applies ON TOP of it; do not expect it folded into the upstream skill.**

Two ideas combine here. First, the **caption model** — every spoken phrase is `drop`,
`rail`, or `embed`, and embed is the scarce earned peak, not the default. Second, the
**overlay law** — a caption line is composited ON TOP of the film as an overlay; it is
NOT a reserved zone, so you never shift content up or leave a dead band to "make room"
for it. The two reinforce each other: because captions ride as an overlay (the verbatim
rail in front, the occasional embed behind the subject), the composition keeps its full
frame and centers on the true vertical center.

## The caption model — drop / rail / embed

Every spoken phrase is one of three things:

|           | What                                             | How it's shown                                                                                                                                                    |
| --------- | ------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **drop**  | filler — um/uh, stutters, self-corrections       | not shown                                                                                                                                                         |
| **rail**  | the default — ordinary spoken content (verbatim) | clean lower-third subtitle, **in front**, readable. A punch word can get an inline `emphasis` highlight (accent colour / active-word pop) — it stays on the rail. |
| **em

## 이슈 (전체 836개, 열린 bug 라벨 56개, 최근 8개)
- [open] design(engine): stop-aware ffprobe cancellation across render pipeline (댓글 0, 2026-12-14)
- [closed] cloudrun deploy: Cloud Build image build fails with "unsupported TARGETARCH ''" (classic docker buil (댓글 0, 2026-12-14)
- [open] Claude Code plugin cache grows to 11+ GB because marketplace source "./" copies the entire monorepo  (댓글 3, 2026-12-14)
- [closed] Remote video download refuses a full 200 response that carries `Content-Range: bytes 0-0/N` (sent by (댓글 1, 2026-12-14)
- [open] A 4K chunk fails when its memory retry is stopped again (댓글 1, 2026-12-14)
- [open] Safari: a trimmed WebM clip freezes playback for 5 s and misses its slot (댓글 1, 2026-12-14)
- [closed] cli: misleading whisper-cpp install hint in doctor and ensureWhisper on Linux (댓글 0, 2026-12-12)
- [open] Timeline: an end trim can't reach its source's end when a snap target is within 8 px short of it (댓글 0, 2026-12-12)