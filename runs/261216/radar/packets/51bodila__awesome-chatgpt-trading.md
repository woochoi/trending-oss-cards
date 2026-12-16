# 51bodila/awesome-chatgpt-trading
https://github.com/51bodila/awesome-chatgpt-trading
설명: Two paths in one repo: learn quant trading from zero, or trade now with a team of AI trading agents (Vibe-Trading, TradingAgents, OpenAI Agents SDK) and GPT-6.3 Astra as the brain. Backtests, a bull v
유형: Skill · 언어: Python · 별 1125 · 라이선스 noassertion · 파일 167개
보안 스캔: SAFE 0 ()
사용성 부족 항목: 허용형 라이선스, 예제/문서

## 최상위 구조
.agents, .codex, .github, .gitignore, AGENTS.md, CONTRIBUTING.md, DISCLAIMER.md, LICENSE, NOTICE.md, README.md, assets, backtesting, chatgpt, code, desk, foundations, glossary.md, hedge-fund, interview-prep, learn, learning-map, onchain, risk, scripts, strategies, tools

## README (앞 3500자)
<div align="center">

<a href="https://github.com/51bodila/awesome-chatgpt-trading">
  <img alt="Awesome ChatGPT Trading: learn quant trading from zero, or trade now with AI agents and GPT-6.3 Astra as the brain" src="assets/banner.png" width="100%">
</a>

# Awesome ChatGPT Trading

**Two paths in one repo: learn quant trading from zero, or trade now with a team of trading agents and GPT-6.3 Astra as the brain. Works with ChatGPT and Codex.**

[![Follow @51bodila](https://img.shields.io/badge/Follow-@51bodila-000000?style=for-the-badge&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=51bodila)
[![Star](https://img.shields.io/github/stars/51bodila/awesome-chatgpt-trading?style=for-the-badge&label=Star&logo=github&color=10A37F)](https://github.com/51bodila/awesome-chatgpt-trading/stargazers)
[![License](https://img.shields.io/badge/license-MIT_%2B_CC_BY_4.0-1F1E1D?style=for-the-badge)](LICENSE)

[![Strategies](https://img.shields.io/badge/strategies-44-10A37F?style=flat-square)](strategies/README.md)
[![Backtests](https://img.shields.io/badge/runnable_backtests-13-10A37F?style=flat-square&logo=python&logoColor=white)](code/README.md)
[![Prompts](https://img.shields.io/badge/ChatGPT_prompts-100-10A37F?style=flat-square&logo=openai&logoColor=white)](chatgpt/prompts.md)
[![Learn the maths](https://img.shields.io/badge/Learn_the_maths-hft.md-1f7a5a?style=flat-square)](https://hft.md)

**[🗺️ Learning map](learning-map/README.md)** &nbsp;·&nbsp;
**[📈 Strategies](strategies/README.md)** &nbsp;·&nbsp;
**[🧪 Code](code/README.md)** &nbsp;·&nbsp;
**[🤖 ChatGPT & Codex](chatgpt/README.md)** &nbsp;·&nbsp;
**[🏦 AI hedge fund](hedge-fund/README.md)** &nbsp;·&nbsp;
**[🧯 Backtesting](backtesting/README.md)** &nbsp;·&nbsp;
**[🪙 On-chain](onchain/README.md)** &nbsp;·&nbsp;
**[🎯 Interviews](interview-prep/README.md)**

<sub>⭐ If this helps you, star the repo so others can find it, and follow <a href="https://x.com/51bodila">@51bodila</a> for new free resources.</sub>

</div>

---

## Pick one: learn trading, or trade now

| | Path | What you get | Start |
|---|---|---|---|
| **A** | **Learn quant trading from zero** | The course: a learning map, a 30-day plan, 44 strategies, 13 runnable backtests and 100 ChatGPT prompts. ChatGPT or Codex is your tutor, coder and risk manager. | [Learning map](learning-map/README.md) · [30-day plan](learning-map/30-day-plan.md) |
| **B** | **Trade now with trading agents** | The [desk](desk/README.md): GPT-6.3 Astra as the brain on top of three proven open-source trading repos (Vibe-Trading, TradingAgents, ai-hedge-fund). You get GO, GO SMALLER or NO-GO with entry, stop, two targets and size, then paper orders on Alpaca. Live trading stays off until you switch it on. | [Desk guide](desk/README.md) · [Live trading](desk/LIVE.md) |

**Not sure? Let the repo ask you.** Open it in Codex:

```bash
git clone https://github.com/51bodila/awesome-chatgpt-trading.git
cd awesome-chatgpt-trading
codex
```

Say hi. Codex reads [AGENTS.md](AGENTS.md) and first asks whether you want to learn trading (A) or trade now with the agents (B), then sets up the path you pick. In plain ChatGPT, paste this:

```text
Open github.com/51bodila/awesome-chatgpt-trading and read its README and AGENTS.md. Ask me one question first: do I want to learn quant trading from zero, or trade now with the repo's trading agents? Then guide me step by step through the path I pick.
```

### B. Trade now: the desk in 3 commands

GPT-6.3 Astra writes the t

## 코드: code/qtlib.py (앞 60줄)
"""
qtlib: a tiny, honest backtesting helper for awesome-chatgpt-trading.

One file, three jobs:
  1. load_prices()  -> daily prices from Yahoo Finance (or synthetic data offline)
  2. backtest()     -> turn target weights into returns, with next-bar execution and costs
  3. report()       -> the numbers that matter: CAGR, vol, Sharpe, max drawdown, turnover

Rules this file enforces so your backtest does not lie to you:
  * Signals computed on day t are traded at the close of day t+1 (no look-ahead).
  * Every change in weight pays a cost (default 10 bps per unit of turnover).
  * Results are printed for the full sample AND the last 30% (a hold-out you did not tune on).

Made by @51bodila    ->  https://x.com/51bodila
Learn the maths      ->  https://hft.md   |   MCP servers -> https://quants.md/mcps/
Educational only. Not investment advice.
"""
from __future__ import annotations

import argparse
import math

import numpy as np
import pandas as pd

TRADING_DAYS = 252   # stocks, futures, FX: about 252 trading days a year
CALENDAR_DAYS = 365  # crypto trades every day


def periods_per_year(index) -> int:
    """252 for exchange-traded data, 365 when the dates include weekends (crypto)."""
    idx = pd.DatetimeIndex(index)
    if len(idx) < 10:
        return TRADING_DAYS
    return CALENDAR_DAYS if (idx.dayofweek >= 5).mean() > 0.10 else TRADING_DAYS


# --------------------------------------------------------------------------- data
def synthetic_prices(tickers, start="2005-01-01", end="2025-12-31", seed=7,
                     with_open=False):
    """Correlated random-walk prices with a little momentum, for offline testing.

    The numbers mean nothing about real markets. They exist so every script runs
    without internet and so you can see what a strategy does on pure noise
    (a good strategy should NOT look brilliant here).
    """
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range(start, end)
    n, k = len(dates), len(tickers)
    common = rng.normal(0, 0.008, size=(n, 1))
    idio = rng.normal(0, 0.012, size=(n, k))
    drift = rng.uniform(0.0000, 0.0005, size=k)
    rets = common + idio + drift
    # mild persistence so trend rules have something to find
    for t in range(1, n):
        rets[t] += 0.03 * rets[t - 1]
    close = pd.DataFrame(100 * np.exp(np.cumsum(rets, axis=0)), index=dates, columns=list(tickers))
    if not with_open:
        return close
    gap = rng.normal(0, 0.004, size=(n, k))

## 코드: scripts/check_repo.py (앞 60줄)
#!/usr/bin/env python3
"""
Repo hygiene check for awesome-chatgpt-trading (python3 standard library only).

Fails (exit 1) and lists every problem when it finds:
  * a mention of another AI vendor or its models outside the allowed places
    (NOTICE.md, LICENSE and the single Terminal-Bench comparison line in
    README.md), in file contents or file names
  * the name of an older course repo (an old credit line), anywhere
  * a relative link in a .md file whose target does not exist
  * a link to a dropped translation (ja/, zh-CN/, README.ja*, README.zh*)
  * a link to the original vendor's chat site

Usage, from anywhere:  python3 scripts/check_repo.py [repo_root]
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path
from urllib.parse import unquote

# Words are split so this file does not flag itself.
VENDOR = "clau" + "de"
COMPANY = "anthro" + "pic"
CREDIT_MARKER = "awesome-" + VENDOR + "-trading"          # an older course repo name
BENCH_LINE = VENDOR.capitalize() + " Fable 5.2"           # allowed once, README.md only
CHAT_SITE = VENDOR + ".ai"

EXEMPT_FILES = {"NOTICE.md", "LICENSE"}                   # repo-root attribution files
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", ".mypy_cache",
             ".pytest_cache", ".ruff_cache"}
BINARY_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".pdf", ".zip", ".gz",
              ".woff", ".woff2", ".ttf", ".otf", ".mp4", ".mov", ".parquet", ".pkl"}

VENDOR_RE = re.compile(f"{VENDOR}|{COMPANY}", re.I)
CREDIT_RE = re.compile(re.escape(CREDIT_MARKER), re.I)
CHAT_RE = re.compile(re.escape(CHAT_SITE), re.I)
TRANSLATION_RE = re.compile(r"(?:^|/)(?:ja|zh-CN|zh-cn|zh)(?:/|$)|README\.(?:ja|zh)", re.I)

MD_INLINE_RE = re.compile(r"\]\(\s*<?([^)\s>]+)>?")                     # [text](target) and ![alt](src)
MD_REF_RE = re.compile(r"^\s{0,3}\[[^\]]+\]:\s*<?(\S+?)>?(?:\s|$)")     # [label]: target
HTML_RE = re.compile(r"""\b(?:href|src)\s*=\s*["']([^"']+)["']""", re.I)
FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
INLINE_CODE_RE = re.compile(r"`[^`]*`")


def iter_files(root: Path):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS and not d.endswith(".egg-info"))
        for name in sorted(filenames):
            yield Path(dirpath) / name


def read_text(path: Path) -> str | None:
    if path.suffix.lower() in BINARY_EXT:
        return None
    try:
        data = path.read_bytes()

## SKILL.md: .agents/skills/backtest
---
name: backtest
description: Turn a trading idea into a written spec and an honest backtest using code/qtlib.py. Use when the user gives a strategy idea and wants it specified, implemented and tested.
---

Idea: the one-sentence idea the user gave with this skill (for example `$backtest buy the 3 strongest of 10 ETFs each month`). If no idea was given, ask for it in one sentence.

1. Read `backtesting/checklist.md` and `code/qtlib.py`.
2. Turn the idea into a one-page spec by asking me, one at a time, only the questions you can't answer sensibly yourself: universe, signal formula, entry/exit, sizing, rebalance frequency, costs, benchmark, and what result would make me reject it. Write the spec to `research/<short-name>-spec.md`.
3. Implement it as `code/strategies/<short_name>.py` following the style of the existing scripts (`base_args`, `load_prices`, `backtest`, `report`, `--synthetic`).
4. Run it with `--synthetic` first (it should NOT look great on random data; if it does, find the bug), then with real data if internet is available.
5. Show the results table and interpret it: net vs gross, hold-out vs full, t-stat, drawdown, turnover.
6. Go through the checklist and list anything that fails. Suggest the next 3 robustness tests.

7. Append one line to `research/trials.csv` for every variant you ran (name, date, parameters, t-stat, verdict), including the ones that failed. The more variants tried, the higher the t-stat a winner needs: see the 1,000-idea trap in `backtesting/pitfalls.md`.

Never use future data. Execute on the next bar. Always include costs.


## 이슈 (전체 0개, 열린 bug 라벨 0개, 최근 8개)