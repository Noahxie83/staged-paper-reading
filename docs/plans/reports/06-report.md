# Phase 6 执行报告：文档全景同步、终验与发布收尾

执行基线为 `00e39bb`（Phase 1–5 全部审核通过，分支 `refactor/v2-optimization`）。在 Linux、Python 3.12.3 环境下完成门面文档 `README.md` 与两张 SVG 流程图的 v2 全景同步，并一次性跑通第 5 节全部验收检查：6/6 离线回归检查（含 77 项单元测试）、README 全部 23 处本地链接与 HTML 锚点校验、两份 SVG 合法 XML 校验及 `git diff --check` 均以退出码 `0` 通过。

---

## 1. 改动文件清单与核对说明

本阶段严格遵守边界约束，**未修改** `skills/staged-paper-reading/`、`evals/`、`tests/`、`examples/`、`assets/cover.png`、`assets/nav-*.svg`、`docs/plans/0*.md` 或 `docs/plans/reviews/*` 中的任何文件，仅改动以下 4 份文件：

| 文件 | 变更性质 | 核心同步与核对要点 |
| :--- | :--- | :--- |
| `README.md` | 翻新 | 1. 顶部副标题与简介更新为 v2 完整能力（`Quick`/`Standard`/`Full-Auto` 档位、算法必讲、`R01`–`R12` 确定性校验、Sidecar 状态、arXiv `.tex` 取源、零外部硬依赖）。<br>2. `#workflow` 更新 Mermaid 流程图与阶段表，移除过时“实际等待 60 秒，未答默认否”表述，改为默认显式确认（宿主支持时可选 60 秒异步默认否），新增三档阅读模式对比表、分级取源与可选官方代码仓库只读对照说明。<br>3. `#start` 保留 `scripts/`、`references/`、`assets/` 安装要求；移除 `anti-defensive-writing` 强制依赖（降级为可选增强，直链 `SKILL.md#内置写作原则`）；修复历史断链 `#默认写作-skill` 与 `#文本格式限定`；补充 Python 3.10+ 零依赖与优雅降级说明及 `Quick`/升级/`Full-Auto`/代码对照自然中文用法示例。<br>4. `#notes` 并列展示 Transformer 与 DDPM 两份 `0 error, 0 warning` 示范片段，并在折叠块补充 4 条边界细则与 `R01`–`R12` 校验说明。<br>5. `#files` 完整导航 1 份入口、1 份模板、12 份 `references/*.md` 与 3 份 `scripts/*.py`，新增 3 条最常用本地校验与离线回归命令。 |
| `assets/workflow.svg` | 同步更新 | 保持 `1280×440` 画布与编辑部暖米配色（`#f5f2e9` / `#173b42` / `#526c6c` / `#8fa9a4`）；更新 `<desc>`、`Second Time` 为 `Notation, close reading, algorithms` + `Figures & equations by choice`，补齐三列平衡副标及底部总括条 `Quick / Standard / Full-Auto · Every stage and Q&A updates & validates one cumulative Markdown file.`；全部文字在画布宽度内不裁切、不重叠，已验证为合法 XML。 |
| `assets/reading-flow.svg` | 同步更新 | 保持 `960×356` 画布、暖米/陶土红配色（`#f5f2e9` / `#173b42` / `#526c6c` / `#d8dfd8` / `#b44d2c`）、原有 `.trace`/`.ink`/`.finish` 动画及 `@media(prefers-reduced-motion:reduce)` 无障碍静态回退；更新 `<desc>`、顶部副标、`Second Time` 副标题为 `正文精读与算法详解，图表公式按需展开`（18 字 × 14px ≈ 252px，位于 `x=36..288`，完全落在 `x=36..300` 区间内不与 `x=308` 连线重叠）、右侧卡片标头 `同一份文件 · 自动校验` 及底注 `每轮答疑与代码对照也保存在这里，自动校验后交付。`；已验证为合法 XML。 |
| `docs/plans/reports/06-report.md` | 新增 | 记录本阶段改动、v1→v2 全景演进对比审计、第 5 节完整实测输出及发布三件套（PR 摘要、GitHub Description 文案、本地 Magpie 同步指引）。 |

---

## 2. v1（`d854a6d`）→ v2（当前）全景演进对比审计

### 2.1 核心指标总览

| 维度 | v1 基线（`d854a6d`） | v2 当前（`refactor/v2-optimization`） | 变化幅度 / 演进成果 |
| :--- | ---: | ---: | :--- |
| 入口 `SKILL.md` 字符数 | 13,585 | **4,329** | **-68.1%**（满足 ≤4,500 门限） |
| 入口 `SKILL.md` 行数 | 192 | **80** | **-58.3%**（满足 ≤140 门限） |
| 入口 `SKILL.md` 字节数 | 34,051 | **9,127** | **-73.2%** |
| 运行时 Markdown 总量（全集） | 11 份 / 38,408 字符 / 733 行 | **14 份 / 24,819 字符 / 566 行** | 含 3 份新增扩展指南总字符仍 **-35.4%**（满足 ≤25,000 门限） |
| 运行时 Markdown 总量（原 11 份同口径） | 11 份 / 38,408 字符 | **11 份 / 19,547 字符** | **-49.1%**（跨文件重复全面收口至 SSOT） |
| 运行时 Markdown 字节数（全集） | 97,738 | **54,931** | **-43.8%** |
| 自动化脚本数量（Python 3.10+ 标准库） | 0 | **3** | `validate_reading_md.py`（974 行）、`reading_state.py`（478 行）、`fetch_arxiv_source.py`（334 行） |
| 离线单元测试数量（`tests/`） | 0 | **77** | 覆盖校验规则、状态机并发与覆盖检查、arXiv 安全解压、评测框架 |
| 离线回归评测矩阵（`evals/`） | 0 | **6 场景 + 17 正反 fixtures** | `evals/cases.json` + 5 valid / 12 invalid fixtures（100% 覆盖 `R01`–`R12`）+ `evals/run_eval_checks.py` |
| 外部硬依赖数量 | 1 | **0** | 内置 6 条反防御技术写作原则，`anti-defensive-writing` 降级为可选增强 |
| 合规格式示范片段（`examples/`） | 1（含 6 类违规） | **2（全部 0 error, 0 warning）** | 修正 `attention-is-all-you-need.md`，新增 `algorithm-snippet.md`（DDPM 双算法示范） |
| 推进确认默认机制 | 60 秒未答默认否 | **默认显式确认 + 快捷回复** | 仅宿主明确支持可中断异步唤醒时可选 60 秒默认否 |
| 阅读档位与扩展能力 | 单一固定流程 | **3 档位 + 分级取源 + 代码对照** | `Quick`（原位无损升级）/ `Standard` / `Full-Auto`；arXiv `.tex` 优先；Sidecar 状态；只读官方代码核对 |

### 2.2 运行时 Markdown 文件体量明细（v1 vs v2）

| 运行时文件（`skills/staged-paper-reading/`） | v1 字符数 | v2 字符数 | v2 行数 | v2 字节数 | 说明 |
| :--- | ---: | ---: | ---: | ---: | :--- |
| `SKILL.md` | 13,585 | 4,329 | 80 | 9,127 | 收口为状态机、核心不变式、内置写作原则与 12+3+1 一级路由表 |
| `references/reading-markdown.md` | 5,718 | 4,563 | 77 | 9,617 | 格式/排版/锚点/数学/Sidecar 唯一权威事实源（SSOT） |
| `references/second-read-and-summary.md` | 3,760 | 2,676 | 74 | 5,998 | 增补 Second Time 分模块增量落盘协议与总结回查 |
| `references/figures-and-tables.md` | 2,951 | 1,181 | 32 | 3,131 | 移除重复格式规则，聚焦图表与子图深度解读 |
| `assets/full-reading-template.md` | 2,417 | 1,015 | 53 | 1,683 | 清理超长 HTML 注释与空行违规，通过 `--final` 零告警 |
| `references/formula-derivation.md` | 1,898 | 966 | 28 | 2,586 | 去重收口，保留推导/定义/设计选择分类与符号严谨性 |
| `references/choices-and-waiting.md` | 1,810 | 1,437 | 32 | 3,779 | 升级为默认显式确认与可选异步 60 秒超时 SSOT |
| `references/first-read.md` | 1,795 | 912 | 29 | 2,372 | 去重精炼，聚焦标题/作者/摘要四要素/结论解读 |
| `references/algorithms.md` | 1,621 | 840 | 21 | 2,074 | 保留全部正文（含实验章）算法必讲与集中跳转规范 |
| `references/structure-adaptation.md` | 1,430 | 1,053 | 34 | 2,431 | 保留无独立结论/理论/综述/混合章节适配规则 |
| `references/notation.md` | 1,423 | 575 | 14 | 1,457 | 去重精炼，聚焦核心符号与参数表构建 |
| `references/reading-modes.md` | — | 1,986 | 33 | 3,386 | **Phase 4 新增**：`Quick` / `Standard` / `Full-Auto` 与原位升级 |
| `references/code-verification.md` | — | 1,766 | 34 | 3,654 | **Phase 4 新增**：可选官方代码仓库只读六维核查 |
| `references/source-acquisition.md` | — | 1,520 | 25 | 3,636 | **Phase 3 新增**：版本锁定与 arXiv `.tex` 优先三级取源 |
| **合计** | **38,408** | **24,819** | **566** | **54,931** | **总字符 -35.4%，总字节 -43.8%** |

---

## 3. 第 5 节全部终验命令实测输出

以下命令均在仓库根目录（`Python 3.12.3`）执行，退出码均为 `0`。

### 3.1 `python evals/run_eval_checks.py`

退出码 `0`。

```text
[PASS] skill_structure_and_ssot
  skill_chars = 4329
  skill_lines = 80
  runtime_md_chars = 24819
  runtime_md_files = 14
  references_count = 12
  scripts_count = 3
[PASS] examples_and_template
  files
    {'path': 'examples/attention-is-all-you-need.md', 'error_count': 0, 'warning_count': 0}
    {'path': 'examples/algorithm-snippet.md', 'error_count': 0, 'warning_count': 0}
    {'path': 'skills/staged-paper-reading/assets/full-reading-template.md', 'error_count': 0, 'warning_count': 0}
[PASS] eval_cases_schema
  case_ids
    case-01-standard-heavy-empirical
    case-02-missing-conclusion
    case-03-body-algorithms-with-exp
    case-04-abstract-only-incomplete
    case-05-quick-to-standard-upgrade
    case-06-maintenance-guard
[PASS] valid_fixtures
  fixtures
    {'path': 'valid/quick-screening.md', 'error_count': 0, 'warning_count': 0, 'error_rules': [], 'warning_rules': [], 'coverage': {'error_count': 0, 'warning_count': 0}}
    {'path': 'valid/standard-algorithms-and-code.md', 'error_count': 0, 'warning_count': 0, 'error_rules': [], 'warning_rules': [], 'coverage': {'error_count': 0, 'warning_count': 0}}
    {'path': 'valid/incomplete-abstract-only.md', 'error_count': 0, 'warning_count': 1, 'error_rules': [], 'warning_rules': ['R12'], 'coverage': {'error_count': 0, 'warning_count': 1}}
    {'path': 'valid/heavy-empirical-first-time.md', 'error_count': 0, 'warning_count': 0, 'error_rules': [], 'warning_rules': []}
    {'path': 'valid/conclusion-decision-pending.md', 'error_count': 0, 'warning_count': 0, 'error_rules': [], 'warning_rules': []}
[PASS] invalid_fixtures
  fixtures
    {'path': 'invalid/r01-frontmatter.md', 'error_count': 3, 'warning_count': 0, 'error_rules': ['R01'], 'warning_rules': []}
    {'path': 'invalid/r02-out-of-order.md', 'error_count': 1, 'warning_count': 0, 'error_rules': ['R02'], 'warning_rules': []}
    {'path': 'invalid/r03-forbidden-h3-and-cjk-h2.md', 'error_count': 2, 'warning_count': 0, 'error_rules': ['R03'], 'warning_rules': []}
    {'path': 'invalid/r04-multiple-red-figures.md', 'error_count': 1, 'warning_count': 0, 'error_rules': ['R04'], 'warning_rules': []}
    {'path': 'invalid/r05-broken-anchor-link.md', 'error_count': 1, 'warning_count': 0, 'error_rules': ['R05'], 'warning_rules': []}
    {'path': 'invalid/r06-chat-math-in-file.md', 'error_count': 1, 'warning_count': 0, 'error_rules': ['R06'], 'warning_rules': []}
    {'path': 'invalid/r07-bare-pipe-in-table-math.md', 'error_count': 2, 'warning_count': 0, 'error_rules': ['R07'], 'warning_rules': []}
    {'path': 'invalid/r08-math-inside-red-font.md', 'error_count': 1, 'warning_count': 0, 'error_rules': ['R08'], 'warning_rules': []}
    {'path': 'invalid/r09-bad-compact-spacing.md', 'error_count': 1, 'warning_count': 0, 'error_rules': ['R09'], 'warning_rules': []}
    {'path': 'invalid/r10-page-number-locator.md', 'error_count': 1, 'warning_count': 0, 'error_rules': ['R10'], 'warning_rules': []}
    {'path': 'invalid/r11-embedded-image-and-missing-review.md', 'error_count': 2, 'warning_count': 0, 'error_rules': ['R11'], 'warning_rules': []}
    {'path': 'invalid/r12-pending-algorithm.md', 'error_count': 1, 'warning_count': 0, 'error_rules': ['R12'], 'warning_rules': []}
  covered_rules
    R01
    R02
    R03
    R04
    R05
    R06
    R07
    R08
    R09
    R10
    R11
    R12
[PASS] unit_tests
  exit_code = 0
  summary
    Ran 77 tests in 26.979s
    OK
6/6 checks passed
```

### 3.2 README 全链接/锚点与 SVG XML 校验脚本

退出码 `0`。

```text
README verified local Markdown links: 23
SVG valid XML: assets/workflow.svg
SVG valid XML: assets/reading-flow.svg
ALL PHASE 6 README & SVG CHECKS PASSED!
```

### 3.3 `git status` / `git diff --stat` / `git diff --check`（写入本报告前）

退出码 `0`（`git diff --check` 无任何空白或换行告警）。

```text
On branch refactor/v2-optimization
Your branch is up to date with 'origin/refactor/v2-optimization'.

Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   README.md
	modified:   assets/reading-flow.svg
	modified:   assets/workflow.svg

no changes added to commit (use "git add" and/or "git commit -a")

 README.md               | 210 ++++++++++++++++++++++++++++++------------------
 assets/reading-flow.svg |  10 +--
 assets/workflow.svg     |  10 ++-
 3 files changed, 141 insertions(+), 89 deletions(-)
```

---

## 4. 发布收尾三件套（可直接复制使用）

### 4.1 GitHub Pull Request 标题与完整 PR Body（`refactor/v2-optimization` → `main`）

**建议 PR 标题**：

```text
feat(v2): SSOT slimming, deterministic R01-R12 validator, reading modes, arXiv .tex & eval suite
```

**建议 PR Body**：

````markdown
## 概览

本 PR 完成 `staged-paper-reading` v2 全面架构升级（Phase 1–6 全阶段串行门控验收通过），在严格保留既有个人排版规范、原文公式符号不变式、正文 Algorithm 必讲与单一累计 Markdown 工作流的前提下，实现核心规则瘦身、确定性脚本兜底、外部依赖解耦、执行机制与阅读体验升级，并建立离线回归评测闭环。

## 核心演进（Phase 1–6）

- **Phase 1 — 确定性校验脚本与合规对齐**：新增纯 Python 3.10+ 标准库校验器 `skills/staged-paper-reading/scripts/validate_reading_md.py`（覆盖 `R01`–`R11` 机械排版、双定界符、强调隔离、表格竖线、页码禁用、锚点闭环及 `--fix` 自动修复），修正 `examples/attention-is-all-you-need.md` 与模板空行缺陷。
- **Phase 2 — 核心瘦身、SSOT 重构与外部依赖解耦**：重构 `SKILL.md` 与 `references/*.md`，将散落多处的规则收敛至单一事实源；内置 6 条精炼反防御技术写作原则，将 `anti-defensive-writing` 降级为可选增强，恢复零外部硬依赖开箱即用；将推进确认默认机制升级为“显式二选一确认 + 快捷回复”（仅宿主明确支持可中断异步唤醒时可选 60 秒默认否）。
- **Phase 3 — 增量落盘、Sidecar 状态与分级取源**：新增 `scripts/reading_state.py`（JSON Sidecar 状态持久化与跨会话恢复）、校验脚本 `--state` 联动覆盖检查（`R12`）、`scripts/fetch_arxiv_source.py`（版本化 arXiv `.tex` 源码安全拉取与主文件/宏定位）及 `references/source-acquisition.md`；Second Time 升级为分模块增量落盘。
- **Phase 4 — 阅读档位与官方代码只读对照**：新增 `references/reading-modes.md`（`Quick` 快筛及原位无损升级 / `Standard` 默认 / `Full-Auto` 一键全通与未决选择保护）与 `references/code-verification.md`（可选官方代码仓库只读六维差异核查，同文件落盘并回链总结）。
- **Phase 5 — 离线回归评测集与算法示范**：新增根目录 `evals/`（6 类人工复核场景 `evals/cases.json`、17 份覆盖 `R01`–`R12` 的正反例夹具与一键离线评测入口 `evals/run_eval_checks.py`），并补充 DDPM 双算法跳转示例 `examples/algorithm-snippet.md`。
- **Phase 6 — 文档全景同步与终验收尾**：全面翻新 `README.md`（修清全部失效锚点与过时描述，覆盖 12 份指南与 3 份脚本完整导航）、同步更新 `assets/workflow.svg` 与 `assets/reading-flow.svg` 并跑通全量终验。

## 关键量化对比（v1 `d854a6d` → v2）

| 指标 | v1 | v2 | 变化 |
| :--- | ---: | ---: | :--- |
| 入口 `SKILL.md` 体量 | 13,585 字符（192 行） | **4,329 字符（80 行）** | **-68.1%** 字符 / **-58.3%** 行数 |
| 运行时 Markdown 总量 | 11 份 / 38,408 字符 | **14 份 / 24,819 字符** | 含 3 份新增扩展指南仍 **-35.4%**（原 11 份口径 **-49.1%**） |
| 内置自动化脚本（零第三方依赖） | 0 | **3** | `validate_reading_md.py`、`reading_state.py`、`fetch_arxiv_source.py` |
| 离线单元测试 | 0 | **77** | 全量通过 |
| 离线回归评测 | 0 | **6 场景 + 17 fixtures** | 100% 覆盖 `R01`–`R12` |
| 外部硬依赖 | 1 | **0** | 开箱即用 |

## 升级说明

- 升级用户请直接用新的 `skills/staged-paper-reading/` 目录完整替换旧目录（确保保留 `scripts/`、`references/`、`assets/`），并移除旧版已退役的 `references/reading-notes.md` 与 `assets/reading-note-template.md`。
- 历史阅读笔记不会因升级自动改写。

## 验收结果

- `python evals/run_eval_checks.py`：**6/6 checks passed**（含 `skill_structure_and_ssot`、`examples_and_template`、`eval_cases_schema`、`valid_fixtures`、`invalid_fixtures`、`unit_tests` 全部 77 项测试 `OK`）。
- `README.md` 全部 23 处本地 Markdown 链接、HTML 资源与锚点校验通过，零断链、零过时锚点。
- `assets/workflow.svg` 与 `assets/reading-flow.svg` 合法 XML 校验通过，保留原有暖米视觉规范与无障碍动效回退。
````

---

### 4.2 GitHub Repository Description 建议更新文案（均 ≤120 字符）

用于替换当前已过时的旧简介（“四阶段阅读 Skill … 自动精简笔记”）：

- **中文推荐版（68 字符）**：
  ```text
  面向模型与算法论文的分阶段精读 Skill：三档模式、arXiv 源码优先、算法必讲、R01–R12 自动校验与累计 Markdown。
  ```
- **英文推荐版（109 字符）**：
  ```text
  Staged ML/algorithm paper-reading skill: 3 modes, arXiv .tex first, R01-R12 checks & one cumulative Markdown.
  ```
- **极简中英版（66 字符）**：
  ```text
  分阶段论文精读 Skill：三档阅读模式、arXiv 源码优先、算法必讲与 R01–R12 自动校验，单文件累计 Markdown。
  ```

---

### 4.3 本地 Magpie 同步部署指引（合并 PR 后执行）

> **重要提醒**：本机 `.gemini/config/skills/staged-paper-reading` 由 Magpie 源目录 `C:\Users\noahx\.config\magpie\library\skills\staged-paper-reading` 托管同步。**请勿直接修改目标 `.gemini/config/skills/` 目录**，否则下次 Magpie 同步会将其覆盖。

PR 合并到 `main` 后，请按以下步骤将 `skills/staged-paper-reading/` 同步到 Magpie 源目录并触发分发：

1. **在本地仓库拉取已合并的 `main` 分支**（在仓库根目录执行）：
   ```powershell
   git checkout main
   git pull --ff-only origin main
   ```

2. **使用 PowerShell `robocopy /MIR` 镜像同步到 Magpie 源目录**（自动清理旧版已退役的 `reading-notes.md` / `reading-note-template.md`，并排除本地缓存目录 `__pycache__`）：
   ```powershell
   $RepoSkill = "<你的本地仓库路径>\skills\staged-paper-reading"
   $MagpieSkill = "C:\Users\noahx\.config\magpie\library\skills\staged-paper-reading"

   # 可选：同步前先备份现有 Magpie 版本
   Copy-Item -Recurse -Force $MagpieSkill "${MagpieSkill}.bak-$(Get-Date -Format yyyyMMdd-HHmmss)"

   # 镜像同步运行时目录（robocopy 退出码 0-7 表示成功）
   robocopy $RepoSkill $MagpieSkill /MIR /XD __pycache__ /XF *.pyc
   ```

   *(如果在 WSL/Linux 环境下访问 Windows 磁盘，也可使用 `rsync` 等价命令：)*
   ```bash
   rsync -av --delete --exclude='__pycache__/' --exclude='*.pyc' \
     /home/noahxie/projects/staged-paper-reading/skills/staged-paper-reading/ \
     /mnt/c/Users/noahx/.config/magpie/library/skills/staged-paper-reading/
   ```

3. **触发 Magpie 同步并核验部署完整性**：
   - 在 Magpie 中执行同步，将其分发到 `.gemini/config/skills/staged-paper-reading`（及其他已绑定客户端目录）。
   - 核对同步后的目标目录仅包含运行时必需文件：`SKILL.md`、`LICENSE`、`assets/full-reading-template.md`、12 份 `references/*.md`、3 份 `scripts/*.py`，且无旧版 `reading-notes.md` / `reading-note-template.md` 残留。
   - 快速冒烟校验脚本可执行性：
     ```powershell
     python "C:\Users\noahx\.config\magpie\library\skills\staged-paper-reading\scripts\validate_reading_md.py" --help
     ```
