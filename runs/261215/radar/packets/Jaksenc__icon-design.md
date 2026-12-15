# Jaksenc/icon-design
https://github.com/Jaksenc/icon-design
설명: One icon skill for Claude Code, Codex, and Cursor. Match your app's icons or draw crisp custom sets from scratch.
유형: Skill · 언어: Python · 별 810 · 라이선스 mit · 파일 79개
보안 스캔: CAUTION 22 (Dangerous Code Execution×5, MCP Least Privilege×1)
사용성 부족 항목: 

## 최상위 구조
.agents, .claude-plugin, .codex-plugin, .cursor-plugin, .githooks, .github, .gitignore, AGENTS.md, CODING_STANDARDS.md, GLOSSARY.md, LICENSE, README.md, assets, docs, evals, plugin.json, scripts, skills, tests

## README (앞 3500자)
<img src="assets/icon.svg" width="52" height="52" alt="Icon Design icon">

# Icon Design

A single skill for working with product icons in Claude Code, Codex, and Cursor.

Ask your agent to match the icons your app already uses, fix an off-center toolbar icon, audit a folder of SVGs, or draw a fresh set from scratch. It checks the result beside text at UI sizes on light and dark backgrounds before handing it back.

![20 icons generated with Icon Design on light and dark backgrounds](assets/showcase.png)

*20 original icons drawn from a one-word-per-icon prompt: 16 px at 1.25 px stroke, 24 px at 1.5 px stroke, and optical filled variants.*

## Install

### Quick install (Claude Code, Codex, Cursor, and more)

```bash
npx skills add Jaksenc/icon-design -g
```

Drop `-g` if you only want it in the current project.

### Cursor (no terminal needed)

Open **Settings → Plugins**, paste `https://github.com/Jaksenc/icon-design`, and click **Install**.

<details>
<summary>More install options (Claude Code plugin, Codex plugin, Cursor CLI, local checkout)</summary>

#### Claude Code

Inside Claude Code (2.1.275+):

```text
/plugin install icon-design --marketplace Jaksenc/icon-design
```

From a terminal (2.1.292+):

```bash
claude plugin install icon-design --marketplace Jaksenc/icon-design
```

Older versions:

```bash
claude plugin marketplace add Jaksenc/icon-design
claude plugin install icon-design@icon-design
```

[Claude Code plugin docs](https://code.claude.com/docs/en/plugins/install#add-a-marketplace-and-install-in-one-command)

#### Codex

```bash
codex plugin marketplace add Jaksenc/icon-design
codex plugin add icon-design@icon-design
```

[Codex plugin docs](https://learn.chatgpt.com/docs/developer-commands?surface=cli#codex-plugin)

#### Cursor CLI and Teams

- **Cursor Agent CLI**: run `agent plugin marketplace add https://github.com/Jaksenc/icon-design.git`, open `/plugin`, switch to **Marketplace**, and install **Icon Design**.
- **Teams and Enterprise**: import `https://github.com/Jaksenc/icon-design` under **Dashboard → Plugins & MCPs → Team Marketplaces**.

#### Agent Plugins 1.0.0 and local checkout

Point your client at the [root manifest](plugin.json), or run from a local clone:

| Client | Local setup |
| --- | --- |
| Claude Code | `claude --plugin-dir .` |
| Codex | `codex plugin marketplace add .` then `codex plugin add icon-design@icon-design` |
| Cursor | Copy to `~/.cursor/plugins/local/icon-design`, or run `agent --plugin-dir .` |

</details>

## What to ask

Once installed, just describe what you need in plain English. The skill triggers automatically.

**In an existing codebase** (Lucide, Heroicons, Radix, Material Symbols, SF Symbols, Phosphor, or custom SVGs):

- *"Add a custom icon for shift handoff that matches our Lucide icons."*
- *"Why does the play icon in this toolbar look off-center? Fix it."*
- *"Audit `src/icons` for dark-mode bugs, opaque white cutouts, and stroke mismatches."*
- *"Pick a clearer icon for 'share externally' from our current library."*

**Starting from scratch:**

- *"Draw 16 px and 24 px icons for Home, Copy, Save, and Archive."*
- *"Create filled active states for these sidebar icons that match the outline weight."*
- *"Turn this sketch into a clean SVG that fits our icon rules."*

## How it works

1. **Checks your app first.** Before drawing anything, it inspects your icon package, wrapper component, and neighbor SVGs. It reuses what already exists and matches the rendered stroke wid

## 코드: evals/grade.py (앞 60줄)
"""Grade audited run records without calling any model or renderer."""

import argparse
from collections import defaultdict
from html.parser import HTMLParser
import importlib.util
import json
import math
from pathlib import Path
import posixpath
import re
import shutil
from statistics import median
import sys
import tempfile
import xml.etree.ElementTree as ET


HERE = Path(__file__).resolve().parent
TASKS = json.loads((HERE / "tasks.json").read_text(encoding="utf-8"))
SUITES = {"core": "tasks.json", "hillclimb": "hillclimb-tasks.json", "codebase": "codebase-tasks.json"}
FAMILIES = ("codex", "claude", "gemini")
ARMS = ("baseline", "rewrite")
ICON_SKILL = "skills/icon-design"
ICON_ENTRYPOINT = f"{ICON_SKILL}/SKILL.md"
HOST_SKILL_PATH = re.compile(r"(?:^|/)(?:\.(?:agents|claude|codex)/skills|\.gemini/config/skills)(?:/|$)")
PLUGIN_CACHE_ROOT = re.compile(r"(?:^|/)plugins/cache/[^/]+/icon-design/[^/]+$")


def path_list(run, key):
    paths = run.get(key)
    if not isinstance(paths, list) or any(not isinstance(path, str) or not path.strip() for path in paths):
        raise ValueError(f"{key} must be an array of nonempty path strings")
    return paths


def skill_path(path):
    if not path.startswith("skills/"):
        root, separator, suffix = path.rpartition("/skills/")
        if not separator or not (root == HERE.parent.as_posix() or PLUGIN_CACHE_ROOT.search(root)):
            return None
        path = f"skills/{suffix}"
    if path.startswith(f"{ICON_SKILL}/"):
        return path


def check_skill_opens(paths):
    opened, failures = set(), set()
    for raw in paths:
        raw_path = raw.replace("\\", "/")
        path = posixpath.normpath(raw_path)
        skill = skill_path(path)
        is_entrypoint = posixpath.basename(path).casefold() == "skill.md"
        if (HOST_SKILL_PATH.search(raw_path) or HOST_SKILL_PATH.search(path)
                or (is_entrypoint and skill != ICON_ENTRYPOINT)
                or ("/skills/" in f"/{path}" and skill is None)):
            failures.add(f"external skill opened: {raw}")
        elif skill:
            opened.add(skill)
    return opened, failures

## 코드: evals/compare_sheet.py (앞 60줄)
"""Build a blinded Review sheet from two folders of SVGs."""

import argparse
from html import escape
import json
from pathlib import Path
import random
import re
from secrets import token_hex
from string import Template
import sys
import xml.etree.ElementTree as ET

from blind import HOST_PATH, RUN_LABEL, SVG_GEOMETRY
from grade import ICON_TOOL, SUITES, fixture_directory, icon_label, load_suite, local_file, named_size


ARM_NAMES = ("baseline", "candidate")
THEMES = ("Light", "Dark")
PRIVATE_WORDS = re.compile(r"(?<![^\W_])(?:candidate|main|branch)(?![^\W_])", re.I)
IDENTITY_PATTERNS = (HOST_PATH, RUN_LABEL, PRIVATE_WORDS)
SVG_METADATA = {f"{{{ICON_TOOL.NS}}}{tag}" for tag in ("title", "desc")}
ENLARGED_SIZE = 64

PAGE = Template("""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>$title · Review sheet</title>
<style>
  * { box-sizing: border-box }
  html, body { margin: 0; background: transparent }
  body { color: var(--foreground, #20232a); font: 14px/1.5 var(--font-sans, system-ui, sans-serif) }
  .page { max-width: 1500px; margin: auto; padding: 4px 0 }
  p, h1, h2, h3, h4 { margin: 0 }
  h1 { font-size: 22px; line-height: 1.25 }
  h2 { font-size: 16px }
  h3 { font-size: 13px; margin-block: 12px 6px }
  h4 { font-size: 12px; margin-bottom: 6px }
  .kicker { margin-bottom: 2px; font-size: 12px; color: var(--muted-foreground, #535965) }
  .squint-label { display: inline-block; margin: 10px 0 8px; font-size: 13px; font-weight: 600; cursor: pointer }
  .measure, .glyph-card { margin-block: 10px; background: var(--card, #ffffff); color: var(--card-foreground, #20232a);
    border: 1px solid var(--border, #d7d9df); border-radius: var(--radius, 10px); padding: 12px }
  .glyph-card > h3 { margin-block: 0 8px; overflow-wrap: anywhere }
  .arms, .samples { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px }
  .theme { min-width: 0; padding: 8px 10px; border: 1px solid #d7d9df;
    border-radius: 6px; background: #ffffff; color: #20232a }
  .dark { background: #191919; color: #f4f5f7; border-color: #2f3239 }
  .theme + .theme { margin-top: 6px }
  .samples .theme { margin: 0; padding: 8px 10px; display: grid; gap: 6px; align-content: start }
  .theme-name, .diagnostic-size { display: block; font-size: 11px; margin-bottom: 2px; opacity: .75 }
  .toolbar { display: flex; flex-wrap: wrap; gap: 12px; align-items: center; padding: 4px 6px }
  .use-glyph { display: inline-flex; gap: 6px; align-items: center; min-height: 24px; font-size: 12px; line-height: 1.25 }
  .toolbar .use-glyph { flex: none; min-width: 0; max-width: 100%; position: relative }
  .toolbar svg, .diagnostic svg { max-width: 100%; height: auto }
  .fixture-divider::before { content: ""; position: absolute; inset-block: 2px; left: -6px;
    border-left: 1px solid currentColor; opacity: .22 }
  .missing-glyph { display: grid; place-items: center; border: 1px dashed currentColor; line-height: 1 }
  svg { display: block; flex: none }

## SKILL.md: skills/icon-design
---
name: icon-design
description: Work with existing icon systems or create and deliver a custom family. Use for requests like “add a custom icon matching Lucide,” “fix misaligned toolbar icons,” “audit inconsistent SVGs,” “pick a better icon for sharing,” or “trace this screenshot or logo into SVG.”
---

# Icon Design

## Start with the host system and scope

Identify the outcome and the first open decision. Preserve established choices.
Check the host package, `<Icon>` wrapper, assets, and tokens before choosing a Glyph.

1. **Reuse** the host set for standard Concepts. Honor existing Bindings.
2. **Use the authoritative source** when the Glyph exists as a design export or repo asset.
3. **Draw a custom match** for a gap. Match the host geometry, paint, and wrapper.

For a new family, start with family rules and a Calibration specimen.
For brand marks, favicons, cursors, or sprites, follow the [asset boundaries](references/choose-a-symbol.md#adjacent-symbols).

## Read the required references before acting

Read the single primary reference for the task before acting.
Open a second reference only when another decision is genuinely open. Count linked references within this limit.
Skip unused rows. Skip System decisions, Choose a symbol, and Delivery when icon names, canvas rules, and output paths are already given.

| Decision or task | Reference |
| --- | --- |
| Decide if an icon helps, choose a Concept or Metaphor, or check adjacent asset boundaries | [Choose a symbol](references/choose-a-symbol.md) |
| Match or reconstruct a supplied reference 1:1 | [Reference matching](references/reference-matching.md) |
| Integrate, align, or debug an icon in a live screen or control | [Interface integration](references/interface-design.md) |
| Establish, infer, or change family rules or a Calibration specimen | [System decisions](references/system-decisions.md) |
| Explore visual character | [Design principles](references/design-principles.md) |
| Draw a new or host-matched SVG, cutout, variant, or token-based or multi-tone Glyph | [Vector construction](references/vector-construction.md) |
| Edit an existing Glyph or diagnose its weight, bounds, or fit in a squint comparison | [Optical review](references/optical-review.md) |
| Run a read-only review, codebase SVG audit, or Visual pass | [Review loop](references/review-loop.md) |
| Package Exports, check a Manifest, or plan a compatible migration | [Delivery](references/delivery.md) |

## Verify and reply

For a de

## 이슈 (전체 0개, 열린 bug 라벨 0개, 최근 8개)