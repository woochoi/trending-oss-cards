# doorlessai/explainer-video
https://github.com/doorlessai/explainer-video
설명: Recreate the visual styles of 100+ viral YouTube 3D & animation channels (Vox, Kurzgesagt, Fern, 3Blue1Brown & more) in pure Three.js & Canvas code — $0 AI video cost. Skill for Claude Code, Codex, An
유형: Skill · 언어: HTML · 별 1917 · 라이선스 mit · 파일 788개
보안 스캔: CAUTION 48 (analysis-evasion×2, MCP Rug Pull×2)
사용성 부족 항목: 

## 최상위 구조
.claude-plugin, .cursor-plugin, .gitattributes, .gitignore, AGENTS.md, LICENSE, README.md, core, docs, mcp_config.json, package-lock.json, package.json, plugin.json, skills, styles

## README (앞 3500자)
<div align="center">

**🇺🇸 EN** · [🇨🇳 简中](docs/i18n/README.zh-CN.md) · [🇯🇵 日本語](docs/i18n/README.ja.md) · [🇰🇷 한국어](docs/i18n/README.ko.md) · [🇫🇷 FR](docs/i18n/README.fr.md) · [🇧🇷 PT-BR](docs/i18n/README.pt-BR.md) · [🇹🇷 TR](docs/i18n/README.tr.md) · [🇮🇩 ID](docs/i18n/README.id.md) · [🇪🇸 ES](docs/i18n/README.es.md)

# Explainer Video

**Recreate the visual styles of 100+ viral YouTube channels in pure code — $0 AI video cost.**

<p align="center">
  <a href="https://github.com/doorlessai/explainer-video/stargazers"><img src="https://img.shields.io/github/stars/doorlessai/explainer-video?style=flat-square&logo=github&color=18181b" alt="GitHub Stars" /></a>
  <a href="#styles"><img src="https://img.shields.io/badge/YouTube_Styles-100%2B-ef4444?style=flat-square&logo=youtube&logoColor=white" alt="100+ YouTube Styles" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-16a34a?style=flat-square" alt="MIT License" /></a>
</p>

💬 **One prompt** → 🎨 **Pick from 100+ viral YouTube styles** → 🎬 **Finished 1080p MP4 (voice, captions & sound)**

<br/>

132 deterministic `Three.js`, `WebGL` & `Canvas` templates — **100+ inspired by top YouTube explainer channels** (Vox, Kurzgesagt, Fern, 3Blue1Brown & more) plus **32 for SaaS 3D launches, CLI demos & Shorts**. Render crisp 1080p MP4s locally with **Claude Code**, **Codex**, **Google Antigravity** or **Cursor**.

[Quick Start](#quick-start) · [X Guide](https://x.com/AveryRunsAI/status/2129862667384897708) · [132 Styles](#styles) · [FAQ](#faq) · [Community](#community)

[**▶ Watch with Sound & Try 100+ Styles Live ↗**](https://doorlessai.github.io/explainer-video/)

<br/>

<a href="https://doorlessai.github.io/explainer-video/">
  <img src="https://doorlessai.github.io/explainer-video/readme/trailer-hero.webp" width="100%" alt="Explainer Video — Official Launch Trailer" />
</a>

</div>

---

## Why Explainer Video?

| Approach | Text & Data Accuracy | Cost per Video | Effort & Style Library |
| :--- | :--- | :--- | :--- |
| **AI Video Models** (Sora / Runway / Kling) | Garbled text, hallucinated numbers & charts | $5 – $30 / video (gacha retries) | Unpredictable look; changing 1 word means re-rolling |
| **Coding from Scratch** (Remotion / Manim) | Crisp programmatic text | $0 | Hours of manual scene & camera scaffolding |
| **Explainer Video (This Skill)** | **Crisp 1080p 3D & Canvas + auto overlap QA** | **$0 API bills** | **1 prompt picks from 100+ battle-tested YouTube channel styles** |

---

## Viral YouTube Styles, Recreated in Code

The signature 3D & motion aesthetics behind YouTube's biggest faceless and explainer channels — built 100% in Three.js and Canvas with zero AI video hallucinations. Click any card to preview live and grab the prompt:

<table width="100%">
  <tr>
    <td width="50%" valign="top">
      <a href="https://doorlessai.github.io/explainer-video/"><img src="https://doorlessai.github.io/explainer-video/cards/desktop-stickman-studio.webp" width="100%" alt="Desktop Stickman Animation" /></a><br/>
      <a href="styles/desktop-stickman-studio/STYLE.md"><b>Desktop Stickman Animation</b></a><br/>
      <sub>A stick figure steals the marquee tool and turns the tables on a very pushy cursor.</sub><br/>
      <sub>Inspired by <a href="https://www.youtube.com/@alanbecker">@alanbecker</a> (30M)</sub>
    </td>
    <td width="50%" valign="top">
      <a href="https://doorlessai.github.io/explainer-video/"><img src="https://doorlessai.github.io/explainer-video/c

## 코드: docs/styles-data.js (앞 60줄)
window.EXPLAINER_GALLERY_DATA = {
  "stations": [
    {
      "id": "01-product-launch",
      "titleEn": "Product & App Showcases",
      "titleZh": "产品揭幕与独立开发",
      "styles": [
        {
          "id": "macbook-3d-showcase",
          "station": "01-product-launch",
          "stationTitleEn": "Product & App Showcases",
          "stationTitleZh": "产品揭幕与独立开发",
          "order": 1,
          "titleEn": "Titanium Laptop Reveal",
          "titleZh": "3D 笔记本实机揭幕",
          "taglineEn": "A hinged notebook opens on a porcelain turntable. Its live blue display carries the camera into a personalized repository launch.",
          "taglineZh": "瓷面展台上的笔记本缓缓开盖，镜头掠过实时蓝色屏幕，带出仓库名称与安装命令。",
          "palette": [
            "#FBF9F5",
            "#D4D4D8",
            "#18181B",
            "#2563EB",
            "#52525B"
          ],
          "bgm": "minimal_pad",
          "bestForEn": [
            "SaaS & developer tool launches",
            "Product Hunt & X announcement videos",
            "AI desktop app walkthroughs"
          ],
          "bestForZh": [
            "SaaS 与开发者工具首发视频",
            "Product Hunt / X 爆款官宣片",
            "桌面端 AI 软件实机演示"
          ],
          "demoTitleEn": "Titanium Laptop · Daylight Studio",
          "demoTitleZh": "日光摄影棚 · 钛色笔记本",
          "duration": 20,
          "supports": [
            "16:9",
            "9:16"
          ],
          "tech": [
            "Three.js ACESFilmic tone mapping",
            "PCFSoftShadowMap soft shadows",
            "Physical World · gallery-daylight",
            "Live 2304 × 1404 CanvasTexture"
          ],
          "featured": true,
          "featuredRank": 12
        },
        {
          "id": "saas-spatial-tour",
          "station": "01-product-launch",
          "stationTitleEn": "Product & App Showcases",
          "stationTitleZh": "产品揭幕与独立开发",
          "order": 2,
          "titleEn": "Spatial Glass Walkthrough",
          "titleZh": "空间毛玻璃界面导览",
          "taglineEn": "Perspective-tilted frosted workspace with animated cursor choreography, Command-K modal, and live metrics.",

## 코드: core/runtime/primitives.js (앞 60줄)
/**
 * explainer-video · core/runtime/primitives.js
 * High-craft deterministic 2D/2.5D motion-graphics primitives:
 * Editorial paper, highlighters, data charts, vector cartography, UI chrome, isometric blocks & flow graphs.
 */

import { clamp, lerp, withAlpha, createRng, Easing, TAU } from "./motion.js";

// ---------------------------------------------------------------------------
// 1. Backdrops, Grids & Atmospheric Post-FX
// ---------------------------------------------------------------------------

export function drawPaperBackground(ctx, W, H, baseColor = "#F5F0E6", speckColor = "#1F1D1A", seed = 101) {
  ctx.save();
  ctx.fillStyle = baseColor;
  ctx.fillRect(0, 0, W, H);

  // Subtle warm radial vignette
  const grad = ctx.createRadialGradient(W * 0.5, H * 0.45, Math.min(W, H) * 0.15, W * 0.5, H * 0.5, Math.max(W, H) * 0.78);
  grad.addColorStop(0, "rgba(255,255,255,0.18)");
  grad.addColorStop(1, "rgba(120,100,72,0.12)");
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, W, H);

  // Deterministic tactile paper fibers & specks
  const rng = createRng(seed);
  ctx.fillStyle = withAlpha(speckColor, 0.045);
  for (let i = 0; i < 380; i++) {
    const x = rng() * W;
    const y = rng() * H;
    const r = 0.6 + rng() * 1.6;
    ctx.fillRect(x, y, r, r);
  }
  ctx.strokeStyle = withAlpha(speckColor, 0.03);
  ctx.lineWidth = 1;
  for (let i = 0; i < 90; i++) {
    const x = rng() * W;
    const y = rng() * H;
    const len = 6 + rng() * 18;
    const ang = rng() * TAU;
    ctx.beginPath();
    ctx.moveTo(x, y);
    ctx.lineTo(x + Math.cos(ang) * len, y + Math.sin(ang) * len);
    ctx.stroke();
  }
  ctx.restore();
}

export function drawTechGrid(ctx, W, H, { spacing = 60, minor = "rgba(255,255,255,0.04)", major = "rgba(255,255,255,0.09)", majorEvery = 4, offsetX = 0, offsetY = 0 } = {}) {
  ctx.save();
  ctx.lineWidth = 1;
  const cols = Math.ceil(W / spacing) + 2;
  const rows = Math.ceil(H / spacing) + 2;
  const ox = ((offsetX % spacing) + spacing) % spacing;
  const oy = ((offsetY % spacing) + spacing) % spacing;

  for (let i = -1; i < cols; i++) {
    const x = Math.round(i * spacing + ox) + 0.5;
    ctx.strokeStyle = i % majorEvery === 0 ? major : minor;
    ctx.beginPath();

## SKILL.md: skills/explainer-video
---
name: explainer-video
description: >-
  Replicate the visual styles of 100+ iconic YouTube 3D & animation channels including Vox, Kurzgesagt, Fern, 3Blue1Brown, Johnny Harris, LEMMiNO, Branch Education, OverSimplified, TED-Ed, Hoog and MetaBallStudios in pure Three.js and Canvas code at $0 AI generation cost.
  Choose from 132 deterministic templates across 8 categories, including 32 developer 3D launch styles, CLI demos and Shorts.
  Use for youtube-animation, 3d-explainer videos, faceless documentaries, motion graphics, maps, SaaS product launches and open-source project reels.
  Render 1080p MP4 in 16:9 or 9:16 with neural TTS, captions, Foley, -14 LUFS mastering and automated dual-aspect readcheck QA.
---

# Explainer Video Studio (`explainer-video`)

Turn any topic, article, codebase, or voiceover into a broadcast-grade **1080p H.264 MP4 explainer video** drawn 100% in deterministic code (`HTML5 + HiDPI Canvas + SVG + Three.js`) with **$0 image/video generation API cost**.

## 5-Step Custom Production Workflow

### Step 1 · Resolve Engine Root, Pick Style & Aspect Ratio
1. Resolve `$EXPLAINER_ROOT` (the engine directory containing `core/runtime/stage.js`, `styles/`, and `node_modules/three`):
   - Check `../../` relative to this `SKILL.md` first (full repository clone), then check `$HOME/.cache/doorlessai/explainer-video`.
   - If neither directory contains `core/runtime/stage.js` and `node_modules/three` (for example, when installed standalone via `npx skills add doorlessai/explainer-video`), bootstrap the local 3D engine once:

```bash
mkdir -p "$HOME/.cache/doorlessai"
if [ ! -d "$HOME/.cache/doorlessai/explainer-video/.git" ]; then
  git clone --depth 1 https://github.com/doorlessai/explainer-video.git "$HOME/.cache/doorlessai/explainer-video"
fi
npm --prefix "$HOME/.cache/doorlessai/explainer-video" install
```

     Then set `EXPLAINER_ROOT="$HOME/.cache/doorlessai/explainer-video"`.
2. Read [references/style-catalog.md](references/style-catalog.md) or `$EXPLAINER_ROOT/styles/INDEX.md` (or call `open_explainer_studio` / `list_explainer_styles` in Google Antigravity to open the interactive **Explainer Studio** side pane).
3. Use the requested style or match the topic to one of **132 templates across 8 categories**. Choose from **100+ YouTube 3D & animation styles** and **32 developer launch, CLI and Shorts templates**. Read `$EXPLAINER_ROOT/styles/<style-id>/STYLE.md` and inspect `$EXPLAINER_ROOT/styles/<style-id>/demo/index.html` as your vis

## 이슈 (전체 2개, 열린 bug 라벨 0개, 최근 8개)
- [open] Bắt chước video (댓글 0, 2026-12-15)
- [open] CLI entry points do nothing on Windows (import.meta.url guard) and readcheck hard-codes python3 (댓글 0, 2026-12-15)