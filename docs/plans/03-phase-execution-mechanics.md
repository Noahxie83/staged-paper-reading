# Phase 3 执行提示词：执行机制升级（Sidecar 状态持久化 + 校验联动 + 分级取源 + 分模块增量落盘）

> **执行前提**：请先确认位于仓库根目录与分支 `refactor/v2-optimization`，并执行 `git pull --ff-only origin refactor/v2-optimization` 同步到最新提交（Phase 2 已于 `4ae3a96` 审核通过）。  
> **角色定位**：你是本阶段的执行端（Executor，推荐 Codex CLI）。请严格按本文件实现脚本、联动校验、取源指南、增量落盘协议及完整单元测试，验收通过后提交并推送至 `origin/refactor/v2-optimization`。

---

## 1. 本阶段目标

解决长论文阅读中的三大工程痛点（上下文压缩丢状态、PDF 公式提取失真、长文一次性生成后半段退化），同时保持阅读 Markdown 本身 100% 纯净无元信息：

1. **Sidecar 状态持久化 CLI**：新增 `skills/staged-paper-reading/scripts/reading_state.py`（纯 Python 3.10+ 标准库），在笔记外部独立记录论文版本、固定 `reading_md_path`、阶段、两项选择与图表/公式/算法清单，支持跨会话精准恢复与覆盖率检查。
2. **校验脚本状态联动（Rule `R12`）**：将 `skills/staged-paper-reading/scripts/validate_reading_md.py` 预留的 `--state <path>` 升级为真实的 Sidecar 路径一致性、锚点存在性与终稿覆盖完整性校验。
3. **分级原文取源指南与 arXiv `.tex` 辅助脚本**：新增 `skills/staged-paper-reading/references/source-acquisition.md` 与 `skills/staged-paper-reading/scripts/fetch_arxiv_source.py`（纯标准库、含路径穿越防护与离线 `--dry-run`），实现“arXiv 确定版本 `.tex` 优先 → 原生 PDF 原页视觉读取 → 终端按需局部页渲染”的三级取源策略。
4. **Second Time 分模块增量落盘协议**：更新 `references/second-read-and-summary.md`、`references/reading-markdown.md` 与 `SKILL.md`（严格守住 `SKILL.md` ≤ 4,500 字符 / ≤ 140 行与 Phase 2 全部 SSOT 断言）。
5. **完整离线单元测试**：新增 `tests/test_reading_state.py`、`tests/test_fetch_arxiv_source.py`，并扩展 `tests/test_validate_reading_md.py` 覆盖 `R12`。

---

## 2. 必读参考文档（开始编码前必须完整阅读）

- `docs/plans/00-master-plan.md`（全文，尤其是第 1 节不变式与第 4 节跨平台/零依赖约定）
- `skills/staged-paper-reading/SKILL.md`（当前 77 行，核对路由表与核心不变式位置）
- `skills/staged-paper-reading/scripts/validate_reading_md.py`（重点阅读 `parse_args`、`check_state`、`validate`、`check_structure`、`check_navigation`、`main`）
- `skills/staged-paper-reading/references/reading-markdown.md`（文件生命周期与校验闭环）
- `skills/staged-paper-reading/references/second-read-and-summary.md`（第二次阅读执行流程）
- `tests/test_validate_reading_md.py`（沿用其测试风格与 subprocess/unittest 习惯）

---

## 3. 实施任务清单

### Task 3.1：实现 Sidecar 状态管理脚本 `skills/staged-paper-reading/scripts/reading_state.py`

#### 技术与安全要求
- 仅使用 Python 3.10+ 标准库，显式 `encoding="utf-8"`（读取兼容 `utf-8-sig`），采用原子写回（临时文件 + `replace`），保留 Windows/Linux/macOS 跨平台兼容；入口加 `reconfigure(errors="backslashreplace")`。
- 默认 Sidecar 路径派生规则（避免在笔记目录堆满杂乱文件，同时不污染阅读 `.md`）：
  - 给定 `reading_md_path` 为 `<dir>/<stem>.md` 时，默认状态路径为 `<dir>/.staged-reading-state/<stem>.json`（由 helper 函数 `default_state_path(reading_md_path)` 统一计算；若用户显式传 `--state <path>` 则以显式路径为准）。

#### 标准 JSON Schema（`schema_version: 1`）
```json
{
  "schema_version": 1,
  "paper": {
    "title": "",
    "version": "",
    "source_type": "pdf",
    "source_ref": ""
  },
  "reading_md_path": "/abs/path/to/paper-reading.md",
  "initialized": true,
  "mode": "standard",
  "stage": "first_time",
  "choices": {
    "figures_tables": "pending",
    "formulas": "pending",
    "remaining": "pending"
  },
  "skipped_groups": [],
  "pending_questions": [],
  "notation": {
    "status": "pending",
    "count": 0
  },
  "inventory": {
    "sections": [],
    "figures_tables": [],
    "formulas": [],
    "algorithms": []
  },
  "updated_at": "2026-11-28T00:00:00Z"
}
```

严格枚举值约束：
- `paper.source_type`：`pdf` | `arxiv_tex` | `url` | `text`
- `mode`：`standard` | `quick` | `full_auto`（默认 `standard`，为 Phase 4 预留字段，本阶段不在文档中展开 `quick`/`full_auto` 交互）
- `stage`：`prepare` | `first_time` | `second_time` | `remaining` | `qa` | `overall_review` | `completed`
- `choices.figures_tables` / `choices.formulas`：`pending` | `yes` | `no` | `not_applicable`
- `choices.remaining`：`pending` | `yes` | `no`
- `skipped_groups` 元素：`First Time` | `Second Time` | `Overall Review`
- `notation.status`：`pending` | `done` | `not_applicable`
- `inventory` 条目字段与枚举：
  - `sections`：`id`（必填）、`title`、`scope`（`body_non_exp` | `experiment` | `appendix`）、`status`（`pending` | `done` | `skipped` | `missing`）
  - `figures_tables`：`id`（必填，如 `Fig1`、`Table2`、`FigA1`）、`anchor`（可选，默认由 `id` 小写生成，如 `fig1`）、`scope`（`body` | `appendix`）、`status`（`pending` | `done` | `skipped` | `missing`）、`subfigures`（字符串列表，默认 `[]`）
  - `formulas`：`id`（必填，如 `Eq1`、`Unnumbered-3.2-1`）、`location`、`kind`（`derivation` | `definition` | `empirical` | `cited` | `unproved`）、`scope`（`body` | `appendix`）、`status`（`pending` | `done` | `skipped` | `missing`）
  - `algorithms`：`id`（必填，如 `Algorithm1`）、`anchor`（默认小写，如 `algorithm1`）、`section`、`scope`（`body` | `appendix`）、`status`（`pending` | `done` | `missing`）

#### 必须实现的 CLI 子命令
1. `init`：
   - 参数：`--reading-md <path>`（必填，转为 `resolve()` 绝对路径写入）、`--title <str>`（必填）、`--version <str>`（默认 `""`）、`--source-type`（默认 `pdf`）、`--source-ref`（默认 `""`）、`--mode`（默认 `standard`）、`--stage`（默认 `prepare`）、`--state <path>`（可选，缺省按 `default_state_path` 自动创建父目录）、`--force`（无此标志且目标状态文件已存在时返回退出码 `2` 并报错，防止误覆写已有进度）、`--format {text,json}`。
2. `show`：
   - 参数：`--state <path>`（或 `--reading-md <path>` 自动定位默认 Sidecar 路径）、`--format {text,json}`（`text` 输出适合 Agent 上下文恢复的紧凑摘要：路径、版本、阶段、两项选择、未决问题、4 类清单的 `done/pending/missing/total` 统计；`json` 输出完整状态）。
3. `update`：
   - 参数：`--state <path>`（或 `--reading-md <path>`）、`--stage`、`--version`、`--source-type`、`--source-ref`、`--mode`、`--choice-figures`、`--choice-formulas`、`--choice-remaining`、`--notation-status`、`--notation-count`、`--add-skipped`、`--remove-skipped`、`--add-pending`、`--remove-pending`、`--clear-pending`、`--format {text,json}`。
   - 每次更新自动刷新 `updated_at`（UTC ISO-8601）。
4. `upsert-item`：
   - 参数：`--state <path>`（或 `--reading-md <path>`）、`--category {sections,figures_tables,formulas,algorithms}`（必填）、`--id <str>`（必填）、`--status`、`--scope`、`--anchor`、`--title`、`--section`、`--location`、`--kind`、`--subfigures`（英文逗号分隔）、`--format {text,json}`。
   - 若同类别已存在相同 `id`（大小写精确匹配）则原地合并更新提供的字段；否则追加新项并填充该类别合法默认值（校验枚举合法性）。
5. `check-coverage`：
   - 参数：`--state <path>`（或 `--reading-md <path>`）、`--reading-md <path>`（可选覆盖校验路径）、`--final`（可选）、`--format {text,json}`。
   - 核对并返回结构化覆盖检查结果（`ok`、`errors`、`warnings`、`summary`）：
     - 若传入的 `--reading-md`（解析后绝对路径）与 state 中 `reading_md_path` 不一致 → `error`；
     - `reading_md_path` 文件不存在 → `error`；
     - `body_non_exp` 章节仍有 `pending` → `error`（在 `--final` 或 `stage` 已到 `remaining`/`qa`/`overall_review`/`completed` 时；或始终报告未完成列表并设 `ok=False`）；
     - 任何 `body` `algorithms` 仍为 `pending` → `error`；
     - `choices.figures_tables == "yes"` 且存在 `body` `figures_tables` 仍为 `pending` → `error`；
     - `choices.formulas == "yes"` 且存在 `body` `formulas` 仍为 `pending` → `error`；
     - 若 `reading_md_path` 存在，读取其内容核对每个状态为 `done` 的 `figures_tables` 与 `algorithms` 条目在文中存在对应四级标题（`#### FigN:` / `#### TableN:` / `#### AlgorithmN:`），且若条目定义了 `anchor`，文件中存在对应 `<a id="..."></a>` → 缺失报 `error`；
     - 存在 `missing` 状态条目 → 报 `warning`（如实显现缺失材料，不静默忽略）；
     - 存在 `pending_questions` → 报 `warning`（`--final` 时报 `error`）。
   - 退出码：无 `error` 返回 `0`，存在 `error` 返回 `1`，参数或文件不可读返回 `2`。

---

### Task 3.2：升级 `skills/staged-paper-reading/scripts/validate_reading_md.py` 的 `--state` 联动校验（Rule `R12`）

在保留全部既有 `R01`–`R11` 行为与 32 项测试 100% 兼容的基础上，升级 `--state <path>`：

1. 将原来仅向 `stderr` 打印保留提示的 `check_state()` 替换为真正的 `R12` 校验（写入 `issues` 列表，参与 `error_count`/`warning_count`/`ok` 与退出码，同时输出到 `text` 和 `json`）：
   - 状态文件不存在、无法读取、JSON 非法、或缺少必需顶层字段（`schema_version`、`reading_md_path`、`inventory`）→ 报 `[R12] error`（不再静默忽略）；
   - **单一路径一致性**：`Path(state["reading_md_path"]).resolve()` 与当前待校验 `path.resolve()` 不一致 → 报 `[R12] error`（防另建重复文件）；
   - **已标 `done` 条目的实体核对**（在 `file` 模式下）：
     - 对 state 中所有 `status == "done"` 的 `algorithms` 条目及 `figures_tables` 条目（`choices.figures_tables == "yes"` 时，或显式 `done` 的附录指定条目），校验 Markdown 中存在对应的 `#### <ID>:` 标题；若条目含非空 `anchor`，校验 Markdown 中存在 `<a id="<anchor>"></a>` → 缺失报 `[R12] error`；
   - **终稿覆盖核对（`--final` 时）**：
     - 存在 `pending` 状态的 `body_non_exp` 章节、`body` 算法、`body` 图表（当 `choices.figures_tables == "yes"`）或 `body` 公式（当 `choices.formulas == "yes"`）→ 报 `[R12] error`；
     - 存在未解决的 `pending_questions` → 报 `[R12] error`；
     - 存在 `missing` 状态条目 → 报 `[R12] warning`（提醒报告缺失材料，不阻断合法不完整材料交付）；
   - **`skipped_groups` 协同**：若 state 中含合法的 `skipped_groups`（属于 `GROUPS`），在校验 `R02` 时与命令行 `--allow-skipped` 取并集（若 state 中含非法组名则报 `[R12] error`）。
2. 注意维护与旧单测兼容：检查 `tests/test_validate_reading_md.py` 中原 `test_state_argument_accepts_readable_json`（原测试传的是空 `{}`），将其更新为合法最小 state JSON 测试并补充完整 `R12` 正反测试。

---

### Task 3.3：实现分级取源指南与 arXiv `.tex` 源码获取辅助脚本

#### A. 新增 `skills/staged-paper-reading/scripts/fetch_arxiv_source.py`
- 纯 Python 3.10+ 标准库（`argparse`, `gzip`, `io`, `json`, `pathlib`, `re`, `tarfile`, `urllib.error`, `urllib.request`, `sys`）。
- 核心功能：
  1. **严格解析 arXiv 标识**：支持新版 ID（如 `1706.03762`、`2305.12345v2`）、旧版学科 ID（如 `cs/0112017v1`、`hep-th/9901001`）以及完整 URL（`/abs/...`、`/pdf/...(.pdf)`、`/e-print/...`、`/src/...`），保留显式版本号 `vN`；无法解析时返回退出码 `2`。若未带 `vN`，在输出中标记 `has_explicit_version: false` 并提醒核对版本一致性。
  2. **`--dry-run` 模式**：仅解析并输出规范 ID、`has_explicit_version`、目标 URL (`https://arxiv.org/e-print/<id>`) 与输出目录，不发起任何网络请求（确保离线单测 100% 可测）。
  3. **安全下载与安全解包**：
     - 支持 `--out <dir>`（必填，或默认当前目录下 `arxiv-src-<sanitized_id>`）与 `--timeout <sec>`（默认 `30`），设置明确 `User-Agent`；
     - 自动识别返回内容类型：
       - `.tar.gz` / `.tar` 归档：**必须严格防 Tar-Slip / 路径穿越**（拒绝绝对路径、含 `..` 的路径、符号链接/硬链接、设备文件，确保每个目标路径解析后严格位于 `out_dir` 内部）；
       - 单独 gzip 压缩的 `.tex` 文件（非 tar）：安全解压为 `main.tex`；
       - 纯文本 `.tex`：直接写入 `main.tex`；
       - PDF 文件（arXiv 仅上传 PDF 无源码的论文，头部为 `%PDF-`）：如实识别并返回清晰错误/状态（`source_available: false, reason: "pdf_only"`），不误把二进制当 `.tex`；
     - 解包后自动扫描 `.tex` 文件，启发式定位主文件候选（含 `\documentclass` 和 `\begin{document}`）与含 `\newcommand`/`\DeclareMathOperator` 宏定义的文件列表，以 `--format text|json` 输出结果。
     - 同样抽取可测试的纯本地解包函数（如 `extract_source_bytes(data: bytes, out_dir: Path)`），便于单元测试完全离线测试 tar/gzip/plain-tex/pdf-only 与 Tar-Slip 攻击拦截！

#### B. 新增 `skills/staged-paper-reading/references/source-acquisition.md`
简明扼要（控制在 1,200–2,000 字符以内，严禁复读页码禁用、排版格式或写作原则），覆盖：
1. **版本锁定前提**：先确认用户提供版本的准确标识（会议定稿、期刊版、arXiv 具体 `vN` 或本地 PDF），绝不混用不同修订版。
2. **三级原文取源阶梯**：
   - **第 1 级：arXiv `.tex` 源码优先** — 适用于用户提供 arXiv 链接/ID，或已核实与本地 PDF 完全同版本的 arXiv 论文。可运行 `python scripts/fetch_arxiv_source.py "<id-or-url>" --out "<temp_dir>"` 获取 `.tex` 源码，优先据此核对原始公式记号、宏定义、Algorithm 伪代码、表格数值与图表 caption（可极大降低 PDF 抽取造成的上下标/花体/粗体失真）；若本地 PDF 为会议定稿而 arXiv 为旧版，不得用 `.tex` 覆盖本地 PDF 事实。注意图件视觉信息仍需结合 PDF/渲染图核对。
   - **第 2 级：原生 PDF 原页视觉读取** — 优先使用环境自带的 PDF 读图/原页查看能力核对架构图、曲线、跨页表、双栏公式与伪代码缩进。
   - **第 3 级：终端按需局部页渲染与文本提取** — 环境仅具备命令行/Python 时，先用可用工具提取文本做内部目录与位置索引，再仅对含复杂公式、图表、表格或伪代码的页面使用本地可用工具（如 `pdftoppm`、`pymupdf`）渲染为临时 PNG 核对；临时图仅供核对，严禁嵌入阅读 Markdown。
3. **无网/提取失败降级**：如实报告可读范围与待核实项，向用户请求缺失页面、截图或源码，不凭经验补造。

---

### Task 3.4：固化 Second Time 分模块增量落盘协议并同步更新核心文档

1. **`skills/staged-paper-reading/references/second-read-and-summary.md`**：
   - 在 `## 第二次阅读` 中新增紧凑的 **分模块增量落盘** 执行要求：
     - 保持“不对用户逐章暂停确认”的连贯体验，但为防止长论文单次生成后半段退化或触发输出截断，在同一阶段内按以下 5 步依次追加写入同一 `reading_md_path` 并同步更新 Sidecar 状态：
       1. 写入 `## 1.Notation & Parameters`（更新 `notation` 状态），交付符号表并直接继续；
       2. 按原文顺序分章或分块精读并追加写入全部正文非实验章节（每完成一章更新对应 `sections` 状态）；
       3. 集中写入全部正文 `Algorithm` 详解并回填正文跳转链接（逐项更新 `algorithms` 状态）；
       4. 写入所选全量正文图表详解与公式推导（优先随章嵌入，实验章条目集中落盘于本阶段后部并回填跳转，逐项更新清单状态）；
       5. 统一运行 `python scripts/validate_reading_md.py "<reading_md_path>" --state "<state_path>"` 与 `python scripts/reading_state.py check-coverage --state "<state_path>"`，清零错误与未完成项后再交付链接并进入下一确认。
2. **`skills/staged-paper-reading/references/reading-markdown.md`**：
   - 在 `## 文件生命周期` 与 `## 校验与交付` 中简洁接入 Sidecar 状态文件（`scripts/reading_state.py`：`init` / `show` / `update` / `upsert-item` / `check-coverage`）与 `validate_reading_md.py --state` 联动，明确状态保存在笔记外部 `.staged-reading-state/<stem>.json`，阅读 `.md` 本身保持纯净无元信息；无 Python 时退回对话内记录状态。
3. **`skills/staged-paper-reading/SKILL.md`**：
   - 在 `## 流程与资源` 路由表中新增 `references/source-acquisition.md` 一级直链（准备原文与取源节点）以及 `scripts/reading_state.py`、`scripts/fetch_arxiv_source.py` 入口引用；
   - 在 `## 核心不变式` 校验闭环中补充可选 `--state "<state_path>"` 说明；
   - **严格守住红线：`SKILL.md` 仍须 ≤ 4,500 字符且 ≤ 140 行，且不得破坏 Phase 2 的全部 SSOT 去重断言！**

---

### Task 3.5：编写单元测试

1. 新增 `tests/test_reading_state.py`（`unittest`，100% 离线）：
   - `init` 创建默认 Sidecar 路径与显式 `--state` 路径；重复 `init` 无 `--force` 报错退出码 `2`，带 `--force` 覆盖；
   - `show`（text & json）、`update`（各枚举更新、非法枚举报错、skipped/pending 增删清空）；
   - `upsert-item`（新增 4 类条目、重复 ID 原地更新、非法枚举报错）；
   - `check-coverage`（全覆盖通过、pending 正文算法/图表/公式/非实验章节失败、done 项缺 `####` 标题或 `<a id>` 失败、missing 项产生 warning 但不误判为 pending、`--reading-md` 路径漂移失败）。
2. 新增 `tests/test_fetch_arxiv_source.py`（`unittest`，100% 离线，不发真实网络请求）：
   - 新版/旧版 ID 及 `/abs/`、`/pdf/`、`/e-print/` URL 解析，含带版本号 `vN` 与不带版本号警告标志，以及非法 ID 返回码 `2`；
   - `--dry-run` CLI 输出 JSON 校验；
   - 本地 `extract_source_bytes` 测试：正常 `.tar.gz` 解包与主 `.tex`/宏文件识别、单文件 `.tex.gz`、纯文本 `.tex`、`%PDF-` 仅 PDF 论文识别；
   - 安全测试：含 `../escape.tex`、绝对路径 `/etc/passwd`、symlink 成员的恶意 tar 包必须被安全拦截报错且不在目标目录外写入任何文件！
3. 扩展 `tests/test_validate_reading_md.py`：
   - 更新并扩充 `--state` / `R12` 测试：合法 state 通过、损坏 JSON 报 `R12`、路径不匹配报 `R12`、state 标 `done` 但文中缺 `####` 或 `<a id>` 报 `R12`、`--final` 遇到 `pending` 正文算法/图表/公式/章节或 `pending_questions` 报 `R12`、`missing` 条目产生 `R12` warning、state 中 `skipped_groups` 与 `--final` 协同生效。

---

## 4. 禁止事项（Anti-Pattern Guards）

- **严禁引入第三方 Python 包**（不得依赖 `requests`, `pymupdf`, `pytest` 等；全部脚本与测试仅用 Python 3.10+ 标准库）。
- **严禁在单元测试中发起真实外网请求**（`test_fetch_arxiv_source.py` 必须 100% 离线可重复通过）。
- **严禁修改 Phase 3 范围外的文件**：本阶段**不要**修改 `README.md`、`examples/*`、`assets/*.svg`、`docs/plans/0*.md`、`docs/plans/reviews/*`；**不要**提前实现 Phase 4 文档（如 `Quick`/`Full-Auto` 档位指南或 `code-verification.md`）。
- **严禁违反 Phase 2 已锁定的 SSOT 与体量红线**：`SKILL.md` ≤ 4,500 字符且 ≤ 140 行；`Part 2|精简笔记|取消独立` 仍保持 0 命中；全部 `references/*.md`（含新增的 `source-acquisition.md`）必须从 `SKILL.md` 一级直链；`页码|页数`、`anti-defensive-writing`、`60 秒|一分钟` 仍严格停留在各自的 SSOT 文件内。
- **严禁在 `reading_md_path` 笔记文件内写入任何状态元数据或 frontmatter**（状态只能存放在外部 Sidecar JSON 中）。

---

## 5. 验收检查清单（Verification Checklist）

提交前必须在仓库根目录运行以下全部检查并确保 100% 通过：

```bash
# 1. 运行全量单元测试（覆盖 validate_reading_md, reading_state, fetch_arxiv_source）
python -m unittest discover -s tests -v

# 2. 验证仓库示例依然零报错
python skills/staged-paper-reading/scripts/validate_reading_md.py examples/attention-is-all-you-need.md --final
python skills/staged-paper-reading/scripts/validate_reading_md.py skills/staged-paper-reading/assets/full-reading-template.md --final

# 3. 端到端冒烟测试：fetch_arxiv_source --dry-run + reading_state + validate_reading_md --state
python skills/staged-paper-reading/scripts/fetch_arxiv_source.py "https://arxiv.org/abs/1706.03762v7" --dry-run --format json

# 4. 运行 Phase 3 结构与 SSOT 防回归断言
python - <<'PY'
import re
from pathlib import Path

root = Path("skills/staged-paper-reading")
md_files = sorted(root.rglob("*.md"))
skill_text = (root / "SKILL.md").read_text(encoding="utf-8")
total_chars = sum(len(p.read_text(encoding="utf-8")) for p in md_files)
print(f"SKILL.md: {len(skill_text)} chars, {len(skill_text.splitlines())} lines")
print(f"TOTAL MD: {total_chars} chars across {len(md_files)} files")

assert len(skill_text) <= 4500, f"SKILL.md too long: {len(skill_text)}"
assert len(skill_text.splitlines()) <= 140, f"SKILL.md too many lines: {len(skill_text.splitlines())}"

links = re.findall(r"\[[^\]]+\]\(([^)#]+)(?:#[^)]+)?\)", skill_text)
for link in links:
    if link.startswith(("http://", "https://")):
        continue
    assert "\\" not in link, f"Backslash in link: {link}"
    assert (root / link).resolve().exists(), f"Broken link in SKILL.md: {link}"

ref_files = {f"references/{p.name}" for p in (root / "references").glob("*.md")}
linked_refs = {l for l in links if l.startswith("references/")}
assert ref_files == linked_refs, f"Unlinked or missing refs: {ref_files ^ linked_refs}"
assert "references/source-acquisition.md" in ref_files

for script_name in ("validate_reading_md.py", "reading_state.py", "fetch_arxiv_source.py"):
    assert (root / "scripts" / script_name).exists(), f"Missing script: {script_name}"
    assert f"scripts/{script_name}" in skill_text, f"Script not referenced in SKILL.md: {script_name}"

legacy_pat = re.compile(r"Part\s*2|精简笔记|取消独立")
for p in md_files:
    assert not legacy_pat.findall(p.read_text(encoding="utf-8")), f"Legacy wording in {p}"

page_files = [p.relative_to(root).as_posix() for p in md_files if re.search(r"页码|页数", p.read_text(encoding="utf-8"))]
adw_files = [p.relative_to(root).as_posix() for p in md_files if "anti-defensive-writing" in p.read_text(encoding="utf-8")]
wait_files = [p.relative_to(root).as_posix() for p in md_files if re.search(r"60\s*秒|一分钟", p.read_text(encoding="utf-8"))]
assert set(page_files) <= {"SKILL.md", "references/reading-markdown.md"}, f"Page-ban duplicated: {page_files}"
assert set(adw_files) <= {"SKILL.md", "references/reading-markdown.md"}, f"anti-defensive-writing duplicated: {adw_files}"
assert set(wait_files) <= {"SKILL.md", "references/choices-and-waiting.md"}, f"60s waiting duplicated: {wait_files}"
print("ALL PHASE 3 STRUCTURAL & SSOT ASSERTIONS PASSED!")
PY

# 5. 检查改动范围干净无越界
git status
git diff --stat
```

---

## 6. 提交与交付要求

1. 在 `docs/plans/reports/03-report.md` 写入简洁的 Phase 3 执行报告，包含：
   - 新增/修改文件清单与设计边界说明；
   - 第 5 节全部验收命令的实际完整输出（含测试总数与 `SKILL.md` 最新字符/行数）。
2. 提交到 `refactor/v2-optimization` 分支并推送至远端：
   - 推荐 commit message：`feat(phase-3): add sidecar reading state, R12 coverage checks, arxiv source fetcher, and incremental writing`
3. 推送完成后通知用户，由架构/审核端拉取审核。
