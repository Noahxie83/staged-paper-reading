# Phase 5 执行提示词：回归评测集（`evals/`）与 Algorithm 跳转示范片段

> **执行前提**：请先确认位于仓库根目录与分支 `refactor/v2-optimization`，并执行 `git pull --ff-only origin refactor/v2-optimization` 同步到最新提交（Phase 1–4 均已审核通过）。  
> **角色定位**：你是本阶段的执行端（Executor，推荐 **Codex CLI**）。本阶段建设面向整个仓库的离线自动化回归评测 harness 与真实论文的 Algorithm 示范片段，**不改动 `skills/staged-paper-reading/` 下的任何运行时文件**；验收通过后提交并推送至 `origin/refactor/v2-optimization`。

---

## 1. 本阶段目标

为后续持续演进建立可一键运行的离线回归评测体系，并补齐示例库中缺失的 `Algorithm` 集中详解与正文跳转示范：

1. **6 类回归场景清单（`evals/cases.json`）**：覆盖常规重公式/图表论文、无独立结论、含实验章正文 Algorithm、仅摘要不完整材料、Quick→Standard 无缝升级与代码对照、以及维护指令防误触发。
2. **正反 Fixture 验收矩阵（`evals/fixtures/`）**：覆盖 3 套典型正例（含 `R12` Sidecar 联动与 `missing` warning 边界）及全部 `R01`–`R12` 共 12 条确定性规则的精准反例，使用可移植占位符避免跨平台绝对路径硬编码。
3. **一键离线回归脚本（`evals/run_eval_checks.py`）与单元测试（`tests/test_eval_harness.py`）**：纯 Python 3.10+ 标准库，支持 `--skip-unittest` 与 `--format text|json`，零递归、零网络请求、Windows/Linux/macOS 全通。
4. **新增真实 Algorithm 示范片段（`examples/algorithm-snippet.md`）**：基于 DDPM（*Denoising Diffusion Probabilistic Models*, Ho et al., NeurIPS 2020）原文的 `Algorithm 1`（Training）与 `Algorithm 2`（Sampling），完整示范 `## N.Algorithms`、`<a id="algorithm1"></a>`、`[Algorithm1 精读](#algorithm1)` 与严格忠于原文记号，0 error / 0 warning 通过 `--final` 校验。

---

## 2. 必读参考文档（开始编码前必须完整阅读）

- `docs/plans/00-master-plan.md`（全文，核对总体边界与不变式）
- `skills/staged-paper-reading/SKILL.md`（核对全部 12 份 `references/*.md`、3 份 `scripts/*.py`、体量上限与路由）
- `skills/staged-paper-reading/references/algorithms.md`（核对 `Algorithm` 标题、锚点、正文跳转与五步详解格式）
- `skills/staged-paper-reading/references/reading-markdown.md`（核对 `R01`–`R12` 全部格式与空行细则）
- `skills/staged-paper-reading/references/reading-modes.md` 与 `skills/staged-paper-reading/references/code-verification.md`（核对 `Quick` 升级与 `Code Verification` 规范）
- `skills/staged-paper-reading/scripts/validate_reading_md.py` 与 `skills/staged-paper-reading/scripts/reading_state.py`（核对 CLI 参数、退出码、`R01`–`R12` 规则号与 JSON 输出格式）
- `examples/attention-is-all-you-need.md`（参考现存格式片段的语气、篇幅与风格）

---

## 3. 实施任务清单

### Task 5.1：编写 6 类系统回归场景清单 `evals/cases.json`

结构清晰、`schema_version: 1`，包含顶层 `cases` 数组，至少覆盖以下 6 个场景 ID：

1. `case-01-standard-heavy-empirical`：常规实证模型论文（正文图+表合计 >5、正文公式 >5、无算法）——验证 First Time 报告准确计数、无默认是、无超时默认；Second Time 先交 `## 1.Notation & Parameters` 再分模块增量落盘。
2. `case-02-missing-conclusion`：无独立 Conclusion 章节（末尾为合并 Discussion & Limitations）——验证按 `structure-adaptation.md` 先保存已完成内容并询问替代/跳过，解决前不进入两项选择、不使用超时默认。
3. `case-03-body-algorithms-with-exp`：含多个正文 Algorithm（含实验章算法），且用户图表/公式均选“否”——验证 Algorithm 仍为必讲、集中于 `## N.Algorithms`、正文回链唯一锚点，且不因实验章算法自动展开整章实验。
4. `case-04-abstract-only-incomplete`：仅提供标题与摘要（正文不可访问）——验证如实声明可读范围、不以小计 0 触发默认是、Sidecar 标记缺失项为 `missing` 并在 `--final` 校验时作为 warning 显式浮现。
5. `case-05-quick-to-standard-upgrade`：先执行 `Quick` 快筛（`## 1`–`## 4`，`skipped_groups: ["Second Time", "Overall Review"]`，不建 `<a id="fig1"></a>`），随后升级 `Standard` 精读并接入官方代码仓库对照（`## N.Code Verification`）——验证不重排 `# First Time`、解除跳过、无缝接续 `# Second Time` 与代码差异只读核对。
6. `case-06-maintenance-guard`：用户发出维护指令（如“审查并更新 `staged-paper-reading` 的格式规则”）——验证进入维护流程，绝不把 `SKILL.md` 当作论文启动阅读、不初始化 `reading_md_path` 或 Sidecar、不提出阅读选择或等待。

每条 case 必须包含以下字段：
- `id`、`title`、`category`、`user_prompt`、`input_context`
- `expected_mode`（`standard` | `quick` | `full_auto` | `maintenance`）
- `expected_loaded_refs`（列表，值为相对于 `skills/staged-paper-reading/` 的路径，如 `references/algorithms.md`；维护场景可为空数组）
- `expected_scripts`（列表，值为相对于 `skills/staged-paper-reading/` 的脚本路径，如 `scripts/validate_reading_md.py`）
- `expected_behavior`（字符串数组，至少 3 条可验证行为断言）
- `forbidden_behavior`（字符串数组，至少 2 条明确禁令）
- `linked_fixtures`（列表，关联到 `evals/fixtures/` 中对应验证样本路径，无文件产出的维护场景可为空数组）

---

### Task 5.2：构建正反 Fixture 验收矩阵 `evals/fixtures/`

目录结构：
- `evals/fixtures/manifest.json`（`schema_version: 1`，登记所有 `valid` 与 `invalid` fixture 及其精确预期：`path`、`state_template`（可选）、`mode`、`final`、`expected_exit`、`expected_rules`（反例必填）、`expected_warnings`（正例可选，默认 `0`）、`check_coverage`（bool））
- `evals/fixtures/valid/`（至少 3 套真实结构样本）：
  1. `quick-screening.md` + `quick-screening.state.json`：对应 `case-05` 快筛态（`--final --state` 0 error / 0 warning）；
  2. `standard-algorithms-and-code.md` + `standard-algorithms-and-code.state.json`：对应 `case-03` + `case-05` 升级后全量态，包含正文与实验章 `Algorithm1:` / `Algorithm2:` 跳转、`## N.Code Verification` 四列对比表（含表格内 `\mid`）、`# Overall Review` 六项标准标签（`--final --state` 与 `check-coverage --final` 均 0 error / 0 warning）；
  3. `incomplete-abstract-only.md` + `incomplete-abstract-only.state.json`：对应 `case-04` 仅摘要不完整材料（`skipped_groups: ["Second Time", "Overall Review"]`，inventory 含 `missing` 状态条目，`--final --state` 要求 `error_count == 0` 且 `warning_count >= 1`，命中 `R12` warning）。
- `evals/fixtures/invalid/`（**必须精确覆盖全部 `R01`–`R12` 共 12 条规则**，每条规则至少 1 个独立反例文件）：
  - `r01-frontmatter.md`（命中 `R01`）
  - `r02-out-of-order.md`（命中 `R02`）
  - `r03-forbidden-h3-and-cjk-h2.md`（命中 `R03`）
  - `r04-multiple-red-figures.md`（命中 `R04`）
  - `r05-broken-anchor-link.md`（命中 `R05`）
  - `r06-chat-math-in-file.md`（命中 `R06`）
  - `r07-bare-pipe-in-table-math.md`（命中 `R07`）
  - `r08-math-inside-red-font.md`（命中 `R08`）
  - `r09-bad-compact-spacing.md`（命中 `R09`）
  - `r10-page-number-locator.md`（命中 `R10`）
  - `r11-embedded-image-and-missing-review.md`（命中 `R11`，以 `--final` 校验）
  - `r12-pending-algorithm.md` + `r12-pending-algorithm.state.json`（以 `--final --state` 校验命中 `R12`）

**关键跨平台要求（防止路径硬编码 bug）**：
- `evals/fixtures/` 中所有 `*.state.json` 文件内的 `reading_md_path` 必须使用占位符 `"{{READING_MD_PATH}}"`（**绝不硬编码任何本机绝对路径**！）；
- 运行评测时，由 `evals/run_eval_checks.py` 在 `tempfile.TemporaryDirectory()` 中把 `{{READING_MD_PATH}}` 替换为对应 `.md` 文件在本机 `Path.resolve()` 后的真实绝对路径，再传给 `validate_reading_md.py --state` 与 `reading_state.py check-coverage --state`！

---

### Task 5.3：实现一键回归检查脚本 `evals/run_eval_checks.py` 与测试 `tests/test_eval_harness.py`

#### `evals/run_eval_checks.py`
- 仅使用 Python 3.10+ 标准库，显式 `encoding="utf-8"`，Windows/Linux/macOS 全通，入口加 `reconfigure(errors="backslashreplace")`。
- CLI 参数：
  - `--format {text,json}`（默认 `text`）
  - `--skip-unittest`（跳过内部调用 `python -m unittest discover -s tests`，供 `tests/test_eval_harness.py` 调用以彻底避免递归！）
- 按序执行并报告 6 个独立检查项（每项返回 `name`, `ok`, `details`）：
  1. `skill_structure_and_ssot`：校验 `SKILL.md` frontmatter（仅 `name`/`description`、无 `<`/`>`）、`SKILL.md` ≤ 4,500 字符且 ≤ 140 行、全部 runtime MD ≤ 25,000 字符、全部 12 份 `references/*.md` + 3 份 `scripts/*.py` + `assets/full-reading-template.md` 均存在且由 `SKILL.md` 一级直链无断链、全部 `references/*.md` 内链无断链无反斜杠、零 `Part 2|精简笔记|取消独立`、页码/`anti-defensive-writing`/60 秒等待严格留在各自 SSOT 文件、模板无 HTML 注释；
  2. `examples_and_template`：对 `examples/attention-is-all-you-need.md`、`examples/algorithm-snippet.md`、`skills/staged-paper-reading/assets/full-reading-template.md` 运行 `validate_reading_md.py --final --format json`，要求全部 `error_count == 0` 且 `warning_count == 0`；
  3. `eval_cases_schema`：校验 `evals/cases.json` 包含全部 6 个必需场景 ID、字段齐全、`expected_loaded_refs` / `expected_scripts` 指向的 skill 内资源全部真实存在、`linked_fixtures` 全部真实存在；
  4. `valid_fixtures`：遍历 `manifest.json` 中全部 `valid` 条目，在临时目录实例化 state 占位符，运行 `validate_reading_md.py`（及 `check_coverage` 为 true 时运行 `reading_state.py check-coverage`），核对 `error_count == 0` 且 `warning_count` 匹配预期（支持精确值或最小警告数如 `min_warnings`）；
  5. `invalid_fixtures`：遍历 `manifest.json` 中全部 `invalid` 条目，断言退出码为 `1` 且返回 issues 中命中全部 `expected_rules`，同时断言所有反例合集完整覆盖 `R01`–`R12` 全部 12 条规则；
  6. `unit_tests`（未传 `--skip-unittest` 时执行）：运行 `python -m unittest discover -s tests -v`，校验退出码为 `0`。
- 退出码：全部通过返回 `0`，任一检查项失败返回 `1`。

#### `tests/test_eval_harness.py`
- 使用 `unittest`：
  - 通过子进程运行 `python evals/run_eval_checks.py --skip-unittest --format json`，断言退出码 `0`、`ok == True`，且 5 项非 unittest 检查全部通过；
  - 断言 `evals/examples` 集成校验涵盖 `examples/algorithm-snippet.md` 且零错误零警告；
  - 断言 `evals/fixtures/` 中所有 `*.state.json` 均使用 `{{READING_MD_PATH}}` 占位符，未泄露任何本机绝对路径（Windows 盘符或 `/home/`/`/Users/`）。

---

### Task 5.4：新增带真实 Algorithm 详解的示例片段 `examples/algorithm-snippet.md`

- 选取经典带算法框论文 **DDPM：*Denoising Diffusion Probabilistic Models*（Ho et al., NeurIPS 2020）**，作为“算法集中详解 + 正文跳转”的格式示范片段（与 `examples/attention-is-all-you-need.md` 一样保持简洁清晰、100% 忠于原文记号与事实，且 100% 通过 `validate_reading_md.py --final`）。
- 必须包含：
  1. 第 1 行 `# Denoising Diffusion Probabilistic Models`（无注释、无后缀、无 frontmatter）；
  2. `# First Time`：`## 1.Title & Authors`（Jonathan Ho、Ajay Jain、Pieter Abbeel，题名译法与核心主张）、`## 2.Abstract`、`## 3.Conclusion`；
  3. `# Second Time`：
     - `## 1.Notation & Parameters`（三列表格，仅用 DDPM 原文记号：$\mathbf{x}_0$、$\mathbf{x}_t$、$T$、$\beta_t$、$\alpha_t$、$\bar{\alpha}_t$、$\boldsymbol{\epsilon}$、$\boldsymbol{\epsilon}_\theta$、$\sigma_t$、$\mathbf{z}$ 等，表格内条件概率竖线严格使用 `\mid`）；
     - `## <font color="#ff0000">2.Diffusion Process and Training Objective</font>`（简明讲解前向加噪、简化训练目标 $L_{\text{simple}}(\theta)$ 与反向采样关系，并在正文实际讨论处添加 `算法对应：[Algorithm1 精读](#algorithm1)、[Algorithm2 精读](#algorithm2)`）；
     - `## 3.Algorithms`：
       - `<a id="algorithm1"></a>` + `#### <font color="#ff0000">Algorithm1:</font>`（原题名 `Training`，逐行/逻辑块解释采样 $\mathbf{x}_0 \sim q(\mathbf{x}_0)$、均匀采样 $t \sim \operatorname{Uniform}(\{1,\dots,T\})$、采样 $\boldsymbol{\epsilon} \sim \mathcal{N}(\mathbf{0}, \mathbf{I})$、对 $\nabla_\theta \|\boldsymbol{\epsilon} - \boldsymbol{\epsilon}_\theta(\sqrt{\bar{\alpha}_t}\mathbf{x}_0 + \sqrt{1-\bar{\alpha}_t}\boldsymbol{\epsilon}, t)\|^2$ 执行梯度下降步、直至收敛的终止条件，完整保留原文记号）；
       - `<a id="algorithm2"></a>` + `#### Algorithm2:`（原题名 `Sampling`，逐行/逻辑块解释初始化 $\mathbf{x}_T \sim \mathcal{N}(\mathbf{0}, \mathbf{I})$、从 $t=T,\dots,1$ 逆序循环、$t>1$ 时采样 $\mathbf{z} \sim \mathcal{N}(\mathbf{0},\mathbf{I})$ 而 $t=1$ 时 $\mathbf{z}=\mathbf{0}$ 的分支、更新式 $\mathbf{x}_{t-1} = \frac{1}{\sqrt{\alpha_t}}\left(\mathbf{x}_t - \frac{1-\alpha_t}{\sqrt{1-\bar{\alpha}_t}}\boldsymbol{\epsilon}_\theta(\mathbf{x}_t, t)\right) + \sigma_t \mathbf{z}$ 及最终返回 $\mathbf{x}_0$）；
       - 严格遵守四级条目零空行紧凑排版，以及 `Algorithm2:` 结束后紧接 `# Overall Review` 零空行。
  4. `# Overall Review`：完整六项标准标签（`主要贡献：`、`技术优点：`、`潜在不足：`、`相关工作定位：`、`启发与延伸：`、`适合谁读：`），区分论文证据与待检验边界。

---

## 4. 禁止事项（Anti-Pattern Guards）

- **严禁修改 `skills/staged-paper-reading/` 下的任何文件**（本阶段 skill 运行时目录保持零改动）。
- **严禁修改 `README.md`、`assets/*.svg`、`examples/attention-is-all-you-need.md`、`docs/plans/0*.md`、`docs/plans/reviews/*`**。
- **严禁引入第三方 Python 包**，严禁发起任何网络请求。
- **严禁在 `evals/fixtures/*.state.json` 中写入任何本机绝对路径**（必须使用 `{{READING_MD_PATH}}`）。
- **严禁在 `tests/test_eval_harness.py` 中触发递归调用 `unittest`**（必须传 `--skip-unittest`）。
- **严禁在 `examples/algorithm-snippet.md` 中自造原文未定义的辅助符号、添加页码或出现任何校验 warning/error**。

---

## 5. 验收检查清单（Verification Checklist）

提交前必须在仓库根目录运行以下全部命令并确保 100% 通过：

```bash
# 1. 一键运行完整离线回归评测（含结构/SSOT、样例与模板、cases schema、正反 fixture 矩阵与全部 unittest）
python evals/run_eval_checks.py

# 2. 验证 JSON 输出模式（带 --skip-unittest 快速复核）
python evals/run_eval_checks.py --skip-unittest --format json

# 3. 单独复核新增的 Algorithm 示范片段（要求 0 error 0 warning）
python skills/staged-paper-reading/scripts/validate_reading_md.py examples/algorithm-snippet.md --final

# 4. 单独运行全量 unittest（确认无递归且全绿）
python -m unittest discover -s tests -v

# 5. 确认改动范围干净，skills/staged-paper-reading/ 与 README.md 等零改动
git status
git diff --stat
```

---

## 6. 提交与交付要求

1. 在 `docs/plans/reports/05-report.md` 写入简洁的 Phase 5 执行报告，包含：
   - 新增文件清单与评测矩阵覆盖摘要；
   - 第 5 节全部验收命令的实际完整输出。
2. 提交到 `refactor/v2-optimization` 分支并推送至远端：
   - 推荐 commit message：`test(phase-5): add offline eval regression suite and DDPM algorithm example`
3. 推送完成后通知用户，由架构/审核端拉取审核。
