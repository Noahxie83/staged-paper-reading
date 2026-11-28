<p align="center">
  <img src="assets/cover.png" alt="Staged Paper Reading: structured ML and algorithm paper reading with Quick/Standard/Full-Auto modes, mandatory body Algorithm walkthroughs, deterministic R01-R12 checks, and one cumulative Markdown record" width="100%">
</p>

<p align="center">
  <strong>Read papers thoroughly. Keep every complete explanation in one cumulative Markdown file.</strong><br>
  A staged paper-reading skill for ML architecture, optimization, and algorithm papers
</p>

<p align="center">
  <a href="README.md">简体中文</a> · <strong>English</strong> · <a href="CHANGELOG.md">Changelog</a> · <a href="LICENSE">MIT License</a> · <a href="https://github.com/Noahxie83">Noah Xie</a>
</p>

<p align="center">
  <a href="#workflow"><img src="assets/nav-workflow-en.svg" alt="Workflow" width="144" height="42"></a>
  <a href="#start"><img src="assets/nav-start-en.svg" alt="Quick Start" width="144" height="42"></a>
  <a href="#notes"><img src="assets/nav-notes-en.svg" alt="Examples" width="144" height="42"></a>
  <a href="#files"><img src="assets/nav-files-en.svg" alt="File Map" width="144" height="42"></a>
</p>

<p align="center">
  <img src="assets/highlights-en.svg" alt="Four v2 pillars: 3 reading modes, arXiv .tex first acquisition, R01-R12 deterministic checks with Sidecar state, and zero external dependencies" width="100%">
</p>

Works with local PDFs, arXiv URLs/IDs, web links, or raw text. It walks through Title, Abstract, and Conclusion first, builds a focused notation table before close-reading the non-experiment body and every body `Algorithm`, and finishes with a 6-point evidence-grounded review. Every stage, Q&A round, and optional read-only code check appends to **one cumulative Markdown note** (default output in Simplified Chinese; switches to English or any requested language on demand), tracked by an external Sidecar JSON state and checked automatically by pure Python standard-library scripts.

---

<a id="workflow"></a>

## Workflow

<p align="center">
  <img src="assets/workflow.svg" alt="Three main stages: First Time, Second Time, and Overall Review across Quick, Standard, and Full-Auto reading modes" width="100%">
</p>

<p align="right"><a href="assets/reading-flow.svg">View animated Chinese flow →</a></p>

### Three Reading Modes

Defaults to **`Standard`**, switchable anytime and persisted via [reading_state.py](skills/staged-paper-reading/scripts/reading_state.py) (`--mode`). Full rules live in [reading-modes.md](skills/staged-paper-reading/references/reading-modes.md).

| Mode | `--mode` | Best For | Scope & Interaction Cadence |
| :--- | :--- | :--- | :--- |
| **Standard (default)** | `standard` | Full close reading & lasting study notes | Three main stages + optional remaining read & Q&A; pauses after `First Time` for figure/formula choices, writes `Second Time` incrementally |
| **Quick** | `quick` | Fast triage before committing to deep reading | `# First Time` only (with `## 4.Key Figure & Screening Verdict` covering 1 core figure + verdict); **upgrades in place** to `Standard` with zero renumbering |
| **Full-Auto** | `full_auto` | Uninterrupted end-to-end complete notes | Skips routine stage pauses at **full reading depth**; still writes incrementally, runs `R01`–`R12` checks, and protects undecided >5-item choices |

### Key Capabilities

| Stage / Capability | Core Contract | Reference |
| :--- | :--- | :--- |
| **Tiered Acquisition** | Pin the exact paper version; prefer **arXiv `.tex` source → native PDF page view → on-demand local page render** to avoid formula/symbol corruption | [source-acquisition.md](skills/staged-paper-reading/references/source-acquisition.md) · [fetch_arxiv_source.py](skills/staged-paper-reading/scripts/fetch_arxiv_source.py) |
| **First Time** | Title & verifiable author notes, sentence-by-sentence abstract + 4 elements, paragraph-level conclusion (or structure adaptation), and bounded analogy | [first-read.md](skills/staged-paper-reading/references/first-read.md) · [structure-adaptation.md](skills/staged-paper-reading/references/structure-adaptation.md) |
| **Two Independent Choices** | Separate body counts for figures/tables and equations (incl. experiments, excl. appendices); `1–5` defaults to yes, `>5` or uncertain always awaits explicit input | [choices-and-waiting.md](skills/staged-paper-reading/references/choices-and-waiting.md) |
| **Second Time** | `## 1.Notation & Parameters` first, then incremental close reading of all non-experiment body sections, **all body Algorithms (incl. experiments)**, and selected full figure/formula deep dives | [notation.md](skills/staged-paper-reading/references/notation.md) · [second-read-and-summary.md](skills/staged-paper-reading/references/second-read-and-summary.md) · [algorithms.md](skills/staged-paper-reading/references/algorithms.md) |
| **Optional Q&A & Code Check** | Explicit confirmation by default (optional 60s async timeout only when host supports interruptible wakeup); optional **read-only 6-dimension check** against official code repos | [figures-and-tables.md](skills/staged-paper-reading/references/figures-and-tables.md) · [formula-derivation.md](skills/staged-paper-reading/references/formula-derivation.md) · [code-verification.md](skills/staged-paper-reading/references/code-verification.md) |
| **Overall Review & Validation** | Cross-check all accessible evidence (including skipped experiments), append 6-point synthesis, and pass `R01`–`R12` checks with `--final --state` | [reading-markdown.md](skills/staged-paper-reading/references/reading-markdown.md) · [validate_reading_md.py](skills/staged-paper-reading/scripts/validate_reading_md.py) |

---

<a id="start"></a>

## Quick Start

### 1. Install (Zero External Dependencies)

Copy the entire [skills/staged-paper-reading](skills/staged-paper-reading/) directory—keeping **`scripts/`**, **`references/`**, and **`assets/`**—into your agent's skills directory (for example `.codex/skills/staged-paper-reading/`, `.claude/skills/staged-paper-reading/`, or `.gemini/config/skills/staged-paper-reading/`).

> [!TIP]
> **Ready out of the box**: 6 anti-defensive technical writing rules are built directly into [SKILL.md](skills/staged-paper-reading/SKILL.md#内置写作原则); installing [anti-defensive-writing](https://github.com/Kiterlin/anti-defensive-writing) is optional. All scripts use **Python 3.10+ stdlib only** and degrade gracefully when Python or file tools are unavailable.

### 2. Example Prompts

```text
# Standard staged reading (English output requested)
$staged-paper-reading Read this paper with me in English, starting from First Time.

# Quick triage → in-place upgrade to Standard + read-only official code check
$staged-paper-reading Use Quick mode to screen arXiv 1706.03762v7 and tell me if it is worth a deep read.
Worth reading — upgrade in place to Standard and continue with Second Time.
Cross-check the paper against the official repo https://github.com/owner/repo (read-only) for algorithm and hyperparameter differences.

# Full-Auto end-to-end pass
$staged-paper-reading Use Full-Auto mode: close-read all non-experiment body sections, explain all body figures and equations, skim appendices, and finish with Overall Review.
```

### 3. Local Validation & Offline Regression Suite

```bash
# Validate any cumulative reading Markdown (final gate)
python skills/staged-paper-reading/scripts/validate_reading_md.py "<reading.md>" --final

# Inspect Sidecar state summary for cross-session recovery
python skills/staged-paper-reading/scripts/reading_state.py show --reading-md "<reading.md>"

# Run all 6 offline regression checks (77 unit tests + 17 R01–R12 fixtures)
python evals/run_eval_checks.py
```

---

<a id="notes"></a>

## Examples

Both published format snippets pass `validate_reading_md.py --final` with **0 errors and 0 warnings** (demonstrating structure, original paper notation, anchor jumps, and prose-first walkthroughs). To guarantee consistent rendering across Obsidian, GitHub, and web publishing platforms, reading notes explain architectures and dataflows using **pure prose, LaTeX math, and Markdown tables**—never Mermaid flowcharts or embedded images (enforced by `R11`):

| Example Snippet | What It Demonstrates |
| :--- | :--- |
| **[Attention Is All You Need](examples/attention-is-all-you-need.md)** | Focused notation table, prose walkthrough of the Encoder–Decoder flow, original Eq. (1) without invented helper symbols, `## 8.Figure & Table` anchor links |
| **[Denoising Diffusion Probabilistic Models](examples/algorithm-snippet.md)** | `## 3.Algorithms` dedicated walkthrough (`Algorithm1:` Training & `Algorithm2:` Sampling), exact DDPM notation, intra-file jumps |

<p align="center">
  <img src="examples/assets/ddpm-algorithms.svg" alt="DDPM Algorithm 1 (Training) and Algorithm 2 (Sampling) overview diagram" width="100%">
</p>

<p align="center"><sub>Note: The graphic above is a README showcase illustration only; generated reading notes strictly follow <code>R11</code> (no Mermaid blocks or embedded images) for universal cross-platform rendering.</sub></p>

---

<a id="files"></a>

## File Map

All runtime assets live inside `skills/staged-paper-reading/` (1 entrypoint, 1 template, 12 on-demand references, 3 zero-dependency Python scripts):

| Group | File | Purpose |
| :--- | :--- | :--- |
| **Entry & Template** | [SKILL.md](skills/staged-paper-reading/SKILL.md) | Entrypoint, core invariants, built-in writing principles, state machine & 1-level-deep router |
| | [full-reading-template.md](skills/staged-paper-reading/assets/full-reading-template.md) | Cumulative Markdown skeleton (passes `--final` cleanly) |
| **Stdlib Scripts** | [validate_reading_md.py](skills/staged-paper-reading/scripts/validate_reading_md.py) | Deterministic `R01`–`R12` format, math, anchor, page-ban & state-coverage validator + safe `--fix` |
| | [reading_state.py](skills/staged-paper-reading/scripts/reading_state.py) | Sidecar JSON state CLI (`init`/`show`/`update`/`upsert-item`/`check-coverage`) |
| | [fetch_arxiv_source.py](skills/staged-paper-reading/scripts/fetch_arxiv_source.py) | Version-pinned arXiv `.tex` fetcher with Tar-Slip protection, `--dry-run`, and main/macro discovery |
| **Offline Evals** | [evals/run_eval_checks.py](evals/run_eval_checks.py) | One-command offline regression harness ([evals/cases.json](evals/cases.json), 17 fixtures, 77 unit tests) |
| **Release Notes** | [CHANGELOG.md](CHANGELOG.md) | Release changelog (v2.1.0, v2.0.1, v2.0.0, v0.2.0) |

<details>
<summary><strong>Expand all 12 on-demand reference guides (references/)</strong></summary>

| File | Purpose |
| :--- | :--- |
| [reading-modes.md](skills/staged-paper-reading/references/reading-modes.md) | `Quick` / `Standard` / `Full-Auto` modes, in-place upgrade, undecided-choice guard |
| [source-acquisition.md](skills/staged-paper-reading/references/source-acquisition.md) | Version pinning & 3-tier acquisition (arXiv `.tex` → PDF page view → local render) |
| [first-read.md](skills/staged-paper-reading/references/first-read.md) | Title, authors, sentence-level abstract & 4 elements, conclusion walkthrough |
| [choices-and-waiting.md](skills/staged-paper-reading/references/choices-and-waiting.md) | Body counting rules, two independent choices, explicit confirmation & optional async timeout |
| [notation.md](skills/staged-paper-reading/references/notation.md) | Focused pre-reading notation & parameters table |
| [second-read-and-summary.md](skills/staged-paper-reading/references/second-read-and-summary.md) | Incremental body close reading, remaining skim, iterative Q&A & 6-point review |
| [algorithms.md](skills/staged-paper-reading/references/algorithms.md) | Mandatory line/block walkthrough for every body Algorithm (incl. experiments) |
| [figures-and-tables.md](skills/staged-paper-reading/references/figures-and-tables.md) | Full body figure/subfigure & table analysis |
| [formula-derivation.md](skills/staged-paper-reading/references/formula-derivation.md) | Stepwise equation derivation & honest handling of definitions/empirical fits/unproved claims |
| [code-verification.md](skills/staged-paper-reading/references/code-verification.md) | Optional read-only 6-dimension cross-check against official code repositories |
| [structure-adaptation.md](skills/staged-paper-reading/references/structure-adaptation.md) | Handling missing conclusions, theory papers, surveys, and interleaved method/eval sections |
| [reading-markdown.md](skills/staged-paper-reading/references/reading-markdown.md) | Single cumulative file lifecycle, Sidecar integration, formatting, math conversion & validation |

</details>

---

## Attribution & License

Adapted from `paper-reading` in Academic Research Skills (original author **weed**, v1.0.0, MIT). Original license notice preserved in [LICENSE](LICENSE) and `skills/staged-paper-reading/LICENSE`.
