# walidboulanouar/freefall
https://github.com/walidboulanouar/freefall
설명: The #1 open-source alternative to OpenAI Skydive. Talk, it clicks. Voice + screen agent for macOS that works with any model.
유형: 프로젝트 · 언어: Python · 별 8406 · 라이선스 mit · 파일 593개
보안 스캔: 해당 없음 None ()
사용성 부족 항목: CLAUDE.md/AGENTS.md, 이슈 과부하 아님

## 최상위 구조
.env.example, .github, .gitignore, BENCHMARKS.md, CONTRIBUTING.md, LICENSE, Makefile, README.md, SECURITY.md, app, assets, benchmarks, clients, docs, protocol, pyproject.toml, scripts, src, tests

## README (앞 3500자)
<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/freefall-logo-dark.png">
    <source media="(prefers-color-scheme: light)" srcset="assets/freefall-logo-light.png">
    <img src="assets/freefall-logo-light.png" alt="Freefall" width="320">
  </picture>
</h1>

<p align="center">
  <a href="https://github.com/walidboulanouar/freefall/actions/workflows/ci.yml"><img src="https://github.com/walidboulanouar/freefall/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue" alt="License: MIT"></a>
  <img src="https://img.shields.io/badge/macOS-14%2B-black?logo=apple" alt="macOS 14 or later">
</p>

<p align="center"><b>The #1 open-source alternative to OpenAI Skydive. Talk, it clicks.</b></p>

<p align="center">
  <img src="assets/freefall-hook-talk-small.gif" alt="Freefall in motion: you say what you want, and the Freefall companion flies to the right spot on screen and does it." width="420">
</p>

Freefall is a voice and screen agent for macOS that works with any model: OpenAI, Anthropic, Google Gemini, OpenRouter or a model running on your own machine. It streams your screen and your voice, starts acting while you are still talking, and hands quick judgments to a fast decision model so the big model only plans.

## Install

macOS 14 or later. Windows and Linux are in preview: a Windows MSI (not signed yet) and a Linux AppImage are on the [releases page](https://github.com/walidboulanouar/freefall/releases).

<p>
  <a href="https://github.com/walidboulanouar/freefall/releases/latest/download/Freefall-macOS.dmg"><img src="https://img.shields.io/badge/Download-Freefall%20for%20macOS-black?style=for-the-badge&logo=apple" alt="Download Freefall for macOS (DMG)"></a>
</p>

One line in Terminal (checks the SHA-256 before it installs anything, no sudo):

```bash
curl -fsSL https://walidboulanouar.github.io/freefall/install.sh | sh
```

Homebrew is not published yet. Use the one-line installer or the DMG above.

From source (needs the Command Line Tools, `xcode-select --install`, no Xcode, and Python 3.11+ or [uv](https://docs.astral.sh/uv/)):

```bash
git clone https://github.com/walidboulanouar/freefall && cd freefall
make app                      # Python brain in .venv + Freefall.app, one command
open app/build/Freefall.app
```

**First open of the DMG.** Freefall is not signed with an Apple Developer ID yet, so macOS blocks the first open:

1. Drag Freefall to Applications and open it once. macOS says it cannot check it.
2. Open System Settings > Privacy & Security and click **Open Anyway** (on macOS 14 you can instead right-click the app and choose **Open**).

Once is enough. The one-line installer skips this step: it checks the download against the release's `SHA256SUMS` first and only then clears the quarantine flag on Freefall.app.

The app starts its own brain. Onboarding asks for three permissions, lets you pick a model and paste its key (saved in your login Keychain), tells you plainly what it will send and to whom (see [What leaves your computer](#what-leaves-your-computer)), then runs a **dry run**: Freefall plans steps on your real screen and shows where it would act, and clicks nothing. No key yet? Pick **Demo**, a scripted model that needs no key and no network.

To try the same demo from the command line, run `freefall run --provider fake:demo --decider local --text hi`. If the demo's usual click falls outside the scree

## 코드: scripts/bench_speed.py (앞 60줄)
"""Speed benchmark: from the end of speech to what the user sees.

    .venv/bin/python scripts/bench_speed.py                 # 30 runs per scenario, seed 1
    .venv/bin/python scripts/bench_speed.py --runs 5 --scenario search
    PYTHONPATH=/other/checkout/src .venv/bin/python scripts/bench_speed.py --label before

No microphone, no screen, no model, no network. Each run plays a spoken
request from tests/fixtures/voice-bench (committed WAVs made with macOS
`say`) through the brain's real wire: the
binary PCM path a client mic uses, then `input.audio.end`. The brain is the
real Hub, Session, Brain and safety gate in this process. The speech-to-text,
the planner (fake:scripted) and the decider (fake) are stand-ins with fixed,
seeded latencies, and the client is a simulated FixtureApp (a search
field, a Search button and a result label, rendered with PIL), so every number
is a property of Freefall's own pipeline under those stated latencies, not of
any model or Mac.

Clocks, all on the client, measured from the end of speech (the last voiced
20 ms frame of the WAV, as it was sent):

  endpoint     the client said the utterance ended (input.audio.end)
  feedback     the first thing the overlay can show for this request: a
               status label, a pointer target, ink, a confirmation or a
               written answer
  pointer      the first feedback that shows where an action will land (a
               target the overlay can fly to, or ink)
  action       the client acknowledged the first command that acts
               (click, type, press, scroll, ...)
  answer       the first written answer (`say`)
  done         the task's final state reached the client

The end of speech is found with an energy endpoint (audio/vad.py, the
hands-free path) run over the same chunks the client sends. `--endpoint
release:MS` instead releases the talk keys MS after the end of speech, the
push-to-talk path.

Every random choice (simulated latency jitter, background noise) comes from
`--seed`, so two runs of the same command and brain print the same table up to
event-loop scheduling noise.
"""

from __future__ import annotations

import argparse
import array
import asyncio
import json
import os
import platform
import random
import shutil
import struct
import subprocess
import sys
import time
import uuid
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path


## 코드: scripts/dmg_brain.py (앞 60줄)
"""Build helper for Freefall.dmg: the bundled brain, its signature, the notary plan.

Called by scripts/build_dmg.sh; each step is a subcommand so it can be run
and tested on its own:

    python3 scripts/dmg_brain.py fetch  --cache DIR            download + verify the pinned runtime
    python3 scripts/dmg_brain.py stage  --app APP --cache DIR  runtime + pinned brain into APP/Contents/Resources/brain
    python3 scripts/dmg_brain.py sign   --app APP [--identity ID]  sign the brain inside out, then the app
    python3 scripts/dmg_brain.py plan                          which release steps the environment allows
    python3 scripts/dmg_brain.py lock                          regenerate scripts/brain-lock.txt (needs uv)
    python3 scripts/dmg_brain.py leaks  --app APP              fail if the build root or home folder is inside APP

The runtime is a relocatable CPython from python-build-standalone, pinned by
exact release, version and SHA-256 below. The brain's dependencies are the
exact pins in pyproject.toml, installed from scripts/brain-lock.txt with
--require-hashes --no-deps from PyPI only; staging fails if the lock and the
pins differ. Nothing here uploads anything; notarization runs only from
build_dmg.sh and only when its credentials are set.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import plistlib
import re
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------- the pin
# Bump deliberately: change all four together (the release's SHA256SUMS has
# the checksum), then rebuild and run scripts/check_dmg.sh.
RUNTIME = {
    "python": "3.13.18",
    "release": "20261124",
    "asset": "cpython-3.13.18+20261124-aarch64-apple-darwin-install_only_stripped.tar.gz",
    "sha256": "296f0903cccda15a5c9d3d8393cd2204718aeffd9b095a00f812d75c7b1c0967",
}
RUNTIME_URL = (
    "https://github.com/astral-sh/python-build-standalone/releases/download/"
    f"{RUNTIME['release']}/{RUNTIME['asset'].replace('+', '%2B')}"
)

LOCK = ROOT / "scripts" / "brain-lock.txt"  # every wheel the brain installs, by SHA-256
INDEX_URL = "https://pypi.org/simple"
BRAIN_DIR = "Contents/Resources/brain"  # inside Freefall.app
PY_REL = "python/bin/python3"  # inside BRAIN_DIR; BrainLaunch.swift uses the same path
PY_MINOR = ".".join(RUNTIME["python"].split(".")[:2])

# Parts of the runtime the brain never uses: GUI toolkits, test suites,
# headers, the static library, installers, and their command-line tools.
PRUNE_STDLIB = [
    "test",

## 이슈 (전체 96개, 열린 bug 라벨 0개, 최근 8개)
- [open] Compare first-click accuracy and latency on the same synthetic frames across planners (댓글 0, 2026-12-16)
- [open] the brain is not working (댓글 0, 2026-12-16)
- [open] macOS: let the app-managed brain use the planner selected in config.toml (댓글 0, 2026-12-16)
- [open] Windows MSI build fails when the checkout or CARGO_HOME path contains spaces (댓글 0, 2026-12-16)
- [open] linux: a run whose first capture sent no frame exits 0 and says nothing (댓글 1, 2026-12-16)
- [open] CASK: brew install not working, attempts non-existing repository (댓글 1, 2026-12-16)
- [open] Resume interrupted saved routines without repeating acknowledged actions (댓글 2, 2026-12-16)
- [open] Plan with a Cursor subscription, and refuse until tool lockdown is proven (댓글 2, 2026-12-16)