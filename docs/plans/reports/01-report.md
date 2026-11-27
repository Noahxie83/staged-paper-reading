# Phase 1 执行报告

## 改动文件

- `skills/staged-paper-reading/scripts/validate_reading_md.py` 新增基于 Python 标准库的 R01–R11 校验器，支持文件及聊天格式、终稿检查、文本及 JSON 诊断和 `--fix`。
- `tests/test_validate_reading_md.py` 新增 28 项 `unittest` 测试，覆盖各条规则、CLI、修复与仓库样例。
- `examples/attention-is-all-you-need.md` 补齐题名和作者解读，对齐原文公式 (1)、因果掩码、循环网络描述、Mermaid 连线、图表间距及六项总结标签。作者脚注和公式说明已对照 [NeurIPS 论文原文](https://proceedings.neurips.cc/paper/7181--attention-is-all-you-need.pdf)。
- `skills/staged-paper-reading/assets/full-reading-template.md` 删除原第 25 行的多余空行。
- `docs/plans/reports/01-report.md` 记录本阶段改动与实测输出。

## 实现边界

- 校验先识别围栏、独立公式和行内代码，再检查标题、链接、数学与排版。附录图 `FigA1:` 支持 `figa1` 以及本阶段测试指定的 `fig1-appendix`，链接文本中的编号仍须匹配可见标题。
- 文件模式修复成对且能保持公式内容的聊天数学定界符。聊天模式的修复保留聊天定界符。两种模式均可清理冗余空白，保留代码、公式块内容、Markdown 硬换行及原有换行字节。发生改动时，以无 BOM 的 UTF-8 原子替换原文件并重新校验。
- 明确标注为自绘的本地 SVG 或 PNG 默认产生警告。`--allow-diagram-img` 放行符合条件的本地图，外链和有原图或截图标记的嵌入仍报错。图片来源依据路径和标注判断。
- Mermaid 检查围栏闭合和首个非空行的图类型。`--state` 在本阶段仅提供 JSON 可读性提示。
- 第 5 节验收在 Linux 上以 Python 3.12.3 执行。两份 Python 文件均通过 Python 3.10 语法检查。

## 第 5 节验收

以下命令在仓库根目录执行，退出码均为 `0`。Git 输出记录于写入本报告前，当时新增的脚本和测试已标记为待添加，便于统计完整的实现改动。

### `python -m unittest discover -s tests -v`

```text
test_chat_mode_allows_chat_math_and_literal_currency (test_validate_reading_md.ValidateReadingMarkdownTests.test_chat_mode_allows_chat_math_and_literal_currency) ... ok
test_chat_mode_rejects_file_math_and_red_highlighting (test_validate_reading_md.ValidateReadingMarkdownTests.test_chat_mode_rejects_file_math_and_red_highlighting) ... ok
test_cli_returns_usage_error_for_missing_file_or_invalid_option (test_validate_reading_md.ValidateReadingMarkdownTests.test_cli_returns_usage_error_for_missing_file_or_invalid_option) ... ok
test_complete_file_passes_final_with_zero_issues (test_validate_reading_md.ValidateReadingMarkdownTests.test_complete_file_passes_final_with_zero_issues) ... ok
test_final_allows_repeated_and_comma_separated_skips (test_validate_reading_md.ValidateReadingMarkdownTests.test_final_allows_repeated_and_comma_separated_skips) ... ok
test_fix_leaves_unpaired_and_inline_display_delimiters (test_validate_reading_md.ValidateReadingMarkdownTests.test_fix_leaves_unpaired_and_inline_display_delimiters) ... ok
test_fix_preserves_formula_contents_code_currency_and_crlf (test_validate_reading_md.ValidateReadingMarkdownTests.test_fix_preserves_formula_contents_code_currency_and_crlf) ... ok
test_fix_preserves_mixed_newlines_in_protected_blocks (test_validate_reading_md.ValidateReadingMarkdownTests.test_fix_preserves_mixed_newlines_in_protected_blocks) ... ok
test_fix_reports_remaining_errors (test_validate_reading_md.ValidateReadingMarkdownTests.test_fix_reports_remaining_errors) ... ok
test_r01_frontmatter_metadata_and_template_residue (test_validate_reading_md.ValidateReadingMarkdownTests.test_r01_frontmatter_metadata_and_template_residue) ... ok
test_r02_group_names_order_and_final_requirements (test_validate_reading_md.ValidateReadingMarkdownTests.test_r02_group_names_order_and_final_requirements) ... ok
test_r03_secondary_heading_number_text_and_level (test_validate_reading_md.ValidateReadingMarkdownTests.test_r03_secondary_heading_number_text_and_level) ... ok
test_r04_fourth_level_shape_and_highlight_limit (test_validate_reading_md.ValidateReadingMarkdownTests.test_r04_fourth_level_shape_and_highlight_limit) ... ok
test_r05_anchor_and_link_integrity (test_validate_reading_md.ValidateReadingMarkdownTests.test_r05_anchor_and_link_integrity) ... ok
test_r06_file_math_delimiters_and_block_closure (test_validate_reading_md.ValidateReadingMarkdownTests.test_r06_file_math_delimiters_and_block_closure) ... ok
test_r06_multiline_inline_code_masks_an_isolated_display_delimiter (test_validate_reading_md.ValidateReadingMarkdownTests.test_r06_multiline_inline_code_masks_an_isolated_display_delimiter) ... ok
test_r06_numeric_leading_math_is_distinct_from_currency (test_validate_reading_md.ValidateReadingMarkdownTests.test_r06_numeric_leading_math_is_distinct_from_currency) ... ok
test_r07_allows_unframed_table_with_literal_pipe_in_first_cell (test_validate_reading_md.ValidateReadingMarkdownTests.test_r07_allows_unframed_table_with_literal_pipe_in_first_cell) ... ok
test_r07_math_pipes_and_table_width (test_validate_reading_md.ValidateReadingMarkdownTests.test_r07_math_pipes_and_table_width) ... ok
test_r08_emphasized_math_and_disallowed_markup (test_validate_reading_md.ValidateReadingMarkdownTests.test_r08_emphasized_math_and_disallowed_markup) ... ok
test_r09_compact_spacing_and_table_boundaries (test_validate_reading_md.ValidateReadingMarkdownTests.test_r09_compact_spacing_and_table_boundaries) ... ok
test_r10_page_locators_and_counts (test_validate_reading_md.ValidateReadingMarkdownTests.test_r10_page_locators_and_counts) ... ok
test_r11_allows_explicit_local_diagram_fallback (test_validate_reading_md.ValidateReadingMarkdownTests.test_r11_allows_explicit_local_diagram_fallback) ... ok
test_r11_mermaid_requires_a_diagram_type_and_closed_fence (test_validate_reading_md.ValidateReadingMarkdownTests.test_r11_mermaid_requires_a_diagram_type_and_closed_fence) ... ok
test_r11_missing_review_labels_warn_during_draft_and_error_in_final (test_validate_reading_md.ValidateReadingMarkdownTests.test_r11_missing_review_labels_warn_during_draft_and_error_in_final) ... ok
test_r11_original_images_require_removal (test_validate_reading_md.ValidateReadingMarkdownTests.test_r11_original_images_require_removal) ... ok
test_repository_example_passes_final_with_zero_issues (test_validate_reading_md.ValidateReadingMarkdownTests.test_repository_example_passes_final_with_zero_issues) ... ok
test_state_argument_accepts_readable_json (test_validate_reading_md.ValidateReadingMarkdownTests.test_state_argument_accepts_readable_json) ... ok

----------------------------------------------------------------------
Ran 28 tests in 12.736s

OK
```

### `python skills/staged-paper-reading/scripts/validate_reading_md.py examples/attention-is-all-you-need.md --final`

```text
examples/attention-is-all-you-need.md: 0 error(s), 0 warning(s)
```

### `python skills/staged-paper-reading/scripts/validate_reading_md.py examples/attention-is-all-you-need.md --final --format json`

```text
{
  "path": "examples/attention-is-all-you-need.md",
  "mode": "file",
  "ok": true,
  "error_count": 0,
  "warning_count": 0,
  "issues": []
}
```

### `git status`

```text
On branch refactor/v2-optimization
Your branch is up to date with 'origin/refactor/v2-optimization'.

Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   examples/attention-is-all-you-need.md
	modified:   skills/staged-paper-reading/assets/full-reading-template.md
	new file:   skills/staged-paper-reading/scripts/validate_reading_md.py
	new file:   tests/test_validate_reading_md.py

no changes added to commit (use "git add" and/or "git commit -a")
```

### `git diff --stat`

```text
 examples/attention-is-all-you-need.md              |  41 +-
 .../assets/full-reading-template.md                |   1 -
 .../scripts/validate_reading_md.py                 | 864 +++++++++++++++++++++
 tests/test_validate_reading_md.py                  | 467 +++++++++++
 4 files changed, 1351 insertions(+), 22 deletions(-)
```

## Phase 1 复修记录

依据审核提交 `370b37a` 中的 Defect 1 与 Defect 2 修复校验器并补充回归测试。

- R06 区分货币金额和后续公式的开定界符，覆盖 LaTeX 命令、括号起始表达式、货币范围和中文紧邻标点。测试核对了数字开头公式的判定、聊天模式下的 R06、未闭合公式，以及 `--fix` 转换后保留金额与公式内容并可重复运行。
- R08 允许含全角标点的强调标签紧接公式，按标记长度配对，并处理可同时闭合嵌套加粗与斜体的连续星号。反例校验了诊断列号，确认 R08 指向位于强调内的公式。

以下命令均在仓库根目录执行，退出码均为 `0`。`git status` 和 `git diff --stat` 的输出采集于追加本节前。

### `python -m unittest discover -s tests -v`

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
Ran 32 tests in 15.940s

OK
```

### `python skills/staged-paper-reading/scripts/validate_reading_md.py examples/attention-is-all-you-need.md --final`

```text
examples/attention-is-all-you-need.md: 0 error(s), 0 warning(s)
```

### `python skills/staged-paper-reading/scripts/validate_reading_md.py examples/attention-is-all-you-need.md --final --format json`

```text
{
  "path": "examples/attention-is-all-you-need.md",
  "mode": "file",
  "ok": true,
  "error_count": 0,
  "warning_count": 0,
  "issues": []
}
```

### `git status`

```text
On branch refactor/v2-optimization
Your branch is up to date with 'origin/refactor/v2-optimization'.

Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   skills/staged-paper-reading/scripts/validate_reading_md.py
	modified:   tests/test_validate_reading_md.py

no changes added to commit (use "git add" and/or "git commit -a")
```

### `git diff --stat`

```text
 .../scripts/validate_reading_md.py                 | 51 +++++++++++++----
 tests/test_validate_reading_md.py                  | 64 +++++++++++++++++++++-
 2 files changed, 102 insertions(+), 13 deletions(-)
```

### `git diff --check`

无输出。
