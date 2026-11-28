# Changelog

All notable changes to `staged-paper-reading` are documented in this file.

## [2.2.1] - 2026-11-29

### Figure/Table Inventory Status Tables Removed
- Removed the inline figure/table checklist table template (`顺序 | 原编号或名称 | 类型 | 章节或图表定位 | 子图 | 状态`) from `skills/staged-paper-reading/references/figures-and-tables.md` and clarified in `references/reading-markdown.md` that coverage inventories and progress status live exclusively in the Sidecar JSON state.
- Extended `R01` in `skills/staged-paper-reading/scripts/validate_reading_md.py` to reject figure/table inventory status tables inside reading notes, with matching unit tests in `tests/test_validate_reading_md.py`.

## [2.2.0] - 2026-11-29

### Standalone Notation & Parameters Section Removed
- Removed the mandatory `## 1.Notation & Parameters` pre-reading table step and deleted `skills/staged-paper-reading/references/notation.md` (now 11 on-demand reference files); symbols and parameters remain strictly faithful to original paper notation and are explained inline where they first appear or in formula derivations.
- Added structured prose guidance in `references/reading-markdown.md` for multi-stage architectures and iterative flows (phase labels + numbered steps + `→` chains).
- Updated `R03` in `skills/staged-paper-reading/scripts/validate_reading_md.py` to reject standalone `Notation & Parameters` headings under `# Second Time`, while keeping `reading_state.py` schema v1 backwards-compatible with existing sidecar files.
- Renumbered `# Second Time` sections across `full-reading-template.md`, both examples, fixtures, `README.md`, `README.en.md`, and workflow SVGs.

## [2.1.0] - 2026-11-28

### Flowchart Generation Removed (Cross-Renderer Reliability)
- Removed the Mermaid / self-drawn flowchart generation step from `skills/staged-paper-reading/references/reading-markdown.md` (`## 文字表达与禁图规则`) to eliminate cross-platform rendering breakage between Obsidian and web publishing engines; reading notes now explain architectures and dataflows cleanly in prose and tables.
- Updated `R11` in `skills/staged-paper-reading/scripts/validate_reading_md.py` to reject `mermaid` code fences and all embedded images in reading files, and removed `--allow-diagram-img` along with Mermaid-specific syntax checks.
- Updated `examples/attention-is-all-you-need.md`, `tests/test_validate_reading_md.py`, `README.md`, and `README.en.md` accordingly, and removed obsolete `examples/assets/transformer-flow.{svg,png}` flowchart previews.

## [2.0.1] - 2026-11-28

### Mermaid Flowchart & LaTeX Guidance
- Updated `skills/staged-paper-reading/references/reading-markdown.md` with structured Mermaid diagram rules: use `subgraph` to separate offline/training vs. online iterative phases, keep vertical depth compact against container clipping, maintain a single termination-gated main loop (with dashed edges for secondary data references), use `$$...$$` with `\lt` for LaTeX math inside node labels (banning single `$`), and keep `subgraph` titles / edge labels free of `$$...$$` and HTML tags.
- Extended `R11` Mermaid validation in `skills/staged-paper-reading/scripts/validate_reading_md.py` to reject single-dollar `$...$` math inside Mermaid blocks and warn on `$$...$$` in `subgraph` titles or edge labels, with matching unit tests in `tests/test_validate_reading_md.py`.

## [2.0.0] - 2026-11-28

### Architecture & Token Efficiency
- Consolidated scattered formatting, lifecycle, and workflow constraints into Single Source of Truth (SSOT) references with 1-level-deep links from `SKILL.md`.
- Reduced `skills/staged-paper-reading/SKILL.md` from 13,585 chars (192 lines) to **4,329 chars (80 lines)** (-68.1% chars), and reduced total runtime Markdown across the original 11 files by **-49.1%** (overall 14-file runtime Markdown is 24,819 chars, -35.4% vs v1).
- Decoupled external `anti-defensive-writing` hard dependency by embedding 6 concise technical writing principles directly in `SKILL.md` (external skill remains optional).
- Upgraded remaining-read / Q&A pacing to **explicit confirmation with quick replies by default**, limiting 60-second auto-timeout to hosts with interruptible async wakeup.

### Deterministic Tooling & Execution Mechanics (Python 3.10+ Stdlib)
- Added `skills/staged-paper-reading/scripts/validate_reading_md.py`: deterministic `R01`–`R12` format, math-delimiter, emphasis-isolation, table-pipe, page-ban, anchor-integrity, and Sidecar coverage checks plus safe `--fix` repair.
- Added `skills/staged-paper-reading/scripts/reading_state.py`: external Sidecar JSON state CLI (`init`, `show`, `update`, `upsert-item`, `check-coverage`) with cross-platform file locking and atomic writes, keeping reading Markdown free of frontmatter.
- Added `skills/staged-paper-reading/scripts/fetch_arxiv_source.py` and `references/source-acquisition.md`: version-pinned arXiv `.tex` source fetching with Tar-Slip / symlink / Windows reserved-name guards, offline `--dry-run`, and main/macro `.tex` discovery.
- Formalized incremental module-by-module writing for `Second Time` to prevent long-output degradation.

### Reading Experience & Verification
- Added `references/reading-modes.md`: `Standard` (default), `Quick` triage with in-place upgrade to `Standard`, and `Full-Auto` end-to-end mode with undecided-choice guards.
- Added `references/code-verification.md`: optional read-only 6-dimension comparison against official paper repositories with strict paper-vs-code attribution.
- Added offline regression suite `evals/` (`cases.json` covering 6 key scenarios, 17 valid/invalid fixtures covering `R01`–`R12`, `evals/run_eval_checks.py`) and 77 offline unit tests under `tests/`.
- Aligned `examples/attention-is-all-you-need.md` with original Eq. (1) notation (removing invented helper symbols) and added `examples/algorithm-snippet.md` demonstrating DDPM `Algorithm 1` & `Algorithm 2`.
- Refreshed repository presentation with bilingual `README.md` / `README.en.md`, unified editorial SVG diagrams, and GitHub Actions CI.

## [0.2.0] - 2026-10-28

- Made detailed walkthrough of every body `Algorithm` (including experimental sections) mandatory in `Second Time` with intra-file anchor links.
- Enforced strict original-paper notation preservation (prohibiting invented helper symbols or aliases).
- Simplified workflow to three main stages (`First Time`, `Second Time`, `Overall Review`) writing cumulatively into one complete reading Markdown file (retiring legacy `First Time Part 2` and separate concise notes).
