# Staged Paper Reading v2 优化总计划（Master Plan）

> 协作模式：**架构/审核端（Architect & Reviewer）制定计划并逐阶段发布执行提示词 → 执行端（Executor）拉取 `refactor/v2-optimization` 分支执行并提交 → 审核端拉取审核通过后再发布下一阶段提示词。**

---

## 1. 优化目标与已锁定决策

本次优化在保留 `staged-paper-reading` 核心认知脚手架与学术严谨性的前提下，全面推进以下四个方向：

1. **核心瘦身与单一事实源（SSOT）**：大幅压缩重复规则和上下文开销，把散落在 6–10 个文件中的格式与流程约束收敛到各自唯一的权威位置；移除历史遗留的“已取消旧功能”措辞。
2. **确定性脚本兜底**：引入纯 Python 标准库校验脚本，将 60+ 条依赖 Prompt 反复叮嘱的机械排版、数学定界符、强调隔离、页码禁用、锚点闭环检查全部自动化，降低模型长文漏检率。
3. **外部依赖解耦**：将 `anti-defensive-writing` 的核心中文技术表达原则提炼内置，外部 skill 降级为可选增强，恢复开箱即用。
4. **执行机制与能力扩展**：补齐分模块增量落盘、Sidecar 状态持久化、分级原文取源（arXiv `.tex` 源码优先）、命名阅读档位（`Quick` / `Standard` / `Full-Auto`）、官方代码仓库对照可选分支，以及轻量 `evals/` 回归评测集。

### 已锁定的不可妥协约束（Invariants）

- **个人默认格式原样保留**：
  - 文件中重点仍默认使用 `<font color="#ff0000">...</font>`（重点二级标题包裹编号与标题，最重要图表包裹完整编号与冒号），禁用强调星标。
  - 数学双定界符保留：聊天讲解用 `\(...\)` 与独立 `\[...\]`；所有保存的阅读 Markdown 用 `$...$` 与独立 `$$`；所有数学节点严格位于红色、加粗、斜体等强调标记之外。
  - 紧凑空行与表格块边界保留：图表/算法四级条目全紧凑（零空行）；普通二级小节标题后及段间零空行、节末一行空行；Markdown 表格前留一行空行，后接正文留一行空行、后接下一四级条目不留空行。
  - 严格禁用原文页码、页数与页码范围备注；严格沿用论文原文符号，禁止新增讲解辅助符号或临时别名。
  - 单一累计完整阅读 Markdown（`reading_md_path`），文件以论文题名开头，无 frontmatter / 元信息开场。
  - 正文全部 `Algorithm`（含实验章）仍为第二次阅读必讲任务。
- **60 秒等待机制升级**：默认改为**显式二选一确认**（给出快捷回复选项）；仅当宿主环境明确提供可中断异步定时唤醒能力时，才启用 60 秒未回答默认否（且依然不适用于第一阶段两选择、结论替代、材料缺失与范围澄清）。
- **目录洁净约束**：`skills/staged-paper-reading/` 内仅存放运行时必需资源（`SKILL.md`、`LICENSE`、`scripts/`、`references/`、`assets/`）。计划文档（`docs/plans/`）、单元测试（`tests/`）、回归评测（`evals/`）、示例（`examples/`）与 `README.md` 均放在仓库根目录。

---

## 2. Phase 0：文档盘点与基线审计（已完成）

### 2.1 基线体量统计（基于 commit `d854a6d`）

| 文件 | 字符数 | 行数 | 字节数 | 高频否定词计数 |
| :--- | ---: | ---: | ---: | ---: |
| `skills/staged-paper-reading/SKILL.md` | 13,585 | 192 | 34,051 | 83 |
| `skills/staged-paper-reading/references/reading-markdown.md` | 5,718 | 84 | 14,110 | 41 |
| `skills/staged-paper-reading/references/second-read-and-summary.md` | 3,760 | 79 | 9,550 | 27 |
| `skills/staged-paper-reading/references/figures-and-tables.md` | 2,951 | 76 | 7,709 | 9 |
| `skills/staged-paper-reading/assets/full-reading-template.md` | 2,417 | 54 | 5,689 | 11 |
| `skills/staged-paper-reading/references/formula-derivation.md` | 1,898 | 41 | 5,242 | 24 |
| `skills/staged-paper-reading/references/choices-and-waiting.md` | 1,810 | 42 | 5,030 | 16 |
| `skills/staged-paper-reading/references/first-read.md` | 1,795 | 66 | 4,787 | 9 |
| `skills/staged-paper-reading/references/algorithms.md` | 1,621 | 31 | 4,129 | 7 |
| `skills/staged-paper-reading/references/structure-adaptation.md` | 1,430 | 40 | 3,658 | 7 |
| `skills/staged-paper-reading/references/notation.md` | 1,423 | 28 | 3,783 | 11 |
| **合计（11 个 Markdown 文件）** | **38,408** | **733** | **97,738** | **245** |

### 2.2 跨文件规则重复矩阵与目标单一事实源（SSOT）

| 规则主题 | 现存重复分布（文件与行号） | 重构后唯一权威位置（SSOT） |
| :--- | :--- | :--- |
| 格式、标题层级、红色重点 | `SKILL.md`:26–37,50–51,58,166–170,182–184；`reading-markdown.md`:25–37,65,79–80；`full-reading-template.md`:22,32,44,47–54；`figures-and-tables.md`:5,61,65,72,76；`algorithms.md`:21–25；`first-read.md`:3；`formula-derivation.md`:36–37,41；`notation.md`:20,22–23；`second-read-and-summary.md`:3,7,20,66 | `references/reading-markdown.md`（+ `scripts/validate_reading_md.py` 强制校验） |
| 数学定界符、强调隔离与表格 `|` | `SKILL.md`:28,33,49,51,56–58,167,184；`reading-markdown.md`:49–65,82；`full-reading-template.md`:17,24,54；`figures-and-tables.md`:57,72；`first-read.md`:3；`formula-derivation.md`:37–38,41；`notation.md`:23；`algorithms.md`:25；`second-read-and-summary.md`:3 | `references/reading-markdown.md`（+ `scripts/validate_reading_md.py` 强制校验） |
| 空行与 Markdown 表格块边界 | `SKILL.md`:32,35,37,167,182；`reading-markdown.md`:31,33–34,42,79–80；`full-reading-template.md`:17,54（L25 自身违规）；`figures-and-tables.md`:3,5,57,72；`first-read.md`:3；`algorithms.md`:25；`notation.md`:22；`second-read-and-summary.md`:3 | `references/reading-markdown.md`（+ `scripts/validate_reading_md.py` 强制校验） |
| 禁用原文页码与页数备注 | 10/11 个文件共 38 处（仅 `algorithms.md` 未重复） | `SKILL.md` 核心不变式 1 条 + `scripts/validate_reading_md.py` 强制校验 |
| 单一文件 `reading_md_path` 生命周期 | 10/11 个文件共 44 处 | `SKILL.md` 顶层不变式 1 条 + `references/reading-markdown.md` 完整生命周期 |
| 原文公式符号禁造辅助记号 | `SKILL.md`:24,39–44,131,180；`full-reading-template.md`:17,24,54；`reading-markdown.md`:58；`notation.md`:10–11,14；`formula-derivation.md`:8,19,31；`algorithms.md`:14,17；`second-read-and-summary.md`:41 | `SKILL.md` 核心不变式 1 节（其他文件不复述） |
| 两项选择、计数与等待机制 | `SKILL.md`:64,66,82,85,88,97–106,113,125,139,147,149,186；`choices-and-waiting.md`:5–42；`first-read.md`:59–66；`figures-and-tables.md`:68；`second-read-and-summary.md`:12,16–17,45,56,60–62；`structure-adaptation.md`:16,35–36 | `references/choices-and-waiting.md`（`SKILL.md` 仅留状态机与路由表） |
| 历史废弃提醒（Part 2 / 精简笔记） | `SKILL.md`:15–16,30,55,159,169,171；`full-reading-template.md`:54；`figures-and-tables.md`:5,72；`first-read.md`:66；`reading-markdown.md`:3,11,84；`second-read-and-summary.md`:3,79 | **彻底删除**（升级迁移说明只留在根目录 `README.md`） |
| `anti-defensive-writing` 写作约束 | `SKILL.md`:20–24,170,177；`reading-markdown.md`:8,72,81；`algorithms.md`:31；`full-reading-template.md`:54 | `SKILL.md` 内置精炼 6 条写作原则 + 外部 skill 降级为可选增强 |

### 2.3 Phase 0 发现的已确认边界与待修 Defect

1. **`examples/attention-is-all-you-need.md` 现存违规项**：
   - L1 标题带后缀 `· 格式片段`，L3 含 HTML 注释 `<!-- ... -->`；
   - L7–18 缺少 `## 1.Title & Authors`；
   - L32、L79、L81 使用了原文公式 (1) 未定义的辅助掩码符号 `$M$`（直接违反 `SKILL.md`:42）；
   - L39 使用了原文未定义的 `$h_t=f(h_{t-1},x_t)$`；
   - L117 在 `#### Table3:` 后多出一个空行（违反紧凑条目规则 `SKILL.md`:35）；
   - L120–125 `Overall Review` 标签被缩写为“贡献/优点/不足/定位/延伸/适合”，未对齐模板六项标准名称。
2. **`skills/staged-paper-reading/assets/full-reading-template.md` 现存缺陷**：
   - L25 在 `## 3.Method` 正文段落间多出一行空行，违反自身规则；
   - L54 存在 1,100+ 字符的超长 HTML 注释（Phase 2 清理）。
3. **规则边界明确化（校验脚本与重构文档共同遵守）**：
   - **H1 间距**：允许并推荐 `# 题名`、`# First Time`、`# Second Time`、`# Overall Review` 后保留 1 行空行；紧接在 `####` 条目之后的 `# Overall Review` 前保持 0 空行（与 `full-reading-template.md` 一致）。
   - **附录编号**：遵循 `FigA1:`、`TableS1:`、`AlgorithmA1:`（前缀后无空格无句点；若原文为 `Fig. A.1`，统一去点写为 `FigA1:` 并在正文注明原写法）。
   - **文件内纯文字加粗**：禁止包裹任何数学节点；正文组织标签优先纯文字或红色重点，表格表头允许纯文字加粗。
   - **自绘 Mermaid 降级图片**：原论文图片/截图嵌入为禁止项；如确实因环境不支持 Mermaid 而附自绘局部流程 SVG/PNG，校验脚本默认报 warning（或通过 `--allow-diagram-img` 显式放行），确保不误杀合法降级方案。
4. **GitHub 仓库简介过时**：当前仍描述为“四阶段阅读 Skill … 自动精简笔记”，将在 Phase 6 收尾时更新。
5. **本地 Magpie 同步提示**：本地 `.gemini/config/skills/staged-paper-reading` 由 `C:\Users\noahx\.config\magpie\library\skills\staged-paper-reading` 同步管理；所有开发先在 GitHub 仓库完成并合并，最终部署时再同步到 Magpie 源目录。

---

## 3. 分阶段实施路线图（6 个串行门控阶段）

| 阶段 | 名称 | 核心交付物 | 预计状态 |
| :--- | :--- | :--- | :--- |
| **Phase 1** | 确定性校验脚本与样例合规对齐 | `skills/staged-paper-reading/scripts/validate_reading_md.py`、`tests/test_validate_reading_md.py`、修正 `examples/attention-is-all-you-need.md` 与模板 L25 空行 | **✅ 审核通过（`8c3eadb` → `f7e30eb`）** |
| **Phase 2** | 核心规则瘦身、SSOT 重构与写作依赖解耦 | 重构 `SKILL.md`（≤4,500 字符）、`references/*.md` 去重、`full-reading-template.md` 清理、内置精炼反防御写作原则、60 秒等待改默认显式确认 | **✅ 审核通过（`4ae3a96`，总字符 -54.3%）** |
| **Phase 3** | 执行机制升级（增量落盘 + Sidecar 状态 + 分级取源） | `scripts/reading_state.py` + 单测、校验脚本 `--state` 覆盖检查、`references/source-acquisition.md`（含 arXiv `.tex` 优先）、Second Time 分模块增量落盘协议 | **✅ 审核通过（`1f26d19`，73 项单测全绿）** |
| **Phase 4** | 阅读体验扩展（阅读档位 + 官方代码对照） | `Quick` / `Standard` / `Full-Auto` 阅读档位与无缝升级路径、`references/code-verification.md` 官方源码差异核对可选分支 | **✅ 审核通过（`e37ebb3`，12 份指南全一级直链）** |
| **Phase 5** | 回归评测集与算法示例补全 | 根目录 `evals/`（6 类回归场景 + 正反 fixture + 一键回归检查脚本）、`examples/` 补充真实带 Algorithm 的跳转示范片段 | **✅ 审核通过（`ed6479a`，6/6 离线评测 + 77 单测全绿）** |
| **Phase 6** | 文档全景同步、终验与发布收尾 | 更新 `README.md` 与 `assets/*.svg`、全量测试与体量对比审计、生成合并 PR 摘要、GitHub Description 更新文案与本地 Magpie 同步指引 | **✅ 审核通过（`d70dd23`，全部 6 阶段收官）** |

---

## 4. 架构端 ↔ 执行端协作与审核门控协议

1. **分支约定**：全部工作在 `refactor/v2-optimization` 分支进行，禁止直接推送到 `main`。
2. **文件所有权**：
   - `docs/plans/0*.md` 由**架构/审核端**维护；执行端**禁止修改**这些计划与提示词文件。
   - 执行端每次完成一个阶段后，需在 `docs/plans/reports/<阶段号>-report.md` 写入简洁执行报告（列出改动文件、执行的验证命令及完整输出结果、任何未决说明）。
3. **串行门控流程**：
   - 架构端提交并推送 `docs/plans/0X-phase-*.md` →
   - 执行端 `git pull origin refactor/v2-optimization` → 严格按该文件提示词完成本阶段实现与全部验收命令 → 提交（如 `feat(phase-X): ...`）并 `git push origin refactor/v2-optimization` →
   - 架构端 `git pull`，逐文件审查 diff 并独立重跑验证命令 →
   - 审核发现问题时，架构端在 `docs/plans/reviews/0X-review.md` 记录缺陷并退回修复；审核通过后，架构端再提交并推送 `docs/plans/0(X+1)-phase-*.md`。
4. **跨平台与零额外依赖约定**：
   - `skills/staged-paper-reading/scripts/` 下全部脚本必须仅使用 **Python 3.10+ 标准库**，使用 `pathlib` 和显式 `encoding="utf-8"`，在 Windows PowerShell 与 Linux/macOS Bash 下均可直接运行（调用方式统一写作 `python scripts/<name>.py ...`）。
   - 所有 Markdown 内部引用路径统一使用正斜杠 `/`。
