# Phase 4 执行报告

基于 `edda6ea` 实施。Linux 与 Python 3.12.3 环境下，第 5 节全部结构/SSOT 断言、Quick 与 Code Verification 端到端兼容冒烟、补充的 Quick→Standard 无缝升级冒烟、73 项既有离线单元测试以及示例与模板终稿校验全部退出 `0`。入口 `SKILL.md` 为 4,329 字符 / 80 行（红线 ≤ 4,500 字符且 ≤ 140 行），14 份运行时 Markdown 合计 24,819 字符（红线 ≤ 25,000 字符），全部 12 份 `references/*.md` 均由 `SKILL.md` 一级直链且零 SSOT 重复。

## 改动文件与设计要点

| 文件 | 改动类型 | 设计要点 |
|---|---|---|
| `skills/staged-paper-reading/references/reading-modes.md` | 新增（1,986 字符 / 33 行） | 定义 `Standard` / `Quick` / `Full-Auto` 三档对照表并精确对齐 `reading_state.py --mode`（`standard` / `quick` / `full_auto`）；规范 Quick 快筛结构（`## 1`–`## 4`、`skipped_groups` 与 `--final` 协同、快筛不建 `<a id="fig1"></a>` 与 `#### Fig1:` 防锚点冲突）及保留 `# First Time` 原样无缝升级至 `Standard` 流程；明确 Full-Auto 显式触发、未决选择保护与深度不降级护栏。 |
| `skills/staged-paper-reading/references/code-verification.md` | 新增（1,766 字符 / 34 行） | 定义官方代码仓库对照可选分支：按需加载与只读静态分析安全边界、源码版本锚点记录、论文原文与官方实现（`相对路径:行号`）严格证据隔离、6 维差异核查清单（架构前向流、掩码与数值细节、Algorithm 逐行对照、未披露或偏离超参、评估协议与数据预处理、缺失/不可验证项），以及同文件连续编号二级节落盘、四列对比表、`upsert-item --category sections` 登记、回链 `# Overall Review` 与标准校验闭环。 |
| `skills/staged-paper-reading/SKILL.md` | 修改（4,329 字符 / 80 行） | 在 `## 流程与资源` 路由表新增 `阅读档位切换（Quick / Standard / Full-Auto）` 与 `官方代码对照（可选）` 两条一级直链，并在路由表下方状态说明段用 1 句交代默认 `Standard` 档位与可选切换/代码对照触发方式，未改动核心不变式、写作原则或阶段结束条件。 |
| `skills/staged-paper-reading/references/choices-and-waiting.md` | 修改（+1 行） | 在推进确认节末尾增加 1 句短指针指向 `[阅读档位](reading-modes.md)`，交代 `Quick` 与 `Full-Auto` 对交互暂停及未决选择的覆盖规则，不复述模式细则。 |
| `skills/staged-paper-reading/references/second-read-and-summary.md` | 修改（+1 句） | 在 `## 循环答疑` 末尾增加 1 句短指针指向 `[代码对照](code-verification.md)`，交代用户提供官方代码仓库要求核对实现差异时按需加载，不复述 6 维核查细则。 |
| `docs/plans/reports/04-report.md` | 新增 | 记录本阶段改动清单、设计要点与第 5 节完整验收输出。 |

未修改任何 `scripts/*.py`、`tests/*.py`、`README.md`、`examples/*`、`assets/*`、`docs/plans/0*.md` 或 `docs/plans/reviews/*`。

## 第 5 节完整验收输出

以下命令均在仓库根目录执行。`git status` 与 `git diff --stat` 记录于创建本报告前。

### 1. Phase 4 结构、链接、体量与 SSOT 防回归断言（`python - <<'PY'`）

退出码 `0`。

```text
=== SIZE AUDIT ===
SKILL.md                                     4329 chars    80 lines
assets/full-reading-template.md              1015 chars    53 lines
references/algorithms.md                      840 chars    21 lines
references/choices-and-waiting.md            1437 chars    32 lines
references/code-verification.md              1766 chars    34 lines
references/figures-and-tables.md             1181 chars    32 lines
references/first-read.md                      912 chars    29 lines
references/formula-derivation.md              966 chars    28 lines
references/notation.md                        575 chars    14 lines
references/reading-markdown.md               4563 chars    77 lines
references/reading-modes.md                  1986 chars    33 lines
references/second-read-and-summary.md        2676 chars    74 lines
references/source-acquisition.md             1520 chars    25 lines
references/structure-adaptation.md           1053 chars    34 lines
SKILL.md: 4329 chars, 80 lines (limit <= 4500 chars, <= 140 lines)
TOTAL MD: 24819 chars across 14 files (limit <= 25000)
ALL PHASE 4 STRUCTURAL & SSOT ASSERTIONS PASSED!
```

### 2. 端到端兼容冒烟（Quick 模式与 Standard + Code Verification）

退出码 `0`。

```text
Quick mode check: /tmp/tmpggj8cet6/quick-note.md: 0 error(s), 0 warning(s)
Code verification check: /tmp/tmpggj8cet6/code-note.md: 0 error(s), 0 warning(s)
ALL PHASE 4 E2E COMPATIBILITY SMOKES PASSED!
```

补充冒烟（Quick 原样保留 `# First Time` `## 1`–`## 4` 后无缝升级至 `Standard`、`--remove-skipped` 并追加 `# Second Time` 含 `<a id="fig1"></a>` 与 `# Overall Review`，运行 `--final` 与 `check-coverage --final`），退出码 `0`：

```text
Quick initial: /tmp/tmp1h936btl/quick-upgrade.md: 0 error(s), 0 warning(s)
Upgraded final: /tmp/tmp1h936btl/quick-upgrade.md: 0 error(s), 0 warning(s)
Upgraded coverage: 0 error(s), 0 warning(s)
QUICK->STANDARD SEAMLESS UPGRADE SMOKE PASSED!
```

### 3. 回归验证既有全量单测与示例零回归

#### `python -m unittest discover -s tests -v`

退出码 `0`。

```text
test_dry_run_reports_resolved_target_without_creating_files (test_fetch_arxiv_source.FetchArxivSourceTests.test_dry_run_reports_resolved_target_without_creating_files) ... ok
test_extracts_archive_and_finds_main_and_macro_sources (test_fetch_arxiv_source.FetchArxivSourceTests.test_extracts_archive_and_finds_main_and_macro_sources) ... ok
test_extracts_plain_tar (test_fetch_arxiv_source.FetchArxivSourceTests.test_extracts_plain_tar) ... ok
test_extracts_plain_tex_without_transcoding (test_fetch_arxiv_source.FetchArxivSourceTests.test_extracts_plain_tex_without_transcoding) ... ok
test_extracts_single_gzip_tex (test_fetch_arxiv_source.FetchArxivSourceTests.test_extracts_single_gzip_tex) ... ok
test_fetches_with_user_agent_and_emits_pdf_only_error (test_fetch_arxiv_source.FetchArxivSourceTests.test_fetches_with_user_agent_and_emits_pdf_only_error) ... ok
test_parses_arxiv_links_and_preserves_version (test_fetch_arxiv_source.FetchArxivSourceTests.test_parses_arxiv_links_and_preserves_version) ... ok
test_parses_modern_and_legacy_identifiers (test_fetch_arxiv_source.FetchArxivSourceTests.test_parses_modern_and_legacy_identifiers) ... ok
test_pdf_only_status_never_writes_a_tex_file (test_fetch_arxiv_source.FetchArxivSourceTests.test_pdf_only_status_never_writes_a_tex_file) ... ok
test_preexisting_regular_file_is_preserved (test_fetch_arxiv_source.FetchArxivSourceTests.test_preexisting_regular_file_is_preserved) ... ok
test_rejects_binary_and_html_responses (test_fetch_arxiv_source.FetchArxivSourceTests.test_rejects_binary_and_html_responses) ... ok
test_rejects_duplicate_and_conflicting_member_paths (test_fetch_arxiv_source.FetchArxivSourceTests.test_rejects_duplicate_and_conflicting_member_paths) ... ok
test_rejects_links_and_special_members_before_writing (test_fetch_arxiv_source.FetchArxivSourceTests.test_rejects_links_and_special_members_before_writing) ... ok
test_rejects_malformed_ids_and_foreign_urls (test_fetch_arxiv_source.FetchArxivSourceTests.test_rejects_malformed_ids_and_foreign_urls) ... ok
test_rejects_preexisting_symlink_parent_and_file (test_fetch_arxiv_source.FetchArxivSourceTests.test_rejects_preexisting_symlink_parent_and_file) ... ok
test_rejects_traversal_and_unportable_paths_before_writing_any_members (test_fetch_arxiv_source.FetchArxivSourceTests.test_rejects_traversal_and_unportable_paths_before_writing_any_members) ... ok
test_rolls_back_only_new_files_and_directories_if_a_write_fails (test_fetch_arxiv_source.FetchArxivSourceTests.test_rolls_back_only_new_files_and_directories_if_a_write_fails) ... ok
test_unversioned_dry_run_warns_and_does_not_call_the_network (test_fetch_arxiv_source.FetchArxivSourceTests.test_unversioned_dry_run_warns_and_does_not_call_the_network) ... ok
test_concurrent_init_rejects_replacement_and_updates_serialize (test_reading_state.ReadingStateTests.test_concurrent_init_rejects_replacement_and_updates_serialize) ... ok
test_coverage_checks_note_path_and_distinguishes_missing_from_unreadable (test_reading_state.ReadingStateTests.test_coverage_checks_note_path_and_distinguishes_missing_from_unreadable) ... ok
test_coverage_missing_source_is_warning_and_pending_question_escalates (test_reading_state.ReadingStateTests.test_coverage_missing_source_is_warning_and_pending_question_escalates) ... ok
test_coverage_passes_with_required_items_and_skips_unselected_scopes (test_reading_state.ReadingStateTests.test_coverage_passes_with_required_items_and_skips_unselected_scopes) ... ok
test_coverage_reports_pending_sections_algorithms_and_chosen_items (test_reading_state.ReadingStateTests.test_coverage_reports_pending_sections_algorithms_and_chosen_items) ... ok
test_coverage_requires_done_titles_and_anchors_outside_fences (test_reading_state.ReadingStateTests.test_coverage_requires_done_titles_and_anchors_outside_fences) ... ok
test_init_defaults_and_rejects_overwriting_progress (test_reading_state.ReadingStateTests.test_init_defaults_and_rejects_overwriting_progress) ... ok
test_init_uses_explicit_path_and_cannot_replace_note (test_reading_state.ReadingStateTests.test_init_uses_explicit_path_and_cannot_replace_note) ... ok
test_invalid_item_values_leave_state_unchanged (test_reading_state.ReadingStateTests.test_invalid_item_values_leave_state_unchanged) ... ok
test_invalid_update_values_leave_state_unchanged (test_reading_state.ReadingStateTests.test_invalid_update_values_leave_state_unchanged) ... ok
test_show_outputs_complete_json_and_compact_summary (test_reading_state.ReadingStateTests.test_show_outputs_complete_json_and_compact_summary) ... ok
test_update_all_choices_and_progress (test_reading_state.ReadingStateTests.test_update_all_choices_and_progress) ... ok
test_upsert_uses_category_defaults_and_merges_exact_ids (test_reading_state.ReadingStateTests.test_upsert_uses_category_defaults_and_merges_exact_ids) ... ok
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
test_r12_allows_union_of_state_and_cli_skipped_groups (test_validate_reading_md.ValidateReadingMarkdownTests.test_r12_allows_union_of_state_and_cli_skipped_groups) ... ok
test_r12_chat_mode_does_not_check_markdown_entities (test_validate_reading_md.ValidateReadingMarkdownTests.test_r12_chat_mode_does_not_check_markdown_entities) ... ok
test_r12_checks_completed_headings_and_anchors (test_validate_reading_md.ValidateReadingMarkdownTests.test_r12_checks_completed_headings_and_anchors) ... ok
test_r12_checks_explicit_anchor_and_appendix_items_independently (test_validate_reading_md.ValidateReadingMarkdownTests.test_r12_checks_explicit_anchor_and_appendix_items_independently) ... ok
test_r12_final_checks_pending_required_items_and_questions (test_validate_reading_md.ValidateReadingMarkdownTests.test_r12_final_checks_pending_required_items_and_questions) ... ok
test_r12_final_reports_missing_items_as_warnings (test_validate_reading_md.ValidateReadingMarkdownTests.test_r12_final_reports_missing_items_as_warnings) ... ok
test_r12_fix_requires_a_valid_sidecar_for_the_current_path (test_validate_reading_md.ValidateReadingMarkdownTests.test_r12_fix_requires_a_valid_sidecar_for_the_current_path) ... ok
test_r12_rejects_reading_path_drift (test_validate_reading_md.ValidateReadingMarkdownTests.test_r12_rejects_reading_path_drift) ... ok
test_r12_reports_missing_invalid_or_incomplete_state (test_validate_reading_md.ValidateReadingMarkdownTests.test_r12_reports_missing_invalid_or_incomplete_state) ... ok
test_r12_requires_visible_items_outside_code_and_math (test_validate_reading_md.ValidateReadingMarkdownTests.test_r12_requires_visible_items_outside_code_and_math) ... ok
test_repository_example_passes_final_with_zero_issues (test_validate_reading_md.ValidateReadingMarkdownTests.test_repository_example_passes_final_with_zero_issues) ... ok
test_state_argument_accepts_readable_json (test_validate_reading_md.ValidateReadingMarkdownTests.test_state_argument_accepts_readable_json) ... ok

----------------------------------------------------------------------
Ran 73 tests in 24.841s

OK
```

#### 示例与模板终稿校验

退出码 `0`。

```text
examples/attention-is-all-you-need.md: 0 error(s), 0 warning(s)
skills/staged-paper-reading/assets/full-reading-template.md: 0 error(s), 0 warning(s)
```

### 4. 改动范围核对（`git status`、`git diff --stat`、`git diff --check`）

退出码 `0`（`git diff --check` 无输出）。

```text
On branch refactor/v2-optimization
Your branch is up to date with 'origin/refactor/v2-optimization'.

Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   skills/staged-paper-reading/SKILL.md
	modified:   skills/staged-paper-reading/references/choices-and-waiting.md
	modified:   skills/staged-paper-reading/references/second-read-and-summary.md

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	skills/staged-paper-reading/references/code-verification.md
	skills/staged-paper-reading/references/reading-modes.md

no changes added to commit (use "git add" and/or "git commit -a")
 skills/staged-paper-reading/SKILL.md                              | 4 +++-
 skills/staged-paper-reading/references/choices-and-waiting.md     | 1 +
 skills/staged-paper-reading/references/second-read-and-summary.md | 2 +-
 3 files changed, 5 insertions(+), 2 deletions(-)
```
