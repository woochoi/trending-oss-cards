# nexu-io/opengame
https://github.com/nexu-io/opengame
설명: The Super Game Agent — ship your first $100K game with AI. Unity & Unreal for 20+ coding agents (Claude Code, Codex, DeepSeek) with 100+ viral games to remix. Publish 3D & mini-games to TapTap, WeChat
유형: Skill · 언어: TypeScript · 별 6859 · 라이선스 apache-2.0 · 파일 21443개
보안 스캔: SAFE 9 (Data Exfiltration×8)
사용성 부족 항목: 

## 최상위 구조
.agents, .codex-plugin, .dockerignore, .env.development, .gitattributes, .github, .gitignore, .lfsconfig, .mcp.json, AGENTS.md, CHANGELOG.md, CLAUDE.md, CONTRIBUTING.md, CONTRIBUTING.zh-CN.md, LICENSE, README.REVERSE-ENGINEERING.md, README.ja.md, README.md, README.zh-CN.md, browser.ts, catalog-service.ts, deploy, design-projects.ts, desktop, docs, docs-site, editor-runtime.ts, editor-server.ts, eslint.config.mjs, examples, game-projects.ts, gateway, hyperframes.ts, inline-video.ts, install.md, install.sh, integrations, kernel-dispatcher.ts, library, marketplace.example.json

## README (앞 3500자)
<p align="center"><img src="docs/readme/openmotion-logo.svg" width="420" alt="OpenMotion"></p>

<p align="center"><strong>Reverse engineering for any video</strong></p>

<p align="center">
  <a href="docs/readme/media/presenter-caption-remake.mp4"><picture>
    <source type="image/webp" srcset="docs/readme/capcut-claude-motion-cover.webp">
    <source media="(max-width: 600px)" srcset="https://releases.open-design.ai/open-motion/media/sha256/730e1d6235820d39ba8adde42810d1165377992136a3b20290ad5d504abb527b.jpg">
    <img src="https://releases.open-design.ai/open-motion/media/sha256/730e1d6235820d39ba8adde42810d1165377992136a3b20290ad5d504abb527b.jpg" width="100%" alt="Dan Martell’s original beside an OpenMotion remake with Riya. A handwritten keyword sits between two lines of bold captions, with the editable Studio timeline below.">
  </picture></a>
</p>

<p align="center">
  <a href="https://github.com/nexu-io/html-anything"><img src="docs/readme/badges/stars.svg" alt="GitHub Stars · 9.5k (2026-11-09)"></a>
  <a href="package.json"><img src="docs/readme/badges/node.svg" alt="Node.js 22.18+"></a>
  <a href="LICENSE"><img src="docs/readme/badges/license.svg" alt="Apache 2.0 license"></a>
  <a href="https://github.com/nexu-io/open-design"><img src="docs/readme/badges/built-by-opendesign.svg" alt="Built by OpenDesign"></a>
</p>

<p align="center">
  <a href="https://open-design.ai/motion/?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=openmotion&amp;utm_content=readme_en"><img src="docs/readme/badges/website.svg" alt="OpenMotion website" /></a>
  <a href="https://go.open-design.ai/?utm_source=github&amp;utm_medium=referral&amp;utm_campaign=openmotion&amp;utm_content=readme_en"><img src="docs/readme/badges/opendesign-go.svg" alt="OpenDesign Go model subscriptions" /></a>
  <a href="https://discord.gg/mHAjSMV6gz"><img src="docs/readme/badges/discord.svg" alt="Join the OpenDesign Discord" /></a>
  <a href="https://x.com/OpenDesignHQ"><img src="docs/readme/badges/x-opendesignhq.svg" alt="OpenDesign on X (@OpenDesignHQ)" /></a>
  <a href="https://x.com/OpenDesignDevs"><img src="docs/readme/badges/x-opendesigndevs.svg" alt="OpenDesign Developers on X (@OpenDesignDevs)" /></a>
  <a href="https://www.youtube.com/channel/UChtshixMhvtgBWzoD9R_Qfg"><img src="docs/readme/badges/youtube.svg" alt="OpenDesign on YouTube" /></a>
</p>

<p align="center"><a href="#agent-wall">Agents</a> · <a href="#showcase">Use cases &amp; remakes</a> · <a href="#features">Why OpenMotion</a> · <a href="#technical-guide">Setup & architecture</a> · <a href="#community">Community</a></p>

<div align="center">

**English** · [简体中文](docs/README.zh-CN.md) · [日本語](docs/README.ja.md)

</div>

# OpenMotion

OpenMotion is a **full-stack agentic video** studio and an **open-source alternative to Claude Motion and CapCut**. Upload a reference video or paste a social video link to **recreate it with your own footage, logo and copy**.

- 🎬 **Full-stack video recreation.** Code video with HTML. Your agent breaks down the reference, rebuilds its shots and transitions, and generates missing assets. Edit the timing in Studio and render an MP4 from the same project.
- 🔑 **BYOA — Bring Your Own Agent. BYOK — Bring Your Own Keys.** OpenMotion is free and open source. Recreate videos in [your local agent](#agent-wall) and use your own API keys at every layer.
- 🧩 OpenMotion introduces **Motion.md**, a Markdown format for shot order, timing and transitions. Use it to share how a brand

## 코드: game-projects.ts (앞 60줄)
/** Shared local Game Studio service. HTTP and MCP operate on the same projects. */
import { syncPrismGameTemplates } from './shared/prism-game-templates.ts';
import { randomUUID, createHash } from 'node:crypto';
import { mkdir, readdir, readFile, writeFile, rename, rm, lstat, realpath, copyFile, access, rmdir } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { createRequire } from 'node:module';
import vm from 'node:vm';
// Vendored so packaged builds, which ship without node_modules, can still parse game logic.
import { parse as parseModule } from './shared/vendor/acorn.mjs';
import { createServer, type IncomingMessage, type ServerResponse, type Server } from 'node:http';
import { tmpdir } from 'node:os';
import { mkdtemp } from 'node:fs/promises';
import { browserExecutable, browserAutomation, requireLinuxChromiumSandbox } from './browser.ts';
import type { Page, Browser, ElementHandle, KeyInput } from 'puppeteer-core';
import { assetHttp } from './gateway/asset-http.ts';
import { AssetLibrary } from './gateway/asset-library.ts';
import { gameCommunityHttp, isCommunityFeedUnavailable, loadCommunityFeed } from './gateway/game-community.ts';
import { buildMediaSettingsHandoff } from './gateway/media-use.ts';
import {
  collectGameAssetManifestFromDir,
  type GameAssetManifest,
  type GameAssetManifestSummary,
  type WorkspaceAssetMetaLookup,
} from './gateway/publish-asset-refs.ts';
import { buildPublishBundle } from './gateway/web-publish-bundle.ts';
import type { GamePublishBundleMode } from './gateway/game-publish-bundler.ts';
import { getGameMechanic, verifyGameMechanic } from './gateway/game-mechanics.ts';
import type { MechanicVerifyInput } from './shared/game-mechanic-contract.ts';
import { loadGameRemixPreload } from './gateway/game-remix-preload.ts';
import { buildChannelExportPackage, GAME_CHANNEL_EXPORT_FORMATS, type ChannelExportOptions, type ChannelExportPackage, type GameChannelExportFormat } from './gateway/playable-exporter.ts';
import { readCachedWebPublishShareStats } from './gateway/web-publish.ts';
import { WorkspaceStore } from './workspace.ts';
import { ensureRuntime, execute, pluginRoot, HYPERFRAMES_VERSION } from './hyperframes.ts';
import { verificationBinaries } from './scripts/verify-export.ts';
import type { Duplex } from 'node:stream';
import { injectAudioGuardHtml, injectGameAudioBridgeHtml, injectPreviewBridgeHtml, injectViewportGuardHtml, isValidPreviewBridgeToken } from './shared/preview-bridge.ts';
import { lintGameAds } from './shared/game-sdk/lint.ts';
import {
  inspectOpenPaaSPortGraph,
  isModuleScriptForPath,
  OPENPAAS_ADS_CONFIG_FILE,
  OPENPAAS_BRIDGE_SCRIPT_FILE,
  OPENPAAS_IGNORED_ENTRY_RE,
  OPENPAAS_PORT_PREFIX_RE,
  openPaaSAdUnitsValidationError,
  PLAYGAMA_MAX_ARCHIVE_MB,
  resolvePortRequire,
} from './shared/game-sdk/index.ts';
import { injectGameAdsMockHtml } from './shared/game-sdk/preview-mock-script.ts';
import { normalizeGameAdsManifest, readGameAdsManifest } from './shared/game-sdk/schema.ts';
import type { GameAdsManifest } from './packages/opengame-sdk/src/modules/ads/types.ts';
import { attachmentDisposition } from './shared/http-header.ts';
import { HostedGameTemplates, type HostedTemplateLoadStatus } from './shared/hosted-game-templates.ts';
import { lfsPointer } from './shared/repository-template-catalog.ts';
import { zip } from './scripts/zip.mjs';
import { auditOriginalRemake, renderAuditMarkdown } from './scripts/audit-original-remake.mjs';
import { escapeHtml } from './shared/scenario-content.ts';
import { assetVersion } from './shared/asset-library.ts';
import {

## 코드: design-projects.ts (앞 60줄)
/**
 * Shared domain service and HTTP adapter for OpenMotion Design Studio.
 * Both public MCP tools (openmotion_design_*) and Studio HTTP endpoints call this service.
 * OpenMotion runs no design agent: external Agents create and edit HTML projects through
 * this service while Studio previews, annotates, versions, exports and hands off briefs.
 */
import { createHash, randomUUID } from 'node:crypto';
import { execFile, spawn } from 'node:child_process';
import { existsSync } from 'node:fs';
import { copyFile, mkdir, open, readdir, readFile, realpath, rename, rm, stat, writeFile } from 'node:fs/promises';
import http, { type IncomingMessage, type ServerResponse } from 'node:http';
import path from 'node:path';
import { constants } from 'node:fs';
import { promisify } from 'node:util';
import type { Browser, Page } from 'puppeteer-core';
import { atomicJson, jsonFile } from './phase1-versions.ts';
import { withProcessLock } from './shared/process-lock.ts';
import { readProjectZip } from './shared/project-zip.ts';
import { attachmentDisposition } from './shared/http-header.ts';
import { zip } from './scripts/zip.mjs';
import { browserExecutable, requireLinuxChromiumSandbox } from './browser.ts';
import { validateReviewAnnotation } from './shared/review-comments.ts';
import { injectPreviewBridgeHtml, isValidPreviewBridgeToken } from './shared/preview-bridge.ts';
import { DESIGN_DECK_INACTIVE_ATTRIBUTE, DESIGN_DECK_ISOLATION_CSS, DESIGN_DECK_SLIDE_SELECTOR } from './shared/design-deck-bridge.ts';
import { designCatalog } from './shared/design-catalog.ts';
import { designSkillCoverSvg } from './shared/design-skill-cover.ts';
import {
  analyzeChangePreservation,
  PRESERVATION_SOURCE_FILE_RE,
  type PreservationFileSnapshot,
  type PreservationWarning,
} from './shared/change-preservation.ts';
import {
  auditDesignSystem,
  extractCssCustomProperties,
  injectTokensStylesheetLink,
  tokensCssHrefForEntry,
  type DesignSystemAuditInput,
  type DesignSystemAuditResult,
  type DesignSystemHardDiagnostic,
  type DesignSystemHardDiagnosticCode,
  type DesignSystemSoftWarning,
  type DesignSystemSoftWarningItem,
} from './shared/design-system-audit.ts';
import { DesignDeployService, designDeployFor } from './gateway/design-deploy.ts';
import { requireLocalPublishApproval, requireLocalPublishIdentity } from './gateway/publish-approval.ts';
import { buildMediaSettingsHandoff } from './gateway/media-use.ts';
import {
  designEditorHref, designExportFormats, designRoutes, designScenarios, findDesignScenario, isDesignScenario,
  type DesignComment, type DesignCommentAnchor, type DesignDeployMode, type DesignEditorApp, type DesignExportFormat,
  type DesignFile, type DesignProject, type DesignProjectDetail, type DesignScenarioId, type DesignVersion,
} from './shared/design-project.ts';
import {
  buildDegradedVisualReview,
  DEGRADED_VISUAL_VERIFICATION_INSTRUCTION,
  isChromiumDegradedError,
  renderContactSheetWithBrowser,
  VISUAL_CONTACT_SHEET_MAX_BYTES,
  VISUAL_CONTACT_SHEET_MAX_WIDTH,
  type VisualReviewGuidance,

## SKILL.md: .agents/skills/add-byok-provider
---
name: add-byok-provider
description: Add or maintain a built-in BYOK media provider in the OpenMotion repository, including official API research, credentials, model discovery, generation adapters, editor configuration, provider references and verification. Use for contributor requests to integrate a supplier; ordinary media generation uses the openmotion-media Skill.
---

# Add a BYOK provider

Use this repository-local contributor Skill to implement a provider through the existing `openmotion_media_use` Tool and Model Gateway. Read the checkout's `AGENTS.md` and follow its current development/PR rules. Paths below are relative to the repository root. This Skill stays in `.agents/skills/`; product guidance ships from root `skills/`.

Start with [gateway behavior](../../../docs/model-gateway.md), then inspect the current callers and the closest existing adapter. Use Atlas for a shared image/video/audio prediction API, fal for returned queue URLs, WaveSpeed for authenticated discovery, and OpenDesign for a custom HTTPS gateway. Check current code instead of copying an entire provider or its assumptions.

## Establish the provider contract

Find and read the provider's official API/model documentation. Record source links and the date checked in its reference. Establish:

- Stable provider ID, display name, key-creation URL, API origin and authentication scheme.
- Whether model discovery is public or authenticated, response fields, pagination and model-specific schema links.
- Supported image/video/audio operations, exact model IDs, required fields and sample outputs. Separate speech from music/SFX and media files from transcription, text, training or 3D results.
- Submit and poll endpoints, remote task identity, intermediate/terminal statuses, output retrieval, cancellation and idempotency semantics.
- HTTP errors versus envelope/task codes, rate limits and uncertain outcomes. A 401 alone does not prove an incorrect key; consult the provider's actual semantics.

Implement only confirmed API behavior. Do not invent a model catalogue endpoint, account entitlement, unsupported modality, remote cancellation or refund. If documentation leaves a blocking ambiguity, explain the missing contract while continuing independent work.

## Extend the existing integration

Inspect these boundaries and update the ones the provider needs:

| Boundary | Current source | Required result |
| --- | --- | --- |
| Provider registration | `shared/provider-registry.ts` | Regist

## 이슈 (전체 10개, 열린 bug 라벨 0개, 최근 8개)
- [open] Commercial Licensing and Copyright Clarification for the "ball-match" Game Template – WeChat Mini Ga (댓글 0, 2026-12-13)
- [open] submission agent borked for last few hours (댓글 0, 2026-12-08)
- [open] Your MCP server got a classical Chinese name: 锻匠馆 / 你的工具领到一个中文名 (댓글 0, 2026-12-07)
- [open] AssetAgentRpc notifies malformed output twice and rejects pending requests with the wrong error (댓글 0, 2026-12-06)
- [open] Asset Chat and Agent Bridge still request full turn history when resuming threads (댓글 1, 2026-12-06)
- [open] AssetAgentRpc hides oversized responses behind a generic "Agent connection closed" error (댓글 0, 2026-12-06)
- [open] Headless game browser never retries with --no-sandbox when running as root on Linux (playtest/captur (댓글 1, 2026-12-06)
- [open] Game Studio closes the Codex connection when resuming a long conversation (댓글 0, 2026-12-05)