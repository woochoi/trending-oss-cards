# tt-a1i/archify
https://github.com/tt-a1i/archify
설명: Turn any idea, plan, or codebase into an interactive diagram or one-page answer: 10 diagram types, Architecture Diagnosis, Story video and PR walkthroughs. An Agent Skill for Claude Code, Codex, Curso
유형: Skill · 언어: JavaScript · 별 110363 · 라이선스 apache-2.0 · 파일 2417개
보안 스캔: DO_NOT_INSTALL 64 (MCP Rug Pull×4, Excessive Agency×4, analysis-evasion×3, MCP Least Privilege×2)
사용성 부족 항목: 

## 최상위 구조
.agents, .coderabbit.yaml, .gitattributes, .github, .gitignore, AGENTS.md, CHANGELOG.md, CLAUDE.md, CONTRIBUTING.md, DESIGN.md, LICENSE, LICENSE-MIT, NOTICE, PRODUCT.md, README.md, README_EN.md, README_JA.md, README_KO.md, README_ZH.md, REVIEWING.md, ROADMAP.md, SECURITY.md, THIRD_PARTY_NOTICES.md, archify, archify-pr, archify.zip, benchmarks, community, docs, examples, experiments, integrations, journal, llms.txt, package.json, pnpm-lock.yaml, pnpm-workspace.yaml, scripts, test, tools

## README (앞 3500자)
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/archify-lockup-dark.svg" />
    <img src="docs/assets/archify-lockup-light.svg" alt="Archify" width="440" height="121" />
  </picture>
</p>
<h3 align="center">Turn anything you want to understand, plan, or share into an interactive visual.</h3>

<p align="center"><img src="docs/assets/archify-readme-hero.png" alt="Archify — interactive diagrams" width="960" /></p>

<p align="center"><strong>Official channels：</strong> <a href="https://archify.si">archify.si</a> · <a href="https://github.com/tt-a1i/archify">GitHub</a><br/>Archify is free and open source. Third-party online services and paid plans are operated by their respective providers and do not represent Archify. <a href="#official-services">Service details →</a></p>

<p align="center">Start with an idea, a question, or a plan. Describe it to your AI agent, and Archify turns it into an interactive HTML you can explore, customize, and share. From travel itineraries and learning maps to complex systems—make it your own.</p>

<p align="center"><strong>10 diagram types · One-page answers in 4 styles · Architecture Diagnosis · Story walkthroughs with 1080p video · PR/MR walkthroughs</strong></p>

<p align="center">See what the community is creating—and imagine what you could make next.</p>

<p align="center">
  <a href="https://archify.si/gallery"><strong>Live demos</strong></a> &nbsp;·&nbsp;
  <a href="#start"><strong>Get started</strong></a> &nbsp;·&nbsp;
  <a href="https://archify.si/guide"><strong>Scenario guide</strong></a> &nbsp;·&nbsp;
  <a href="#community"><strong>Community</strong></a> &nbsp;·&nbsp;
  <a href="./README_ZH.md"><strong>简体中文</strong></a> &nbsp;·&nbsp;
  <a href="./README_JA.md"><strong>日本語</strong></a> &nbsp;·&nbsp;
  <a href="./README_KO.md"><strong>한국어</strong></a>
</p>

<p align="center">
  <a href="https://trendshift.io/repositories/31352?utm_source=repository-badge&amp;utm_medium=badge&amp;utm_campaign=badge-repository-31352" target="_blank" rel="noopener noreferrer"><img src="https://trendshift.io/api/badge/repositories/31352" alt="tt-a1i/archify | Trendshift" width="250" height="55" /></a>
</p>

<p align="center">
  <a href="https://github.com/tt-a1i/archify/stargazers"><img src="https://img.shields.io/github/stars/tt-a1i/archify?style=flat-square&amp;color=E5B650&amp;logo=github&amp;label=Stars" alt="GitHub stars" /></a>
  <a href="https://skills.sh/tt-a1i/archify/archify"><img src="https://img.shields.io/badge/installs-200K%2B-0EA5E9?style=flat-square" alt="200K+ installs on skills.sh" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-Apache--2.0-22c55e?style=flat-square" alt="Apache License 2.0" /></a>
  <a href="#installation-options"><img src="https://img.shields.io/badge/works_with-Claude_Code_%7C_Codex_%7C_Cursor_%7C_OpenCode_%7C_Copilot-7C3AED?style=flat-square" alt="Works with Claude Code, Codex, Cursor, OpenCode, and GitHub Copilot" /></a>
  <a href="CHANGELOG.md#335--2026-12-06"><img src="https://img.shields.io/badge/version-3.3.5-0891b2?style=flat-square" alt="Stable version 3.3.5" /></a>
</p>

<p align="center">
  <a href="https://archify.si/"><img src="https://img.shields.io/badge/Website-0891B2?style=for-the-badge" alt="Archify website" /></a>
  <a href="https://discord.gg/6xWMjgCeUq"><img src="https://img.shields.io/badge/Discord-5865F2?style=for-the-badge&amp;logo=discord&amp;logoColor=white" alt="Join Archify on Disco

## 코드: viewer/focus.js (앞 60줄)
    /* ============================================================
       Explore — stable-ID neighborhood focus + dependency-free pan/zoom.
       Renderer IDs become deep-linkable semantic hooks without turning the
       standalone artifact into a canvas editor.
       ============================================================ */
    Archify.focus = (function () {
      var html = document.documentElement;
      var container = document.querySelector('.diagram-container');
      var svg = container.querySelector('svg');
      var chip = document.getElementById('focus-chip');
      var label = document.getElementById('focus-label');
      var detail = document.getElementById('focus-detail');
      var kind = document.getElementById('focus-kind');
      var context = document.getElementById('focus-context');
      var tag = document.getElementById('focus-tag');
      var semanticId = document.getElementById('focus-id');
      var evidence = document.getElementById('focus-evidence');
      var repositoryLink = document.getElementById('focus-repository');
      var evidenceLinks = document.getElementById('focus-evidence-links');
      var summary = document.getElementById('focus-summary');
      var reachSection = document.getElementById('focus-reach');
      var reachStatus = document.getElementById('focus-reach-status');
      var upstreamBtn = document.getElementById('btn-reach-upstream');
      var downstreamBtn = document.getElementById('btn-reach-downstream');
      var upstreamCount = document.getElementById('focus-reach-upstream-count');
      var downstreamCount = document.getElementById('focus-reach-downstream-count');
      var relationshipList = document.getElementById('relationship-lens-list');
      var copyBtn = document.getElementById('btn-focus-copy');
      var explainBtn = document.getElementById('btn-focus-explain');
      var explanationFace = document.getElementById('focus-explanation');
      var explanationTitle = document.getElementById('focus-explanation-title');
      var explanationBody = document.getElementById('focus-explanation-body');
      var explanationBack = document.getElementById('focus-explanation-back');
      var explanationBaseHeight = 0;
      var relationsBtn = document.getElementById('btn-focus-relations');
      var clearBtn = document.getElementById('btn-focus-clear');
      var parentBackBar = document.getElementById('parent-back-bar');
      var parentBackBtn = document.getElementById('btn-parent-back');
      var drilldownsSection = document.getElementById('focus-drilldowns');
      var drilldownsList = document.getElementById('focus-drilldowns-list');
      var payloadSection = document.getElementById('focus-payload');
      var payloadRole = document.getElementById('focus-payload-role');
      var payloadType = document.getElementById('focus-payload-type');
      var payloadSummary = document.getElementById('focus-payload-summary');
      var payloadStatus = document.getElementById('focus-payload-status');
      var payloadBody = document.getElementById('focus-payload-body');
      var moveBtn = document.getElementById('btn-focus-move');
      var activeIds = [];
      var hoveredRelationship = null;
      var focusedRelationship = null;
      var pinnedRelationship = null;
      var pinnedRelationshipKey = null;
      var activeRelationshipPreview = null;
      var relationshipHitOverlay = null;
      var relationshipHitTargets = [];
      var directPreviewTimer = null;
      var lensDrag = null;
      var lensDragClickPointer = null;
      var manualLensPosition = null;
      var reachabilityMode = null;

## 코드: viewer/guided-views.js (앞 60줄)
    Archify.guidedViews = (function () {
      var data = document.getElementById('archify-guided-views-data');
      var panel = document.getElementById('guided-views');
      var prev = document.getElementById('guided-view-prev');
      var next = document.getElementById('guided-view-next');
      var all = document.getElementById('guided-view-all');
      var play = document.getElementById('guided-view-play');
      var playIcon = document.getElementById('guided-view-play-icon');
      var playLabel = document.getElementById('guided-view-play-label');
      var beatLink = document.getElementById('guided-view-beat-link');
      var beatLinkLabel = document.getElementById('guided-view-beat-link-label');
      var progressBar = document.getElementById('guided-view-progress-bar');
      var count = document.getElementById('guided-view-count');
      var handoffReceipt = document.getElementById('guided-view-handoff');
      var label = document.getElementById('guided-view-label');
      var note = document.getElementById('guided-view-note');
      var trail = document.getElementById('guided-view-trail');
      var storyCaption = document.getElementById('guided-story-caption');
      var storyCaptionIndex = document.getElementById('guided-story-caption-index');
      var storyCaptionRoute = document.getElementById('guided-story-caption-route');
      var storyCaptionDetail = document.getElementById('guided-story-caption-detail');
      var storyCaptionNext = document.getElementById('guided-story-caption-next');
      var storyCaptionNextLabel = document.getElementById('guided-story-caption-next-label');
      var chapterIndex = document.getElementById('guided-view-index');
      var chapterList = document.getElementById('guided-view-chapters');
      var shareCue = document.getElementById('share-chapter-cue');
      var shareCueState = document.getElementById('share-chapter-state');
      var shareCueCount = document.getElementById('share-chapter-count');
      var shareCueLabel = document.getElementById('share-chapter-label');
      var shareCueNote = document.getElementById('share-chapter-note');
      var shareCueRoute = document.getElementById('share-chapter-route');
      var shareCueProgress = document.getElementById('share-chapter-progress-bar');
      var svg = document.querySelector('.diagram-container svg');
      var views = [];
      var activeIndex = -1;
      var playing = false;
      var storyBeatTimer = null;
      var storyBeatIndex = -1;
      var storyBeatStartedAt = 0;
      var storyBeatElapsedMs = 0;
      var storyBeatDwellMs = 0;
      var storyPlaybackGeneration = 0;
      var storyFollowGeneration = 0;
      var storyPlaybackScope = 'story';
      var storyPlaybackComplete = false;
      var beatLinkFeedbackTimer = null;
      var momentRestoreGeneration = 0;
      var storySteps = [];
      var storyPulseOwnerToken = 0;
      var storyPulseGeneration = 0;
      var autoplayPending = false;
      var VIEW_INTERVAL_MS = 3200;
      var STORY_FOLLOW_MIN_DWELL_MS = 1100;
      var STORY_FOLLOW_DURATION_MS = 320;
      var chapterButtons = [];
      var handoffGeneration = 0;
      var currentHandoff = null;
      var previewGeneration = 0;
      var pointerPreviewIntent = null;
      var focusPreviewIntent = null;

## SKILL.md: .agents/skills/archify-review
---
name: archify-review
description: Review Archify issues, PRs, or code through value, cost, and impact to support evidence-based maintenance decisions. Use for issue triage, change reviews, and code quality assessments.
metadata:
  internal: true
---

# Archify Review

Judge whether a problem is worth addressing and an approach is worth maintaining over time.

- **Value**: Identify the real problem, who benefits, how often it occurs, its consequences, and whether it is worth addressing now.
- **Cost**: Consider implementation and verification effort, along with the future cost of understanding, changing, and maintaining the code. Prefer existing capabilities and keep the solution proportional to the problem.
- **Impact**: Identify affected behavior and modules, consequences for users and future development, and whether the change improves maintainability or adds coupling and constraints.

Consider maintainability, complexity, compatibility, performance, and other relevant concerns within these three dimensions, according to the specific problem.

Ground judgments in evidence: verify the target revision and relevant facts, distinguish direct verification from existing evidence and assumptions, and choose checks that resolve the key uncertainties.

Explain whether the work is worthwhile, the approach's cost and impact, any better alternatives, and unresolved questions that matter to the decision. Give reasons and scale the detail to the importance of each concern.

Start repository PR reviews with the [readiness gate](../../../REVIEWING.md#check-readiness-before-detailed-review) before detailed investigation or delegation. Continue with the impact-based review and visual comparison procedure in [REVIEWING.md](../../../REVIEWING.md); contribution requirements live in [CONTRIBUTING.md](../../../CONTRIBUTING.md).


## 이슈 (전체 470개, 열린 bug 라벨 14개, 최근 8개)
- [open] Code Analysis: add a Terraform/HCL language adapter (댓글 1, 2026-12-14)
- [open] [Proposal]: Let an external source count findings only on their primary location's component (댓글 4, 2026-12-14)
- [open] [Proposal]: Let an imported rule count as a boundary finding (댓글 0, 2026-12-14)
- [open] [Proposal]: Extend Style V2 silky connectors (connector-style.mjs) to ERD, Class, and Tree renderers (댓글 3, 2026-12-14)
- [open] [Enhancement]: Slim archify skill ZIP (~5.84 MB) and document GitHub fallback in llms.txt (댓글 0, 2026-12-14)
- [open] [Bug]: Two-column explainer board packer can place a higher-numbered panel to the left of an earlier (댓글 2, 2026-12-14)
- [open] [Bug]: Embedded lifecycle previews in editorial and swiss explainers invert success and failure colo (댓글 1, 2026-12-14)
- [open] [Bug]: Explainer comparison table column 0 assessment tags ({good:...}, {caution:...}, {bad:...}) re (댓글 0, 2026-12-14)