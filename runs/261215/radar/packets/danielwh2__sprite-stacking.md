# danielwh2/sprite-stacking
https://github.com/danielwh2/sprite-stacking
설명: Agent skill: turn four pixel art views into fake-3D sprites you can spin. Works with Claude Code, Codex, Cursor, OpenCode, Gemini CLI, Pi.
유형: Skill · 언어: HTML · 별 2386 · 라이선스 mit · 파일 15개
보안 스캔: DO_NOT_INSTALL 63 (analysis-evasion×16, Data Flow×2, MCP Least Privilege×1)
사용성 부족 항목: CLAUDE.md/AGENTS.md, 예제/문서

## 최상위 구조
.gitignore, LICENSE, README.md, media, skills, tests

## README (앞 3500자)
# sprite-stacking

An agent skill that turns four pixel art views into fake-3D sprites you can spin. By Daniel White.

![MIT](https://img.shields.io/badge/licence-MIT-111?style=flat-square)
![Agent skill](https://img.shields.io/badge/agent-skill-111?style=flat-square)
![Python 3 + Pillow + NumPy](https://img.shields.io/badge/Python%203-Pillow%20%2B%20NumPy-111?style=flat-square)
![Works with](https://img.shields.io/badge/works%20with-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Cursor%20%C2%B7%20OpenCode%20%C2%B7%20Gemini%20CLI%20%C2%B7%20Pi-111?style=flat-square)

![Six sprite-stacked assets spinning](media/showcase.gif)

## Install

```bash
npx skills add danielwh2/sprite-stacking
```

Installs to the current project. Add `-g` for every project, `-a claude-code` (or `codex`, `cursor`, ...) to pick an agent. Uses the [skills CLI](https://github.com/vercel-labs/skills), Node 22.20 or later.

Or copy `skills/sprite-stacking` into your agent's skills folder:

| Agent | Folder |
| --- | --- |
| Claude Code | `~/.claude/skills/` |
| Codex, Cursor, OpenCode, Gemini CLI, Pi | `~/.agents/skills/` |

## Use

Ask your agent:

- "Make a rotatable pixel art car."
- "Sprite stack this 4-view sheet and give me a turntable."
- "Add a fake 3D pixel art tree to my Godot game."

No image generator? The agent draws the views itself in a short Python script.

## How it works

![Sheet to slices to render](media/pipeline.png)

1. **Views:** top, side, front and back, orthographic, one row.
2. **Carve:** a voxel survives only where all four views cover it.
3. **Slices:** the volume is cut into a strip of flat layers, ground first.
4. **Render:** each layer is rotated, squashed for pitch and lifted 1 px.

## Slicer CLI

```bash
python3 skills/sprite-stacking/scripts/views_to_slices.py views.png slices.png \
  --slices 36 --preview check.png --html viewer.html
```

- `--slices N`: layer count. 15-20 chunky, 32-48 detailed.
- `--order reading`: force TOP, SIDE, FRONT, BACK. Default matches views by proportion.
- `--round`: towers, balloons, pots carve round, not square.
- `--side-nose right`: the side view faces right.
- `--colours N`: shared palette size, `0` keeps every colour.
- `--normals path.png`: save a matching 3D normal-map slice strip.
- `--emissive path.png`: save an auto-detected emissive mask strip (headlights, windows, neon).

## Viewer

`--html` writes a standalone page:
- **Modes:** Turntable, **Scene** (Living Diorama with **Neon Street** and **Meadow Island** procedural stacked props, unified Y-sorting, and multi-PNG drop / `+ Add Prop`), Slice scan, Exploded view, and **Play** mode (**Drive** with WASD/arrows + drift across infinite Street/Meadow/Grid worlds, **Wind** sway, **Shatter** & rebuild).
- **Lighting & Weather:** Live **Time of Day** (Day → Sunset → Night with auto-emissive glow and ground light pools), draggable sun (`Shift+drag`) with projected 3D shadows, and **Weather** (**Rain** with pixel streaks, ground ripples, and wavy upside-down wet reflections; **Snow** with real-time snow cap accumulation on upward-facing voxels via `normZ`).
- **Performance:** Vectorized NumPy carving, zero-allocation typed-array software rasterizer, and angle/lighting-keyed prop sprite caching (~0.2–1.5 ms/frame in Chrome).
- **Export:** 16-direction baked PNG sprite sheet export. `skills/sprite-stacking/scripts/viewer.html` also opens on its own and accepts dropped slice strips.

## Requirements

Python 3 with Pillow and NumPy (`pip install pillow numpy

## 코드: skills/sprite-stacking/scripts/articulate.py (앞 60줄)
#!/usr/bin/env python3
"""Reusable voxel sculpt, material-channel, and articulated multi-part sprite-stack exporter.

Builds high-detail pixel-art objects (hardware with rounded shells/bezels, vehicles with
opening doors/hoods/interiors, consoles with hinged lids, organic foliage) as real horizontal
slice strips (`slices.png`, `normals.png`, optional `emissive.png` & `materials.png`) plus a
declarative `rig.json` hinge manifest.
"""
from __future__ import annotations

import argparse
import base64
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from views_to_slices import compute_normals, thin_runs

OUT_INK = (22, 24, 30)

# Discrete material tags packed into optional `{name}_materials.png`:
#   R = id * 85 (0, 85, 170, 255), G = roughness [0..255], B = metallic [0..255], A = 255
MAT_MATTE = 0   # matte plastic, rubber, wood, stone, foliage (diffuse only)
MAT_SATIN = 1   # brushed aluminum, painted chassis, anodized metal (soft specular)
MAT_CHROME = 2  # polished stainless bezel, rims, lens rings (sharp metallic glint)
MAT_GLASS = 3   # CRT/LCD glass, windshields, lenses (sharp dielectric glint)

_MAT_LUT = np.array(
    [
        [0, 235, 0],     # MAT_MATTE
        [85, 120, 170],  # MAT_SATIN
        [170, 24, 255],  # MAT_CHROME
        [255, 16, 40],   # MAT_GLASS
    ],
    dtype=np.uint8,
)


def _hash3(x: np.ndarray, y: np.ndarray, z: np.ndarray, seed: int) -> np.ndarray:
    """Deterministic [0, 1) uint32 spatial hash for organic pixel-art variation."""
    s_term = np.uint32((int(seed) * 1442695041) & 0xFFFFFFFF)
    with np.errstate(over="ignore"):
        n = (
            x.astype(np.uint32) * np.uint32(374761393)
            + y.astype(np.uint32) * np.uint32(668265263)
            + z.astype(np.uint32) * np.uint32(2147483647)
            + s_term
        )
        n = (n ^ (n >> np.uint32(13))) * np.uint32(1274126177)
        n = n ^ (n >> np.uint32(16))
    return (n & np.uint32(0xFFFF)).astype(np.float32) / 65535.0


def _sdf_rrect(x: np.ndarray, y: np.ndarray, x0: float, x1: float, y0: float, y1: float, r: float) -> np.ndarray:
    cx = 0.5 * (x0 + x1)
    cy = 0.5 * (y0 + y1)
    r_clamped = max(0.0, min(float(r), 0.5 * (x1 - x0), 0.5 * (y1 - y0)))

## 코드: skills/sprite-stacking/scripts/runtime.js (앞 60줄)
// Zero-dependency deterministic sprite-stacking runtime:
//   1. Watertight multi-axis inverse-mapped 3D slice rasterizer + recursive parent-child rigs
//   2. Analytical 2-bone & 3-bone sector-clamped limb IK + world-locked terrain-aware gait
//   3. C2-smooth monotone Hermite splines + acceleration-coupled rotorcraft/vehicle motion
//   4. Coupled downwash/wind/shockwave per-slice flexible prop physics + kinematic/gait audits
//
// Works identically in Browser Canvas 2D, OffscreenCanvas, Node.js, Bun, and headless Skia workers.

export const MAT_MATTE = 0;
export const MAT_SATIN = 1;
export const MAT_CHROME = 2;
export const MAT_GLASS = 3;

export const BAYER4 = new Uint8Array([
   0,  8,  2, 10,
  12,  4, 14,  6,
   3, 11,  1,  9,
  15,  7, 13,  5,
]);

export const clamp = (x, lo = 0, hi = 1) => (x < lo ? lo : x > hi ? hi : x);
export const mix = (a, b, k) => a + (b - a) * k;
export const smoothstep = (x) => { const u = clamp(x); return u * u * (3 - 2 * u); };
export const smootherstep = (x) => { const u = clamp(x); return u * u * u * (u * (u * 6 - 15) + 10); };

export const packRgba = (r, g, b, a = 255) =>
  (((a & 255) << 24) | ((b & 255) << 16) | ((g & 255) << 8) | (r & 255)) >>> 0;

export function wrapAngle(a) {
  while (a > Math.PI) a -= Math.PI * 2;
  while (a < -Math.PI) a += Math.PI * 2;
  return a;
}

export function wrapAngleDiff(target, cur) {
  return cur + wrapAngle(target - cur);
}

export function dampedSpring(x, v, target, dt, freq, zeta) {
  const w = 2 * Math.PI * freq;
  const a = w * w * (target - x) - 2 * zeta * w * v;
  const vn = v + a * dt;
  return [x + vn * dt, vn];
}

// ── 1. 3x3 Rotation & Matrix Helpers ─────────────────────────────────────────────────────────────

export function rotAxis(axis, rad) {
  const c = Math.cos(rad), s = Math.sin(rad);
  if (axis === "x") return [1, 0, 0, 0, c, -s, 0, s, c];
  if (axis === "y") return [c, 0, s, 0, 1, 0, -s, 0, c];
  if (axis === "z") return [c, -s, 0, s, c, 0, 0, 0, 1];
  return [1, 0, 0, 0, 1, 0, 0, 0, 1];
}

export function rotXYZ(rx, ry, rz) {
  const cx = Math.cos(rx), sx = Math.sin(rx);
  const cy = Math.cos(ry), sy = Math.sin(ry);
  const cz = Math.cos(rz), sz = Math.sin(rz);
  return [

## SKILL.md: skills/sprite-stacking
---
name: sprite-stacking
description: Makes fake-3D rotatable pixel art with sprite stacking. Turns four orthographic views (top, side, front, back) into a visual-hull carved slice strip, checks it, and renders a crisp turntable for web Canvas, Godot, Unity or Phaser. Use when someone asks to "make a rotatable pixel art car", "sprite stacking", "fake 3D pixel art", "pixel art turntable", "stacked slices", "voxel-style 2D sprite", or wants a top-down vehicle, prop, tree or building that turns without drawing every angle.
---

# Sprite stacking

An object is a horizontal strip of flat top-down slices, ground slice on the left, roof on the right. Draw them bottom to top, each rotated by the same angle, squashed vertically for camera pitch, and lifted 1 px per slice. One small sheet gives every angle in crisp pixels.

Never ship a stack you have not rendered and looked at. Paths below are relative to this skill's folder.

## 0. Pick the path

```
What do you have?
├── Slice strip PNG or MagicaVoxel layer export ──▶ Step 3 (Render)
├── 4-view sheet (top, side, front, back) ────────▶ Step 1 gate ─▶ Step 2 (Carve)
└── A prompt or an idea ──────────────────────────▶ Step 1 ─▶ Step 2 ─▶ Step 3
```

In an existing project, read the renderer first: engine, pixel scale, how sprites are drawn and sorted, which objects turn. Fit the stack into that renderer. Never add a second canvas or render pipeline.

## 1. Get a 4-view sheet

The sheet: one 1x4 row in the order TOP, SIDE, FRONT, BACK, on flat white, with clear gaps between views. TOP looks straight down, front pointing down. SIDE has the front pointing left. Same scale in all four.

Pick a tier:

- **Chunky retro:** 15-20 slices, about 25×48 px. Bold silhouettes, 3-4 px stripes, shown at 8-10x.
- **Detailed hi-bit:** 26-44 slices, 36×72 to 46×107 px. Holds vents, logos, spoked rims, glass reflections, raised spoilers.
- **Showcase / 1080p video:** 36-56 slices, 30×30 to 148×148 px, shown at 4-6x integer scale. Avoids chunky silhouette stepping and rotational wobble when tiny sprites are blown up to 7-9x on HD video. Architectural micro-details that read cleanly across 360° (dressed stone plinths, recessed 1-2 px window reveals with shutters/mullions, overhanging eaves/cornices, half-timbering or corner quoins, 2 px iron balcony railings, dormers, chimneys, flower boxes, roof moss, lantern posts, cliff tendrils) elevate buildings and dioramas without breaking palette discipline; sculpt hero architecture directly wit

## 이슈 (전체 2개, 열린 bug 라벨 0개, 최근 8개)
- [open] sprite-stacking has an online entry — anyone with a 4-view sheet can carve and spin a turntable righ (댓글 0, 2026-12-03)
- [closed] Optional step to share viewer.html at a link? (댓글 1, 2026-11-23)