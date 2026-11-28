# Phase 3 执行报告

基于 `46dcfe3` 实施。第 5 节命令全部退出 `0`。Linux 与 Python 3.12.3 环境下，73 项离线单元测试通过，分为状态 13 项、取源 18 项和 Markdown 校验 42 项。入口为 4,118 字符、78 行，12 份运行时 Markdown 合计 20,727 字符。Phase 2 的 SSOT 断言同样通过。

## 改动文件

| 文件 | 交付内容 |
|---|---|
| `skills/staged-paper-reading/scripts/reading_state.py` | 五个状态子命令、schema v1、原子保存和覆盖核对 |
| `skills/staged-paper-reading/scripts/validate_reading_md.py` | `--state` 接入 R12，复用既有 Markdown 词法解析和 Sidecar 覆盖逻辑 |
| `skills/staged-paper-reading/scripts/fetch_arxiv_source.py` | 版本解析、离线预览、下载、归档路径预检、源码候选识别 |
| `skills/staged-paper-reading/references/source-acquisition.md` | 同版本的 arXiv 源码、PDF 原页和终端局部渲染取源指引 |
| `skills/staged-paper-reading/references/second-read-and-summary.md` | 符号表、正文、算法和所选详解分模块写入及阶段覆盖门槛 |
| `skills/staged-paper-reading/references/reading-markdown.md` | 状态初始化、跨会话恢复、校验、交付和无 Python 时的记录方式 |
| `skills/staged-paper-reading/SKILL.md` | 取源与状态入口、增量落盘和 `--state` 路由 |
| `tests/test_reading_state.py`、`tests/test_fetch_arxiv_source.py`、`tests/test_validate_reading_md.py` | 离线验证命令、覆盖、归档、R12 及既有规则 |
| `docs/plans/reports/03-report.md` | 本阶段范围、设计边界和完整验收输出 |

## 设计边界

- 进度默认写入笔记目录的 `.staged-reading-state/<stem>.json`。同一路径的并发更新通过独立的隐藏锁文件串行化，再原子替换 JSON。锁文件不承载阅读数据。状态命令与离线冒烟验证均保持笔记字节不变。
- 常规 R12 检查路径与已完成条目的可见标题和显式锚点，终稿额外核对应完成的清单和未决问题。独立覆盖命令在各阶段报告已登记的必需待办，材料缺失按警告报告。内容深度和清单登记完整性仍由阅读流程复核。
- arXiv 归档先检查所有目标和成员类型，再写入新文件。失败时清理本次创建的文件和目录，保留既有文件。下载分支用模拟响应验证，验收的 arXiv 命令使用离线 `--dry-run`。主 TeX 文件与宏文件列表供同版本原文核对。[arXiv 标识规则](https://info.arxiv.org/help/arxiv_identifier.html)
- Second Time 在同一阅读文件内分模块写入。保存并核实内容后才更新对应状态，恢复时以已写内容和清单相互核对。章节间直接继续。

## 第 5 节完整验收输出

以下命令从仓库根目录执行。Git 输出记录于新建本报告之前，新增交付文件当时已标记待添加，以便纳入统计。

### `python -m unittest discover -s tests -v`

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
Ran 73 tests in 23.958s

OK
```

### `python skills/staged-paper-reading/scripts/validate_reading_md.py examples/attention-is-all-you-need.md --final`

退出码 `0`。

```text
examples/attention-is-all-you-need.md: 0 error(s), 0 warning(s)
```

### `python skills/staged-paper-reading/scripts/validate_reading_md.py skills/staged-paper-reading/assets/full-reading-template.md --final`

退出码 `0`。

```text
skills/staged-paper-reading/assets/full-reading-template.md: 0 error(s), 0 warning(s)
```

### `python skills/staged-paper-reading/scripts/fetch_arxiv_source.py "https://arxiv.org/abs/1706.03762v7" --dry-run --format json`

退出码 `0`。

```text
{
  "arxiv_id": "1706.03762v7",
  "has_explicit_version": true,
  "url": "https://arxiv.org/e-print/1706.03762v7",
  "out_dir": "/home/noahxie/projects/staged-paper-reading/arxiv-src-1706.03762v7",
  "dry_run": true,
  "warnings": []
}
```

### 第 5 节原样 Python 结构与 SSOT 断言（`python - <<'PY'`）

退出码 `0`。

```text
SKILL.md: 4118 chars, 78 lines
TOTAL MD: 20727 chars across 12 files
ALL PHASE 3 STRUCTURAL & SSOT ASSERTIONS PASSED!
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
	modified:   skills/staged-paper-reading/references/reading-markdown.md
	modified:   skills/staged-paper-reading/references/second-read-and-summary.md
	new file:   skills/staged-paper-reading/references/source-acquisition.md
	new file:   skills/staged-paper-reading/scripts/fetch_arxiv_source.py
	new file:   skills/staged-paper-reading/scripts/reading_state.py
	modified:   skills/staged-paper-reading/scripts/validate_reading_md.py
	new file:   tests/test_fetch_arxiv_source.py
	new file:   tests/test_reading_state.py
	modified:   tests/test_validate_reading_md.py

no changes added to commit (use "git add" and/or "git commit -a")
```

### `git diff --stat`

退出码 `0`。

```text
 skills/staged-paper-reading/SKILL.md               |   9 +-
 .../references/reading-markdown.md                 |  16 +-
 .../references/second-read-and-summary.md          |  21 +-
 .../references/source-acquisition.md               |  25 ++
 .../scripts/fetch_arxiv_source.py                  | 334 ++++++++++++++
 .../staged-paper-reading/scripts/reading_state.py  | 478 +++++++++++++++++++++
 .../scripts/validate_reading_md.py                 | 113 ++++-
 tests/test_fetch_arxiv_source.py                   | 289 +++++++++++++
 tests/test_reading_state.py                        | 317 ++++++++++++++
 tests/test_validate_reading_md.py                  | 166 ++++++-
 10 files changed, 1739 insertions(+), 29 deletions(-)
```

## 补充验证

### 离线 Sidecar 与 R12 端到端冒烟（`python - <<'PY'`）

退出码 `0`。 冒烟脚本先断言待完成算法返回 `1`，再完成条目并断言覆盖检查及终稿校验返回 `0`。

```text
$ /usr/bin/python skills/staged-paper-reading/scripts/reading_state.py init --reading-md /tmp/tmpxanqn00s/reading.md --title 'Offline Integration Note' --version v7 --source-type arxiv_tex --source-ref 1706.03762v7
State: /tmp/tmpxanqn00s/.staged-reading-state/reading.json
Reading Markdown: /tmp/tmpxanqn00s/reading.md
Paper: Offline Integration Note (version: v7)
Stage: prepare
Choices: figures_tables=pending, formulas=pending, remaining=pending
Pending questions: none
sections: done=0, pending=0, missing=0, total=0
figures_tables: done=0, pending=0, missing=0, total=0
formulas: done=0, pending=0, missing=0, total=0
algorithms: done=0, pending=0, missing=0, total=0
exit code: 0
$ /usr/bin/python skills/staged-paper-reading/scripts/reading_state.py update --reading-md /tmp/tmpxanqn00s/reading.md --stage second_time --choice-figures yes --choice-formulas yes --notation-status done --notation-count 1
State: /tmp/tmpxanqn00s/.staged-reading-state/reading.json
Reading Markdown: /tmp/tmpxanqn00s/reading.md
Paper: Offline Integration Note (version: v7)
Stage: second_time
Choices: figures_tables=yes, formulas=yes, remaining=pending
Pending questions: none
sections: done=0, pending=0, missing=0, total=0
figures_tables: done=0, pending=0, missing=0, total=0
formulas: done=0, pending=0, missing=0, total=0
algorithms: done=0, pending=0, missing=0, total=0
exit code: 0
$ /usr/bin/python skills/staged-paper-reading/scripts/reading_state.py upsert-item --state /tmp/tmpxanqn00s/.staged-reading-state/reading.json --category sections --id method --status done --scope body_non_exp
State: /tmp/tmpxanqn00s/.staged-reading-state/reading.json
Reading Markdown: /tmp/tmpxanqn00s/reading.md
Paper: Offline Integration Note (version: v7)
Stage: second_time
Choices: figures_tables=yes, formulas=yes, remaining=pending
Pending questions: none
sections: done=1, pending=0, missing=0, total=1
figures_tables: done=0, pending=0, missing=0, total=0
formulas: done=0, pending=0, missing=0, total=0
algorithms: done=0, pending=0, missing=0, total=0
exit code: 0
$ /usr/bin/python skills/staged-paper-reading/scripts/reading_state.py upsert-item --state /tmp/tmpxanqn00s/.staged-reading-state/reading.json --category figures_tables --id Fig1 --status done --scope body
State: /tmp/tmpxanqn00s/.staged-reading-state/reading.json
Reading Markdown: /tmp/tmpxanqn00s/reading.md
Paper: Offline Integration Note (version: v7)
Stage: second_time
Choices: figures_tables=yes, formulas=yes, remaining=pending
Pending questions: none
sections: done=1, pending=0, missing=0, total=1
figures_tables: done=1, pending=0, missing=0, total=1
formulas: done=0, pending=0, missing=0, total=0
algorithms: done=0, pending=0, missing=0, total=0
exit code: 0
$ /usr/bin/python skills/staged-paper-reading/scripts/reading_state.py upsert-item --state /tmp/tmpxanqn00s/.staged-reading-state/reading.json --category formulas --id Eq1 --status done --scope body
State: /tmp/tmpxanqn00s/.staged-reading-state/reading.json
Reading Markdown: /tmp/tmpxanqn00s/reading.md
Paper: Offline Integration Note (version: v7)
Stage: second_time
Choices: figures_tables=yes, formulas=yes, remaining=pending
Pending questions: none
sections: done=1, pending=0, missing=0, total=1
figures_tables: done=1, pending=0, missing=0, total=1
formulas: done=1, pending=0, missing=0, total=1
algorithms: done=0, pending=0, missing=0, total=0
exit code: 0
$ /usr/bin/python skills/staged-paper-reading/scripts/reading_state.py upsert-item --state /tmp/tmpxanqn00s/.staged-reading-state/reading.json --category algorithms --id Algorithm1 --status pending --scope body
State: /tmp/tmpxanqn00s/.staged-reading-state/reading.json
Reading Markdown: /tmp/tmpxanqn00s/reading.md
Paper: Offline Integration Note (version: v7)
Stage: second_time
Choices: figures_tables=yes, formulas=yes, remaining=pending
Pending questions: none
sections: done=1, pending=0, missing=0, total=1
figures_tables: done=1, pending=0, missing=0, total=1
formulas: done=1, pending=0, missing=0, total=1
algorithms: done=0, pending=1, missing=0, total=1
exit code: 0
$ /usr/bin/python skills/staged-paper-reading/scripts/reading_state.py check-coverage --state /tmp/tmpxanqn00s/.staged-reading-state/reading.json
error: Pending algorithms item: Algorithm1.
sections: done=1, pending=0, missing=0, total=1
figures_tables: done=1, pending=0, missing=0, total=1
formulas: done=1, pending=0, missing=0, total=1
algorithms: done=0, pending=1, missing=0, total=1
1 error(s), 0 warning(s)
exit code: 1
$ /usr/bin/python skills/staged-paper-reading/scripts/reading_state.py upsert-item --state /tmp/tmpxanqn00s/.staged-reading-state/reading.json --category algorithms --id Algorithm1 --status done
State: /tmp/tmpxanqn00s/.staged-reading-state/reading.json
Reading Markdown: /tmp/tmpxanqn00s/reading.md
Paper: Offline Integration Note (version: v7)
Stage: second_time
Choices: figures_tables=yes, formulas=yes, remaining=pending
Pending questions: none
sections: done=1, pending=0, missing=0, total=1
figures_tables: done=1, pending=0, missing=0, total=1
formulas: done=1, pending=0, missing=0, total=1
algorithms: done=1, pending=0, missing=0, total=1
exit code: 0
$ /usr/bin/python skills/staged-paper-reading/scripts/reading_state.py check-coverage --state /tmp/tmpxanqn00s/.staged-reading-state/reading.json --final --format json
{
  "ok": true,
  "errors": [],
  "warnings": [],
  "summary": {
    "sections": {
      "done": 1,
      "pending": 0,
      "missing": 0,
      "total": 1
    },
    "figures_tables": {
      "done": 1,
      "pending": 0,
      "missing": 0,
      "total": 1
    },
    "formulas": {
      "done": 1,
      "pending": 0,
      "missing": 0,
      "total": 1
    },
    "algorithms": {
      "done": 1,
      "pending": 0,
      "missing": 0,
      "total": 1
    }
  }
}
exit code: 0
$ /usr/bin/python skills/staged-paper-reading/scripts/validate_reading_md.py /tmp/tmpxanqn00s/reading.md --state /tmp/tmpxanqn00s/.staged-reading-state/reading.json --final --format json
{
  "path": "/tmp/tmpxanqn00s/reading.md",
  "mode": "file",
  "ok": true,
  "error_count": 0,
  "warning_count": 0,
  "issues": []
}
exit code: 0
Sidecar path, pending gate, final coverage, R12, and unchanged note bytes verified.
```

### Phase 2 原样结构与 SSOT 防回归断言（`python - <<'PY'`）

退出码 `0`。

```text
=== SIZE AUDIT ===
SKILL.md                                   4118 chars    78 lines
assets/full-reading-template.md            1015 chars    53 lines
references/algorithms.md                    840 chars    21 lines
references/choices-and-waiting.md          1365 chars    31 lines
references/figures-and-tables.md           1181 chars    32 lines
references/first-read.md                    912 chars    29 lines
references/formula-derivation.md            966 chars    28 lines
references/notation.md                      575 chars    14 lines
references/reading-markdown.md             4563 chars    77 lines
references/second-read-and-summary.md      2619 chars    74 lines
references/source-acquisition.md           1520 chars    25 lines
references/structure-adaptation.md         1053 chars    34 lines
TOTAL: 20727 chars across 12 files (target <= 21000)
page_files: ['SKILL.md']
adw_files: ['SKILL.md']
wait_files: ['SKILL.md', 'references/choices-and-waiting.md']
ALL PHASE 2 STRUCTURAL ASSERTIONS PASSED!
```

### `git diff --check`

退出码 `0`。

无输出。

### 改动范围与 Python 兼容性静态检查

退出码 `0`。

```text
Phase 3 scope, guarded docs, 3.10 grammar, stdlib imports, and dry-run output directory verified.
3.12.3
```
