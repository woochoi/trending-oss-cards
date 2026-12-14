# mikutyan4/P-Accept
https://github.com/mikutyan4/P-Accept
설명: Calibrated paper acceptance probability & positioning for top AI conferences (ICLR, NeurIPS, ICML) with zero-shot transfer to architecture venues — blind peer-anchored ranking, local Web GUI, and Code
유형: Skill · 언어: Python · 별 846 · 라이선스 mit · 파일 215개
보안 스캔: SAFE 7 (Excessive Agency×1)
사용성 부족 항목: CLAUDE.md/AGENTS.md

## 최상위 구조
.agents, .gitignore, CONTRIBUTING.md, DATA_SOURCES.md, LICENSE, MANIFEST.in, METHODOLOGY_PLAN.md, README.md, README_CN.md, RESULTS.md, configs, data, docs, examples, experiments, figures, main_idea.md, pyproject.toml, results, scripts, setup.py, src, tests

## README (앞 3500자)
<div align="center">

# P-Accept v3.0

### Know where your AI paper really stands — *before* you wait 6 months for reviews.

**Blind, peer-anchored acceptance probability & positioning for top AI conferences (`ICLR`, `NeurIPS`, `ICML`, `CVPR`, `ACL`) — and technically works for *any* peer-reviewed conference or journal (`ISCA`, `ASPLOS`, `MICRO`, `HPCA`, `OSDI`, `SOSP`, `CHI`, `CCS`, or any custom venue).**

[English](README.md) · [简体中文](README_CN.md) · [**Technical Report (PDF)**](docs/P_Accept_Technical_Report.pdf) · [**Example Review Report (PDF)**](examples/example_report_ICLR2025_Oral.pdf)

[![Version](https://img.shields.io/badge/version-v3.0-0f172a.svg)](pyproject.toml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-1d4ed8.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/license-MIT-0d9488.svg)](LICENSE)
[![Technical Report](https://img.shields.io/badge/Technical%20Report-v3.0%20PDF-dc2626.svg)](docs/P_Accept_Technical_Report.pdf)
[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-Codex%20%C2%B7%20Claude%20%C2%B7%20Gemini%20%C2%B7%20Cursor-15803d.svg)](#1-use-directly-with-your-ai-agent-recommended)

</div>

---

![P-Accept At-a-Glance Benchmark Results](figures/hero_summary.png)

> *Full methodology, three-verifier Oracle analysis, v3.0 Stage-2 Best-Paper plateau standing, calibration theory, ablations, and multi-model benchmarks (`GPT-6.2-Sol`, `GPT-6.2-Astra`, `GPT-6.3-Astra`, `Gemini 4 Neon`) are in the **[P-Accept v3.0 Technical Report (PDF)](docs/P_Accept_Technical_Report.pdf)**.*

---

## How It Works & Why It Transfers to Any Venue

Asking an LLM to *"rate my paper 1–10"* in isolation fails because different models have wildly different harshness scales (**2+ point gaps** on identical papers), *"this is my draft"* cues trigger sycophancy or over-correction, and raw scores ignore real conference acceptance bars.

**P-Accept solves this by reframing review as a blind, peer-anchored comparison:** because your draft is ranked directly against ~10 real accepted papers from your target venue's previous year, model harshness cancels out and the relative standing naturally transfers across disciplines—even to closed-review venues with no public rejected papers, using only the venue's historical acceptance rate $\pi_v$.

![How P-Accept Works](figures/workflow_overview.png)

- **Built-In Preset Conference Catalog (Preset-First Same-Field Fetching):** Ships a compact, metadata-only catalog of **36 top conferences / 55,787 verified accepted main-track papers** (`data/presets/`: `ICLR`, `NeurIPS`, `ICML`, `COLM`, `AAAI`, `CVPR`, `ICCV`, `ECCV`, `ACL`, `EMNLP`, `KDD`, `ISCA`, `ASPLOS`, `MICRO`, `HPCA`, `DAC`, `OSDI`, `SOSP`, `SIGMOD`, `CHI`, `CCS`, `MICCAI`). Just pass your target venue and year—P-Accept **searches the preset catalog locally first** via TF-IDF (excluding self-matches and balancing Poster/Spotlight/Oral tiers), downloads the top-10 verified open-access PDFs directly (with exact-title arXiv resolution for ACM/IEEE & OpenReview papers, falling back to OpenAlex only for custom venues), and *then* locks into strict offline mode. If fewer than 10 public PDFs exist for a paywalled venue, P-Accept prints the exact closest preset paper titles & DOIs for `--refs-dir` rather than substituting off-topic papers.
- **Zero-Leak Blinding & Cohort Equalization:** Cryptographically shuffles candidate and peers into identical opaque slots (`Paper_01..Paper_N`, `doc_01..doc_N/page_m*.jpg`) and auto

## 코드: setup.py (앞 60줄)
"""Build hook that ships the repository data trees inside the wheel.

Project metadata lives in pyproject.toml; this file only customises
``build_py`` so a non-editable install (wheel, ``pip install git+...``)
contains the configs, preset catalogs and Agent Skill that the code reads at
runtime.  They are copied into ``p_accept/_bundled/`` preserving their
repository-relative layout, where ``p_accept.resources.bundled_path`` finds
them.  Editable installs keep reading the checkout directly.
"""

from __future__ import annotations

import shutil
from pathlib import Path

from setuptools import setup
from setuptools.command.build_py import build_py

# Repository-relative trees the installed package needs at runtime.
BUNDLED_TREES = (
    Path("configs"),
    Path("data") / "presets",
    Path(".agents") / "skills" / "p-accept",
)


class BuildPyWithBundledData(build_py):
    def run(self) -> None:
        super().run()
        root = Path(__file__).resolve().parent
        bundled_root = Path(self.build_lib) / "p_accept" / "_bundled"
        for tree in BUNDLED_TREES:
            source = root / tree
            if not source.is_dir():
                raise FileNotFoundError(f"bundled data tree missing from checkout: {tree}")
            shutil.copytree(
                source,
                bundled_root / tree,
                dirs_exist_ok=True,
                ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
            )


setup(cmdclass={"build_py": BuildPyWithBundledData})


## 코드: experiments/paper_content.py (앞 60줄)
"""Full-length HTML generator for the P-Accept Technical Report.

Generates a clean single-column academic technical report (US Letter, 1.0in top/bottom,
1.5in left/right, 5.5in text width, 10pt Nimbus Roman, pure booktabs tables, native MathML
display equations, and full-width 5.5in figures).

Exposes ``build_full_iclr_html(fig_dir: Path) -> str`` for compilation via headless Chromium
into ``docs/P_Accept_Technical_Report.pdf``.
"""

from __future__ import annotations

import base64
from pathlib import Path


def _embed_figure(fig_dir: Path, filename: str) -> str:
    """Return a base64 data URI for an SVG or PNG figure in ``fig_dir``.

    Falls back to a matching ``.png`` if an ``.svg`` is absent, or to an inline
    placeholder SVG if neither exists during dry-run import checks.
    """
    path = fig_dir / filename
    if not path.exists() and path.suffix.lower() == ".svg":
        alt = path.with_suffix(".png")
        if alt.exists():
            path = alt
    if not path.exists():
        placeholder = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="550" height="190">'
            '<rect width="100%" height="100%" fill="#fafafa" stroke="#888" stroke-dasharray="4 3"/>'
            f'<text x="275" y="98" font-family="serif" font-size="12" text-anchor="middle" fill="#444">'
            f'Figure pending: {filename}</text></svg>'
        ).encode("utf-8")
        return "data:image/svg+xml;base64," + base64.b64encode(placeholder).decode("ascii")

    raw = path.read_bytes()
    b64 = base64.b64encode(raw).decode("ascii")
    ext = path.suffix.lower()
    if ext == ".svg":
        mime = "image/svg+xml"
    elif ext in (".jpg", ".jpeg"):
        mime = "image/jpeg"
    else:
        mime = "image/png"
    return f"data:{mime};base64,{b64}"


def _iclr_css() -> str:
    """Return clean academic technical report CSS styling."""
    return """
  @page {
    size: letter;
    margin: 1.0in 1.5in 1.0in 1.5in;
    @top-left {
      content: "P-Accept Technical Report.";
      font-family: "Nimbus Roman", "Liberation Serif", "Times New Roman", serif;
      font-size: 9pt;
      color: #000000;
      border-bottom: 0.5pt solid #000000;

## SKILL.md: .agents/skills/p-accept
---
name: p-accept
description: >-
  Estimate a research paper's calibrated acceptance probability P(Accept) at a
  target academic conference (ICLR, NeurIPS, ICML, ISCA, ASPLOS, MICRO, HPCA,
  CVPR, ACL, OSDI, SOSP, MICCAI, etc.) using blind, offline, peer-anchored comparative
  ranking against ~10 prior-year accepted papers. Trigger whenever the user asks
  to estimate acceptance probability, predict whether a paper will get accepted,
  benchmark a draft against a venue's bar, or run a blind peer-anchored review.
---

# P-Accept v3.0: Calibrated Paper Acceptance Verification

Estimate a manuscript's **calibrated acceptance probability $P(\text{Accept})$** at any target academic venue by eliminating the three failure modes of naive LLM-as-a-Reviewer:
1. **Model Scoring Bias** → neutralized via **Peer-Anchored Comparative Ranking** against $K=10$ same-field prior-year accepted papers plus **Direct Full-Paper Advocate + Skeptic Pairwise Verification** against 3 stratified accepted anchors (`#2 / #5 / #8`).
2. **Ownership & Sycophancy Bias** → eliminated via **Strict Blind Preprocessing** (70k full-paper text + blind-masked interior page montages stripping Page 0, headers/footers, author blocks, venues, copyright, awards, URLs, and terminal sections) + **Strict Offline Isolation** (zero web search / zero external lookups).
3. **Uncalibrated Probability Distributions & Cross-Venue Noise** → grounded via an **OpenReview-Calibrated Bayesian Prior-Odds + Arbuzov et al. (2026) Venue Review-Noise Model** reporting de-noised **Oracle Consensus Merit $P(\text{Accept})$** alongside the noisy Single-Shot Committee Lottery $P_{\text{1-shot}}$.

---

## MANDATORY PROTOCOL — DO NOT MODIFY WITHOUT EXPLICIT USER PERMISSION

AI agents executing this skill **MUST** follow the Standard Protocol verbatim. The CLI enforces these rules programmatically (exiting with code `2` on any unauthorized deviation) and stamps a tamper-visible **Protocol Compliance Receipt** onto Page 1 of every PDF, Markdown, and JSON report.

**Standard Protocol Requirements (all required by default):**
- **Reference Pool Size:** **`K >= 10`** unique, valid (`>= 4` pages) accepted papers from the target venue's prior year (never duplicate PDFs, never include the candidate).
- **Same-Field Relevance:** **`--ref-selection topic_matched`** — you MUST actively search for and select **same-field** prior-year accepted papers matching the candidate's subfield (validated by TF-IDF relevance audit).
- **Full Pipe

## 이슈 (전체 24개, 열린 bug 라벨 0개, 최근 8개)
- [open] An older preset catalog is used silently and labelled as the prior year (댓글 0, 2026-12-14)
- [open] SKILL.md fetch-refs commands select peers without topic ranking (댓글 0, 2026-12-14)
- [open] Opaque model aliases reuse cached scores after the underlying model changes (댓글 0, 2026-12-14)
- [open] Blinding keeps Outstanding Paper, Best Student Paper and Young Scientist awards (댓글 0, 2026-12-14)
- [open] Should the receipt read STANDARD PROTOCOL VERIFIED when vision was off? (댓글 0, 2026-12-14)
- [open] Rebuilding the preset catalog deletes the MICCAI files and drops award names (댓글 0, 2026-12-14)
- [open] ICML, NeurIPS and CVPR 2024 catalogs list 12 award papers as oral or poster (댓글 0, 2026-12-14)
- [open] Stage 2 finds no oral peers when the prior-year catalog does not exist yet (댓글 0, 2026-12-14)