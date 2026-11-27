# Phase 2 执行报告

## 体量对比

11 份 Markdown 从 38,407 字符缩至 17,552 字符，较本阶段起点缩减 **54.30%**，较总计划冻结基线缩减 **54.30%**。入口为 **3,886 字符、77 行**，低于 4,500 字符、140 行的上限。

重构前取 `5675eeb` 的 UTF-8 文本，行数按 Python `splitlines()` 统计。总计划冻结于 `d854a6d`，共 38,408 字符、733 行。Phase 1 已删除模板中的一行空白，因此本阶段起点少 1 字符、1 行。

| Skill 内相对路径 | 重构前字符 | 重构后字符 | 重构前行数 | 重构后行数 |
|---|---:|---:|---:|---:|
| `SKILL.md` | 13,585 | 3,886 | 192 | 77 |
| `assets/full-reading-template.md` | 2,416 | 1,015 | 53 | 53 |
| `references/algorithms.md` | 1,621 | 840 | 31 | 21 |
| `references/choices-and-waiting.md` | 1,810 | 1,365 | 42 | 31 |
| `references/figures-and-tables.md` | 2,951 | 1,181 | 76 | 32 |
| `references/first-read.md` | 1,795 | 912 | 66 | 29 |
| `references/formula-derivation.md` | 1,898 | 966 | 41 | 28 |
| `references/notation.md` | 1,423 | 575 | 28 | 14 |
| `references/reading-markdown.md` | 5,718 | 3,814 | 84 | 69 |
| `references/second-read-and-summary.md` | 3,760 | 1,945 | 79 | 57 |
| `references/structure-adaptation.md` | 1,430 | 1,053 | 40 | 34 |
| **总计** | **38,407** | **17,552** | **732** | **445** |

## 规则收敛与交付行为

- 入口按阅读节点加载指南。文件生命周期与格式集中在 `reading-markdown.md`，选择、计数与推进集中在 `choices-and-waiting.md`。模板展示完整骨架、符号表、跳转与六项总结。
- 每次写入后用 Phase 1 校验器检查 R01–R11，再复核覆盖、原文符号、证据归属与流程图。收尾启用 `--final`，并用 `--allow-skipped` 声明用户明确跳过的分组。
- 入口内置六条表达原则。已安装的 `anti-defensive-writing` 可按需增强表达，缺失时直接使用内置原则。
- 剩余阅读与答疑默认附快捷回复并等待明确确认。仅在宿主支持可中断异步等待或定时唤醒且用户未关闭自动推进时，才按实际发送时间执行 60 秒默认否。首次阅读的两项选择、结论替代或跳过、材料缺失与范围澄清均等待明确回复。

## 12 项学术与格式不变式

| # | 保留项 | 权威位置 |
|---:|---|---|
| 1 | 以确定版本为准，按可访问范围交付，区分作者主张、支持证据、讲解分析与待验证设想。 | [SKILL.md](../../../skills/staged-paper-reading/SKILL.md) § 核心不变式（版本与证据） |
| 2 | 使用论文原符号，保留字形与上下标，复杂子式保留或有依据地展开，新增讲解记号、别名与掩码仍属禁用。 | [SKILL.md](../../../skills/staged-paper-reading/SKILL.md) § 核心不变式（原文公式符号） |
| 3 | 每篇论文每个版本维护一份累计完整文件，固定 `reading_md_path`，逐阶段写入、校验后交付。 | [references/reading-markdown.md](../../../skills/staged-paper-reading/references/reading-markdown.md) § 文件生命周期、校验与交付 |
| 4 | 题名开场和三个固定 H1，英文 H2 连续编号。Fig、Table、Algorithm 使用四级标题及规范化附录编号。 | [references/reading-markdown.md](../../../skills/staged-paper-reading/references/reading-markdown.md) § 标题与编号 |
| 5 | 仅在文件中使用红色重点，完整包裹重点章节编号和题名或重点图表编号和冒号。两种载体禁用星标。 | [references/reading-markdown.md](../../../skills/staged-paper-reading/references/reading-markdown.md) § 聊天说明与阅读 Markdown、数学转换与强调隔离 |
| 6 | 聊天使用 `\(...\)` 与独立 `\[...\]`，文件使用 `$...$` 与独立 `$$`，数学位于强调之外。 | [references/reading-markdown.md](../../../skills/staged-paper-reading/references/reading-markdown.md) § 聊天说明与阅读 Markdown、数学转换与强调隔离 |
| 7 | 保留 H1、普通 H2、四级条目、表格及代码块各自的空行边界，表格内安全表达数学竖线。 | [references/reading-markdown.md](../../../skills/staged-paper-reading/references/reading-markdown.md) § 紧凑排版 |
| 8 | 原文页码、页数及范围仅供内部核对。交付用章节、公式号或图表号定位。 | [SKILL.md](../../../skills/staged-paper-reading/SKILL.md) § 核心不变式（原文定位） |
| 9 | 正文跳转命中唯一显式锚点。完整图表解读用文字，可编辑流程图有原文依据，渲染受限时仅附本地自绘降级图。 | [references/reading-markdown.md](../../../skills/staged-paper-reading/references/reading-markdown.md) § 正文跳转、可编辑流程图 |
| 10 | 第一次阅读保留题名与作者核实、逐句摘要及四要素、逐段结论及随结构适配的用户选择。 | [references/first-read.md](../../../skills/staged-paper-reading/references/first-read.md) § 标题与作者、摘要逐句精读、结论与比喻、[references/structure-adaptation.md](../../../skills/staged-paper-reading/references/structure-adaptation.md) § 结论判断 |
| 11 | 第二次阅读涵盖全部正文非实验部分、含实验章的全部正文算法，以及用户选中的全量图表与公式任务。 | [references/second-read-and-summary.md](../../../skills/staged-paper-reading/references/second-read-and-summary.md) § 第二次阅读、[references/algorithms.md](../../../skills/staged-paper-reading/references/algorithms.md) § 五步详解、[references/choices-and-waiting.md](../../../skills/staged-paper-reading/references/choices-and-waiting.md) § 两个正文选择与计数 |
| 12 | 通篇总结有六项固定评价。即使跳过剩余阅读，仍核对全部可访问证据并据实际深度交付。 | [references/second-read-and-summary.md](../../../skills/staged-paper-reading/references/second-read-and-summary.md) § 通篇总结 |

## 完整验收输出

所有命令均从仓库根目录运行。Git 快照采集于写入本报告前，记录当时的 11 份 skill 文档差异。

### 第 5 节原样 Python 结构断言（`python - <<'PY'`）

退出码 `0`。

```text
=== SIZE AUDIT ===
SKILL.md                                   3886 chars    77 lines
assets/full-reading-template.md            1015 chars    53 lines
references/algorithms.md                    840 chars    21 lines
references/choices-and-waiting.md          1365 chars    31 lines
references/figures-and-tables.md           1181 chars    32 lines
references/first-read.md                    912 chars    29 lines
references/formula-derivation.md            966 chars    28 lines
references/notation.md                      575 chars    14 lines
references/reading-markdown.md             3814 chars    69 lines
references/second-read-and-summary.md      1945 chars    57 lines
references/structure-adaptation.md         1053 chars    34 lines
TOTAL: 17552 chars across 11 files (target <= 21000)
page_files: ['SKILL.md']
adw_files: ['SKILL.md']
wait_files: ['SKILL.md', 'references/choices-and-waiting.md']
ALL PHASE 2 STRUCTURAL ASSERTIONS PASSED!
```

### `python -m unittest discover -s tests -v`

退出码 `0`。

```text
test_chat_mode_allows_chat_math_and_literal_currency (test_validate_reading_md.ValidateReadingMarkdownTests.test_chat_mode_allows_chat_math_and_literal_currency) ... ok
test_chat_mode_rejects_file_math_and_red_highlighting (test_validate_reading_md.ValidateReadingMarkdownTests.test_chat_mode_rejects_file_math_and_red_highlighting) ... ok
test_cli_returns_usage_error_for_missing_file_or_invalid_option (test_validate_reading_md.ValidateReadingMarkdownTests.test_cli_returns_usage_error_for_missing_file_or_invalid_option) ... ok
test_complete_file_passes_final_with_zero_issues (test_validate_reading_md.ValidateReadingMarkdownTests.test_complete_file_passes_final_with_zero_issues) ... ok
test_final_allows_repeated_and_comma_separated_skips (test_validate_reading_md.ValidateReadingMarkdownTests.test_final_allows_repeated_and_comma_separated_skips) ... ok
test_fix_converts_latex_math_after_currency_and_is_idempotent (test_validate_reading_md.ValidateReadingMarkdownTests.test_fix_converts_latex_math_after_currency_and_is_idempotent) ... ok
test_fix_leaves_unpaired_and_inline_display_delimiters (test_validate_reading_md.ValidateReadingMarkdownTests.test_fix_leaves_unpaired_and_inline_display_delimiters) ... ok
test_fix_preserves_formula_contents_code_currency_and_crlf (test_validate_reading_md.ValidateReadingMarkdownTests.test_fix_preserves_formula_contents_code_currency_and_crlf) ... ok
test_fix_preserves_mixed_newlines_in_protected_blocks (test_validate_reading_md.ValidateReadingMarkdownTests.test_fix_preserves_mixed_newlines_in_protected_blocks) ... ok
test_fix_reports_remaining_errors (test_validate_reading_md.ValidateReadingMarkdownTests.test_fix_reports_remaining_errors) ... ok
test_r01_frontmatter_metadata_and_template_residue (test_validate_reading_md.ValidateReadingMarkdownTests.test_r01_frontmatter_metadata_and_template_residue) ... ok
test_r02_group_names_order_and_final_requirements (test_validate_reading_md.ValidateReadingMarkdownTests.test_r02_group_names_order_and_final_requirements) ... ok
test_r03_secondary_heading_number_text_and_level (test_validate_reading_md.ValidateReadingMarkdownTests.test_r03_secondary_heading_number_text_and_level) ... ok
test_r04_fourth_level_shape_and_highlight_limit (test_validate_reading_md.ValidateReadingMarkdownTests.test_r04_fourth_level_shape_and_highlight_limit) ... ok
test_r05_anchor_and_link_integrity (test_validate_reading_md.ValidateReadingMarkdownTests.test_r05_anchor_and_link_integrity) ... ok
test_r06_currency_before_latex_and_grouped_inline_math (test_validate_reading_md.ValidateReadingMarkdownTests.test_r06_currency_before_latex_and_grouped_inline_math) ... ok
test_r06_file_math_delimiters_and_block_closure (test_validate_reading_md.ValidateReadingMarkdownTests.test_r06_file_math_delimiters_and_block_closure) ... ok
test_r06_multiline_inline_code_masks_an_isolated_display_delimiter (test_validate_reading_md.ValidateReadingMarkdownTests.test_r06_multiline_inline_code_masks_an_isolated_display_delimiter) ... ok
test_r06_numeric_leading_math_is_distinct_from_currency (test_validate_reading_md.ValidateReadingMarkdownTests.test_r06_numeric_leading_math_is_distinct_from_currency) ... ok
test_r07_allows_unframed_table_with_literal_pipe_in_first_cell (test_validate_reading_md.ValidateReadingMarkdownTests.test_r07_allows_unframed_table_with_literal_pipe_in_first_cell) ... ok
test_r07_math_pipes_and_table_width (test_validate_reading_md.ValidateReadingMarkdownTests.test_r07_math_pipes_and_table_width) ... ok
test_r08_cjk_emphasized_labels_can_touch_math (test_validate_reading_md.ValidateReadingMarkdownTests.test_r08_cjk_emphasized_labels_can_touch_math) ... ok
test_r08_emphasized_math_and_disallowed_markup (test_validate_reading_md.ValidateReadingMarkdownTests.test_r08_emphasized_math_and_disallowed_markup) ... ok
test_r08_flags_the_math_inside_emphasis_only (test_validate_reading_md.ValidateReadingMarkdownTests.test_r08_flags_the_math_inside_emphasis_only) ... ok
test_r09_compact_spacing_and_table_boundaries (test_validate_reading_md.ValidateReadingMarkdownTests.test_r09_compact_spacing_and_table_boundaries) ... ok
test_r10_page_locators_and_counts (test_validate_reading_md.ValidateReadingMarkdownTests.test_r10_page_locators_and_counts) ... ok
test_r11_allows_explicit_local_diagram_fallback (test_validate_reading_md.ValidateReadingMarkdownTests.test_r11_allows_explicit_local_diagram_fallback) ... ok
test_r11_mermaid_requires_a_diagram_type_and_closed_fence (test_validate_reading_md.ValidateReadingMarkdownTests.test_r11_mermaid_requires_a_diagram_type_and_closed_fence) ... ok
test_r11_missing_review_labels_warn_during_draft_and_error_in_final (test_validate_reading_md.ValidateReadingMarkdownTests.test_r11_missing_review_labels_warn_during_draft_and_error_in_final) ... ok
test_r11_original_images_require_removal (test_validate_reading_md.ValidateReadingMarkdownTests.test_r11_original_images_require_removal) ... ok
test_repository_example_passes_final_with_zero_issues (test_validate_reading_md.ValidateReadingMarkdownTests.test_repository_example_passes_final_with_zero_issues) ... ok
test_state_argument_accepts_readable_json (test_validate_reading_md.ValidateReadingMarkdownTests.test_state_argument_accepts_readable_json) ... ok

----------------------------------------------------------------------
Ran 32 tests in 16.158s

OK
```

### `python skills/staged-paper-reading/scripts/validate_reading_md.py examples/attention-is-all-you-need.md --final`

退出码 `0`。

```text
examples/attention-is-all-you-need.md: 0 error(s), 0 warning(s)
```

### `git status`

退出码 `0`。

```text
On branch refactor/v2-optimization
Your branch is up to date with 'origin/refactor/v2-optimization'.

Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   skills/staged-paper-reading/SKILL.md
	modified:   skills/staged-paper-reading/assets/full-reading-template.md
	modified:   skills/staged-paper-reading/references/algorithms.md
	modified:   skills/staged-paper-reading/references/choices-and-waiting.md
	modified:   skills/staged-paper-reading/references/figures-and-tables.md
	modified:   skills/staged-paper-reading/references/first-read.md
	modified:   skills/staged-paper-reading/references/formula-derivation.md
	modified:   skills/staged-paper-reading/references/notation.md
	modified:   skills/staged-paper-reading/references/reading-markdown.md
	modified:   skills/staged-paper-reading/references/second-read-and-summary.md
	modified:   skills/staged-paper-reading/references/structure-adaptation.md

no changes added to commit (use "git add" and/or "git commit -a")
```

### `git diff --stat`

退出码 `0`。

```text
 skills/staged-paper-reading/SKILL.md               | 221 +++++----------------
 .../assets/full-reading-template.md                |  46 ++---
 .../staged-paper-reading/references/algorithms.md  |  34 ++--
 .../references/choices-and-waiting.md              |  55 ++---
 .../references/figures-and-tables.md               |  82 ++------
 .../staged-paper-reading/references/first-read.md  |  73 ++-----
 .../references/formula-derivation.md               |  53 ++---
 skills/staged-paper-reading/references/notation.md |  28 +--
 .../references/reading-markdown.md                 | 143 ++++++-------
 .../references/second-read-and-summary.md          |  98 ++++-----
 .../references/structure-adaptation.md             |  54 +++--
 11 files changed, 300 insertions(+), 587 deletions(-)
```

### `git diff --check`

退出码 `0`。

```text

```

### `python skills/staged-paper-reading/scripts/validate_reading_md.py skills/staged-paper-reading/assets/full-reading-template.md --final`

退出码 `0`。

```text
skills/staged-paper-reading/assets/full-reading-template.md: 0 error(s), 0 warning(s)
```
