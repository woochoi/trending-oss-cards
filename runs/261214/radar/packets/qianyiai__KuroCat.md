# qianyiai/KuroCat
https://github.com/qianyiai/KuroCat
설명: KuroCat — Free open-source 3D/2D desktop typing cat pet & AI companion (Bongo Cat alternative, Rust/Tauri, Win/Mac/Linux/Android)
유형: 프로젝트 · 언어: TypeScript · 별 3357 · 라이선스 mit · 파일 449개
보안 스캔: 해당 없음 None ()
사용성 부족 항목: CLAUDE.md/AGENTS.md, 테스트

## 최상위 구조
.github, .gitignore, CODE_SIGNING_POLICY.md, LICENSE, README.md, android, android-web.html, aquarium.html, docs, index.html, locales, menu.html, obs.html, package-lock.json, package.json, piano-menu.html, scripts, skill-host.html, src, src-kylin, src-tauri, tsconfig.json, vite.config.ts, wardrobe.html

## README (앞 3500자)
<div align="center">
  <img src="docs/kurocat-icon.png" alt="KuroCat" width="64" height="64" />
  <h1>KuroCat — 开源 3D 桌面打字小黑猫 &amp; AI 伴侣</h1>
  <p>
    <strong>免费开源的 3D / 2D 透明置顶桌面打字小黑猫 &amp; AI 编程伴侣 · 唯一官网 <a href="https://kurocat.org/">kurocat.org</a></strong><br />
    <sub>轻量 Rust + Tauri v2 打造 · 谨防假冒木马站 kurocat.net · 一张照片把自家毛孩子放上桌 · 实时显示 AI Agent 任务进度 · 输密码自动捂眼 · OBS 免抠像</sub>
  </p>

  <p>
    <strong>简体中文</strong> &nbsp;·&nbsp;
    <a href="./docs/i18n/README.zh-TW.md">繁體中文</a> &nbsp;·&nbsp;
    <a href="./docs/i18n/README.en.md">English</a> &nbsp;·&nbsp;
    <a href="./docs/i18n/README.ja.md">日本語</a> &nbsp;·&nbsp;
    <a href="./docs/i18n/README.ko.md">한국어</a> &nbsp;·&nbsp;
    <a href="./docs/i18n/README.es.md">Español</a> &nbsp;·&nbsp;
    <a href="./docs/i18n/README.pt-BR.md">Português</a> &nbsp;·&nbsp;
    <a href="./docs/i18n/README.ru.md">Русский</a> &nbsp;·&nbsp;
    <a href="./docs/i18n/README.de.md">Deutsch</a>
  </p>

  <p>
    <a href="https://kurocat.org/"><img src="https://img.shields.io/badge/Website-kurocat.org-d4f044?style=flat-square&logo=googlechrome&logoColor=111" alt="Official Website" /></a>
    <a href="https://kurocat.org/skills/"><img src="https://img.shields.io/badge/%E6%8A%80%E8%83%BD%E5%B9%BF%E5%9C%BA-kurocat.org%2Fskills-d4f044?style=flat-square&amp;labelColor=18181b" alt="KuroCat 技能广场" /></a>
    <a href="https://kurocat.org/skins/"><img src="https://img.shields.io/badge/%E7%9A%AE%E8%82%A4%E5%B9%BF%E5%9C%BA-kurocat.org%2Fskins-d4f044?style=flat-square&amp;labelColor=18181b" alt="KuroCat 皮肤广场" /></a>
    <a href="https://github.com/qianyiai/KuroCat/stargazers"><img src="https://img.shields.io/github/stars/qianyiai/KuroCat?style=flat-square&color=eab308" alt="GitHub Stars" /></a>
    <a href="https://github.com/qianyiai/KuroCat/releases/latest"><img src="https://img.shields.io/github/v/release/qianyiai/KuroCat?style=flat-square&color=38bdf8" alt="Latest Release" /></a>
    <a href="https://github.com/qianyiai/KuroCat/blob/main/LICENSE"><img src="https://img.shields.io/github/license/qianyiai/KuroCat?style=flat-square&color=22c55e" alt="MIT License" /></a>
    <img src="https://img.shields.io/badge/Platform-Win%20%C2%B7%20Mac%20%C2%B7%20Linux%20%C2%B7%20Android-818cf8?style=flat-square" alt="Cross Platform" />
  </p>

  <p>
    <a href="https://pan.quark.cn/s/673684ea4103"><strong>☁️&nbsp;夸克网盘</strong></a> ·
    <a href="https://kurocat.org/"><strong>🌐&nbsp;官网试玩</strong></a> ·
    <a href="https://kurocat.org/skills/"><strong>🧩&nbsp;技能广场</strong></a> ·
    <a href="https://kurocat.org/skins/"><strong>🎨&nbsp;皮肤广场</strong></a> ·
    <a href="#download"><strong>📥&nbsp;快速下载</strong></a> ·
    <a href="https://kurocat.org/vs/bongo-cat/"><strong>⚡&nbsp;vs&nbsp;Bongo&nbsp;Cat</strong></a> ·
    <a href="https://kurocat.org/obs/"><strong>🎥&nbsp;OBS&nbsp;源</strong></a> ·
    <a href="#mcp"><strong>✦&nbsp;AI&nbsp;伴侣</strong></a> ·
    <a href="https://github.com/qianyiai/homebrew-tap"><strong>🍺&nbsp;Homebrew</strong></a>
  </p>
</div>

**KuroCat** 是一款免费开源的 **3D / 2D 桌面打字小黑猫 & AI 编程伴侣**（唯一官网：[**kurocat.org**](https://kurocat.org/)，开源免费 Bongo Cat 替代），坐在桌面透明键盘上实时同步你的每一次敲击与鼠标操作，内置 7 款免费角色、开源技能与皮肤广场、OBS 免抠像透明直播源、系统级密码框自动闭眼防偷窥及原生 MCP 任务联动，支持 Windows（含 Win7）、macOS、Linux（含麒麟/龙芯）与 Android 全平台。

**KuroCat** is a free, open-source 3D/2D desktop typing black cat pet & AI companion (**[kurocat.org](https://kurocat.org/)**). Built with lightweight Rust + Tauri v2, it mirrors your keyboard and mouse in real time with transpare

## 코드: vite.config.ts (앞 60줄)
import path from 'node:path';
import { defineConfig } from 'vite';

export default defineConfig({
  clearScreen: false,
  assetsInclude: ['**/*.glb'],
  build: {
    // Ensure compatibility with macOS 10.15 Catalina WKWebView (Safari 13-15) and Win7 WebView2 109
    target: ['safari13', 'chrome90'],
    // Keep binary audio/webp/json assets as clean files instead of +33% Base64 data URIs in JS chunks
    assetsInlineLimit: 0,
    rollupOptions: {
      input: {
        main: path.resolve(__dirname, 'index.html'),
        menu: path.resolve(__dirname, 'menu.html'),
        wardrobe: path.resolve(__dirname, 'wardrobe.html'),
        obs: path.resolve(__dirname, 'obs.html'),
        skillHost: path.resolve(__dirname, 'skill-host.html'),
        aquarium: path.resolve(__dirname, 'aquarium.html'),
        pianoMenu: path.resolve(__dirname, 'piano-menu.html'),
      },
    },
  },
  server: {
    port: 1420,
    strictPort: true,
    watch: {
      ignored: [
        '**/src-tauri/**',
        '**/.worktrees/**',
        '**/dist/**',
        '**/dist-web/**',
        '**/android/**',
        '**/website/**',
        '**/docs/**',
      ],
    },
  },
});


## 코드: src/catEngine.ts (앞 60줄)
import {
  KEYBOARD_LAYOUTS,
  getKeyboardLayout,
  normalizeKeyboardLayout,
  type KeySpec,
  type KeyboardLayoutId,
  formatBubbleForVk,
  resolveKeyByVk,
} from './keyboardLayout';
import { macbookFinishes } from './macbookFinish';
import { paintMacBookLegend } from './macbookLegend';
import {
  drawClickMark,
  PAD_DEPTH_RATIO,
  PAD_USABLE,
  padCenterDepth,
  padPosition,
  Trackpad,
  type PadPoint,
} from './trackpad';
import { catAudio, sampleTailYowlMouth } from './audio';
import { t } from './i18n';
import { resolveCustomSkin, type CatSkinConfig, type ResolvedSkin } from './catSkins';
import { DaFeiYuRenderer, type DaFeiYuLayout } from './dafeiyuRenderer';
import { AnimeChibi2DRenderer } from './animeChibi2dRenderer';
import { GAMEPAD_BTN, type GamepadInputState } from './gamepadTypes';
import type { PetInteractionEvent, PetTapZone } from './petInteraction';
import { TREAT_FLAVORS, type TreatFlavor, type TreatPhase, type TreatStatusSnapshot } from './treatTypes';
import {
  DEFAULT_TAIL_KEY_IDS,
  TAIL_KEY_PRESETS,
  type KeyboardOrientation,
  type TailKeyMode,
} from './tailKeyTypes';
import type { CatNameTagConfig } from './catNameTag';
import { CatNameTag2D } from './catNameTag2d';
import { computeAnchoredScreenGaze, type ScreenGazeAnchorPoint } from './obsEyeAnchor';
import { computeBodySpotTransform, computeDesktop2DViewportTransform } from './cat2dMath';
import { drawGoldenCrown2D } from './fishing2dCrown';
import { drawSantaHat2D } from './knitting2dSantaHat';
import { PlazaSprite2DRenderer } from './plazaSprite2dRenderer';
import type { Sprite2DPeripheralTheme, Sprite2DSpec } from './wardrobeTypes';

export const LOGICAL_W = 420;
export const LOGICAL_H = 440;
export type CatBreed = 'black' | 'ragdoll' | 'dafeiyu';

export interface Fishing2DPose {
  headTilt?: number;
  eyeLookX?: number;
  eyeLookY?: number;
  faceTurnX?: number;
  happy?: boolean;
  curious?: number;
  cross?: number;
  hopY?: number;
  tailBoost?: number;
}

export interface Fishing2DRenderContext {

## 이슈 (전체 219개, 열린 bug 라벨 0개, 최근 8개)
- [open] fix: 5.2.4 状态存档把旧文件送进回收站，activity_stats.json 每 10 秒刷一条 (댓글 0, 2026-12-14)
- [open] 选择锁定并虚化时，下方的字数统计和钢琴厅入口没有虚化，遮挡显示 (댓글 0, 2026-12-14)
- [open] [BUG] 缩放比例小于55%时，钢琴模式显示不完全 (댓글 1, 2026-12-14)
- [open] 常驻小伙伴的问题 (댓글 0, 2026-12-14)
- [open] [Bug] 多个会话气泡叠加时，顶部气泡被窗口上边缘裁切，只剩一条暗色细条 (댓글 0, 2026-12-13)
- [open] 构建钢琴曲库 (댓글 1, 2026-12-13)
- [closed] 版本5.2.4 mac cpu占用情况 (댓글 0, 2026-12-13)
- [open] 5.2.4版本奇安信报毒 (댓글 3, 2026-12-13)