# stablyai/orca
https://github.com/stablyai/orca
설명: Orca lets you run a fleet of bots with your own subscription (e.g. Claude Code, Grok, Agy, Codex). Available on desktop, mobile and remote runtime.
유형: Skill · 언어: TypeScript · 별 183058 · 라이선스 mit · 파일 47062개
보안 스캔: SAFE 0 ()
사용성 부족 항목: 이슈 과부하 아님

## 최상위 구조
.claude, .coderabbit.yaml, .gitattributes, .github, .gitignore, .husky, .mcp.json, .oxfmtrc.json, .oxlintrc.json, AGENTS.md, Casks, LICENSE, README.md, cloud, components.json, config, docs, electron.vite.config.ts, examples, mobile, native, opencode.json, orca.yaml, package.json, pnpm-lock.yaml, pnpm-workspace.yaml, resources, skills, src, tests, tsconfig.json

## README (앞 3500자)
<h1 align="center">
  <a href="https://orca.dev"><img src="resources/build/icon.png" alt="Orca" width="64" valign="middle" /></a> Orca
</h1>

<p align="center">
  <a href="https://github.com/stablyai/orca"><img src="https://img.shields.io/github/stars/stablyai/orca?style=flat&amp;label=%E2%98%85&amp;color=08C" alt="GitHub stars" /></a>
  <a href="https://github.com/stablyai/orca/releases"><img src="docs/assets/readme-downloads.svg" alt="Total downloads across all releases" /></a>
  <img src="https://img.shields.io/badge/license-MIT-08C?style=flat" alt="License: MIT" />
  <a href="https://discord.gg/fzjDKHxv8Q"><img src="https://img.shields.io/badge/Discord-5865F2?logo=discord&logoColor=white" alt="Join the Orca Discord" /></a>
  <a href="https://x.com/orca_build"><img src="https://img.shields.io/badge/X-000000?logo=x&logoColor=white" alt="Follow Orca on X" /></a>
  <img src="https://img.shields.io/badge/macOS%20%7C%20Windows%20%7C%20Linux-4493F8?style=flat-square" alt="Supported platforms: macOS, Windows, and Linux" />
</p>

<p align="center">
  <sub><a href="docs/readme/README.zh-CN.md">中文</a> · <a href="docs/readme/README.ja.md">日本語</a> · <a href="docs/readme/README.ko.md">한국어</a> · <a href="docs/readme/README.es.md">Español</a> · <a href="docs/readme/README.fr.md">Français</a> · <a href="docs/readme/README.pt.md">Português</a> · <a href="docs/readme/README.tr.md">Türkçe</a> · <a href="docs/readme/README.ru.md">Русский</a> · <a href="docs/readme/README.uk.md">Українська</a></sub>
</p>

<h2 align="center">Bots inside your agent IDE.</h2>

<p align="center">
  Open source. Bring your own everything: your Claude Code or Codex, your local or remote machines, your tools. Ask from Slack or your phone. When it needs you, it's one tab away.
</p>

<h3 align="center"><a href="https://orca.dev/download"><ins>Download Orca</ins></a> &nbsp;·&nbsp; <a href="https://orca.dev/bots"><ins>Explore bots →</ins></a></h3>

<p align="center">
  <img src="docs/assets/readme-hero.jpg" alt="Orca desktop app with a coordinator agent running worker agents in parallel workspaces, and the Orca mobile app in the corner" width="960" />
</p>

## Features

<table>
<tr>
<td width="50%" valign="middle">

### Orca Bots

Ask a bot in Slack, Linear, or GitHub to fix a bug, and come back to a tested pull request. It runs on your own Claude Code or Codex. Open its work in Orca to review it or step in.

[Overview](https://orca.dev/bots) · [Security](https://orca.dev/docs/bots/security) · [Docs →](https://orca.dev/docs/bots)

</td>
<td width="50%">
  <a href="https://orca.dev/bots"><picture><source srcset="docs/assets/readme-features/bots.webp" type="image/webp"><img src="docs/assets/readme-features/bots.poster.jpg" alt="A bot in Orca that fixed a checkout bug with two workers, linked the pull request, and is waiting on a question under Needs you" width="100%" /></picture></a>
</td>
</tr>
<tr>
<td width="50%" valign="middle">

### Chat or Terminal

Run any agent in Chat UI or as the raw CLI, and move a conversation between the two without losing context.

[Docs →](https://orca.dev/docs/agents/native-chat)

</td>
<td width="50%">
  <a href="https://orca.dev/docs/agents/native-chat"><picture><source srcset="docs/assets/readme-features/chat-or-terminal.webp" type="image/webp"><img src="docs/assets/readme-features/chat-or-terminal.poster.jpg" alt="The same agent conversation in Chat UI and in the terminal, side by side" width="100%" /></picture></a>
</td>
</tr>
<tr>
<td width="50%

## 코드: electron.vite.config.ts (앞 60줄)
import { markdownParserAliases } from './config/build-plugins/markdown-parser-exports'
import { createRequire } from 'node:module'
import { resolve } from 'node:path'
import { defineConfig, type UserConfig } from 'electron-vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'
import { createInheritedOrcaIdentityFirstGuardPlugin } from './config/build-plugins/inherited-orca-identity-banner'
import { createMainCjsEntryShimPlugin } from './config/build-plugins/main-cjs-entry-shim'
import { createMainChunkBudgetGuardPlugin } from './config/build-plugins/main-chunk-budget-guard'
import { createMainChunkGrouping } from './config/build-plugins/main-chunk-groups'
import { createMainEntryPostBanner } from './config/build-plugins/main-entry-post-banner'
import { createDarkBuildMarkerPlugin } from './config/build-plugins/dark-build-marker'
import {
  createSandboxedScriptBundlesPlugin,
  ONE_BYTE_UNMINIFIED_OUTPUT
} from './config/build-plugins/sandboxed-script-bundles'
import { createMainLocaleSubsetPlugin } from './config/build-plugins/main-locale-subset'
import { createMainEnglishSourceGuardPlugin } from './config/build-plugins/main-english-source-guard'
import { createSucraseUnusedTransformersPlugin } from './config/build-plugins/sucrase-unused-transformers'
import { createKatexWoff2OnlyPlugin } from './config/build-plugins/katex-woff2-only'
import { createMinifyLocaleJsonPlugin } from './config/build-plugins/minify-locale-json'
import { createPdfjsViewerAssetsPlugin } from './config/build-plugins/pdfjs-viewer-assets'
import { createInlinedWasmAssetsPlugin } from './config/build-plugins/inlined-wasm-assets'
import { createPierreHighlightsCoreAliasPlugin } from './config/build-plugins/pierre-highlights-core-alias'
import { createPierreDiffsShikiStubPlugin } from './config/build-plugins/pierre-diffs-shiki-stub'
import { createProcessHostDevRebuildPlugin } from './config/build-plugins/process-host-dev-rebuild'
import { createViteCacheRetentionPlugin } from './config/build-plugins/vite-cache-retention'
import { MAIN_BUILD_ENTRY_POINTS } from './config/build-plugins/main-build-entry-points'
import { createPlainNodeEntryGuardPlugin } from './config/build-plugins/plain-node-entry-guard'
import { createDevServeConfig } from './config/build-plugins/dev-serve-config'
import {
  ignoreIneffectiveDynamicImport,
  RENDERER_CHUNK_SIZE_WARNING_LIMIT_KB
} from './config/build-plugins/rollup-warning-filter'
import { reactPluginOptions } from './config/build-plugins/react-compiler'
import { BUNDLED_MAIN_DEPENDENCIES } from './config/build-plugins/bundled-main-dependencies'
import { resolveBuildSourceCommit } from './config/scripts/build-identity/build-source-commit.mjs'

// Official CI alone injects ORCA_BUILD_IDENTITY (stable|rc) and ORCA_POSTHOG_WRITE_KEY secrets; other builds substitute literal null.
// Compile-time substitution gates telemetry at module load without runtime env fallback; declarations live in src/types/build-constants.d.ts.
const orcaBuildIdentity = process.env.ORCA_BUILD_IDENTITY
const ORCA_BUILD_IDENTITY_LITERAL =
  orcaBuildIdentity === 'stable' || orcaBuildIdentity === 'rc'
    ? JSON.stringify(orcaBuildIdentity)
    : 'null'
const orcaPostHogWriteKey = process.env.ORCA_POSTHOG_WRITE_KEY
const ORCA_POSTHOG_WRITE_KEY_LITERAL =
  typeof orcaPostHogWriteKey === 'string' && orcaPostHogWriteKey.length > 0
    ? JSON.stringify(orcaPostHogWriteKey)
    : 'null'
const orcaDiagnosticsTokenUrl = process.env.ORCA_DIAGNOSTICS_TOKEN_URL
const ORCA_DIAGNOSTICS_TOKEN_URL_LITERAL =
  typeof orcaDiagnosticsTokenUrl === 'string' && orcaDiagnosticsTokenUrl.length > 0
    ? JSON.stringify(orcaDiagnosticsTokenUrl)
    : 'null'

const { darkBuildDefines }: { darkBuildDefines: () => Record<string, string> } = createRequire(
  import.meta.url
)('./config/dark-build-switches.cjs')
const DARK_BUILD_DEFINES = darkBuildDefines()

## 코드: mobile/metro.config.js (앞 60줄)
const fs = require('node:fs')
const path = require('node:path')
const { getDefaultConfig } = require('expo/metro-config')

const projectRoot = __dirname
const sharedRoot = path.resolve(projectRoot, '..', 'src', 'shared')
const lowlightAllStub = path.join(
  projectRoot,
  'src',
  'files',
  'session-documents',
  'lowlight-unused-all-stub.js'
)
const zodLocalesStub = path.join(projectRoot, 'scripts', 'zod-locales-en-only-stub.cjs')
const emptyModuleStub = path.join(projectRoot, 'scripts', 'metro-empty-module-stub.cjs')
const {
  ensureCompressedLocaleCatalogsSync
} = require('./scripts/sync-compressed-locale-catalogs.cjs')

ensureCompressedLocaleCatalogsSync()

const UNUSED_REANIMATED_ANIMATION_MODULES = new Set([
  './Bounce',
  './Flip',
  './Lightspeed',
  './Pinwheel',
  './Roll',
  './Rotate',
  './Slide',
  './Stretch',
  './Zoom',
  './CurvedTransition',
  './EntryExitTransition',
  './FadingTransition',
  './JumpingTransition',
  './LinearTransition',
  './SequencedTransition'
])

const config = getDefaultConfig(projectRoot)

// Watch repo root: mobile source-control uses desktop’s pure prompt builders, outside Metro’s default mobile-only scope.
config.watchFolders = Array.from(new Set([...(config.watchFolders ?? []), sharedRoot]))

// RN 0.88 registers assets through the bare `react-native/asset-registry` import, which Metro resolves from
// the asset's own folder. Shared assets live outside mobile/, so fall back to mobile's react-native.
// React Compiler also compiles those shared files, whose `react/compiler-runtime` import must reach mobile's React.
config.resolver.extraNodeModules = {
  ...config.resolver.extraNodeModules,
  react: path.join(projectRoot, 'node_modules', 'react'),
  'react-native': path.join(projectRoot, 'node_modules', 'react-native')
}

const defaultResolveRequest = config.resolver.resolveRequest
const lucideIconsPrefix = 'lucide-react-native/dist/esm/icons/'
const lucideIconsDir = fs.realpathSync(
  path.join(projectRoot, 'node_modules', 'lucide-react-native', 'dist', 'esm', 'icons')
)

config.resolver.resolveRequest = (context, moduleName, platform) => {

## SKILL.md: resources/native-chat-visuals/skills/orca-chat-visuals
---
name: orca-chat-visuals
description: Show a chart, diagram, table, report or mockup inline in this Orca chat as an HTML
  page. Use when a visual would help the user understand your answer. Only available when the
  ORCA_CHAT_SCRATCH_DIR environment variable is set.
user-invocable: false
---

# Inline visuals in an Orca chat

Orca can show an HTML page inside your reply. Use one whenever a visual would make the answer
clearer.

## Writing the page

- Save it in the folder named by `ORCA_CHAT_SCRATCH_DIR` (`printenv ORCA_CHAT_SCRATCH_DIR`; in
  PowerShell `$env:ORCA_CHAT_SCRATCH_DIR`). If it's unset or you can't write there, skip the visual.
  This folder belongs to this chat and is kept as long as the chat. Save files meant for the
  project in the workspace.
- One complete HTML file per visual, directly in that folder, under 512 KB, with a new file name
  each time (e.g. `latency-by-region-7c1e.html`): letters, digits, `.`, `_`, `-`, ending in `.html`.
- Inline your styles, scripts and data. Libraries and fonts may load only from cdn.jsdelivr.net,
  unpkg.com, cdnjs.cloudflare.com, esm.sh, fonts.googleapis.com and fonts.gstatic.com. The page
  can't make network requests.
- For screenshots and other images, name the file by path and Orca fills in the bytes when it shows
  the page: `<img src="shot.png">`, `background: url('shots/bg.jpg')`. Relative paths resolve in the
  `ORCA_CHAT_SCRATCH_DIR` folder; absolute paths, `file://` URLs and `C:\...` paths work too. In a
  `<script>`, only `file://` URLs are filled in (`'file:///abs/path/shot.png'`). Never base64-encode
  an image yourself. PNG, JPEG, GIF, WebP, AVIF, BMP and SVG, up to 8 MB each, 16 MB and 32 images
  per page on top of the 512 KB page limit. Pages that reference local images cannot load external
  CDN libraries, fonts, or custom scripts (use HTML and CSS for collages, tables, layouts, and
  `<details>` toggles; pages that need CDN libraries like Mermaid or Chart.js must not reference
  local images). Images are read each time the page is shown, and a shared copy of the page includes
  only images in that folder, so copy screenshots into the `ORCA_CHAT_SCRATCH_DIR` folder under new
  names first; a missing image shows as a placeholder.
- `<audio>` and `<video>` elements can't load media here, even from `data:` URLs. To share a
  recording, save it as its own file in the `ORCA_CHAT_SCRATCH_DIR` folder (in the workspace only
  if the user wants it in the project) and give its path in your r

## 이슈 (전체 20645개, 열린 bug 라벨 1078개, 최근 8개)
- [open] [Bug]: Closing a terminal on Linux SIGKILLs bash, so shell history is never saved (댓글 0, 2026-12-15)
- [open] [Bug]: Go to Symbol omits C# indexers and operator overloads (댓글 0, 2026-12-15)
- [open] [Bug]: Terminal resume guard misses common process wrappers and taskset -c options (댓글 0, 2026-12-15)
- [open] [Bug]: PR files diff layout switcher is an unnamed radio group (댓글 0, 2026-12-15)
- [open] [Bug]: Terminal does not link relative paths whose first folder contains a space (댓글 0, 2026-12-15)
- [open] [Feature]: Offer browser sign-in when adding a Codex account on a paired Orca server (댓글 0, 2026-12-15)
- [open] [Feature]: (댓글 0, 2026-12-15)
- [open] [Bug]: Worktree removal preflight corrupts git status --porcelain -z rename and copy records when sh (댓글 0, 2026-12-15)