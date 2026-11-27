# Phase 1 执行提示词：确定性格式校验脚本与样例合规对齐

> **执行前提**：请先确认你位于仓库根目录，当前分支为 `refactor/v2-optimization`，且已 `git pull origin refactor/v2-optimization` 同步到最新提交。  
> **角色定位**：你是本阶段的执行端（Executor）。请严格按本文件范围完成实施与验证，完成后将结果提交并推送到 `refactor/v2-optimization`，等待审核端检查。

---

## 1. 本阶段目标

在动刀重构 `SKILL.md` 和 `references/*.md` 之前，先建立**确定性机器校验护栏**并修正现存样例的规则违例：

1. 新增 `skills/staged-paper-reading/scripts/validate_reading_md.py`（纯 Python 3.10+ 标准库），自动校验累计阅读 Markdown 的 11 项确定性格式规则，并提供安全的 `--fix` 自动修复能力。
2. 新增 `tests/test_validate_reading_md.py`（`unittest`），对全部 11 项规则及 `--fix` 覆盖正例、反例与边界用例。
3. 修正 `examples/attention-is-all-you-need.md` 中违反当前 skill 规则的内容，使其 100% 通过校验脚本的 `--final` 检查。
4. 修正 `skills/staged-paper-reading/assets/full-reading-template.md` 第 25 行的多余空行 bug。

---

## 2. 必读参考文档（开始编码前必须完整阅读）

不要凭猜测编造格式规则，必须先阅读以下仓库文件与指定行范围：

- `docs/plans/00-master-plan.md`（全文，尤其是第 1 节不变式与第 2.3 节已确认边界）
- `skills/staged-paper-reading/SKILL.md`: L26–59（文本格式限定、原文公式符号、聊天格式与文件格式）
- `skills/staged-paper-reading/references/reading-markdown.md`: L25–66（统一文件格式、跳转锚点、公式与强调隔离、文件数学与转换）
- `skills/staged-paper-reading/references/algorithms.md`: L19–26（Algorithm 四级标题、锚点与紧凑排版）
- `skills/staged-paper-reading/assets/full-reading-template.md`: L1–54
- `examples/attention-is-all-you-need.md`: L1–125

---

## 3. 实施任务清单

### Task 1.1：实现 `skills/staged-paper-reading/scripts/validate_reading_md.py`

#### CLI 接口与运行要求
- 仅使用 Python 3.10+ 标准库（`argparse`, `dataclasses`, `json`, `pathlib`, `re`, `sys`, `typing` 等），**零第三方依赖**。
- 统一以 `encoding="utf-8-sig"` 读取文件（兼容 UTF-8 BOM），内部统一按 `\n` 规范换行后逐行校验（若 `--fix` 写回，保留原文件换行风格或默认 `\n` 且 UTF-8 无 BOM）。
- 命令行参数：
  - `path`：待校验 Markdown 文件路径（位置参数）。
  - `--mode {file,chat}`：默认 `file`（`chat` 模式校验聊天格式：`\(...\)` / `\[...\]`、禁用 `$...$`/`$$` 与红色 `<font>` 标签）。
  - `--final`：开启终稿检查（要求 `# First Time`、`# Second Time`、`# Overall Review` 均存在，除非通过 `--allow-skipped <group>` 显式声明跳过；且要求 `# Overall Review` 六项标准标签完整）。
  - `--allow-skipped`：可重复或逗号分隔，允许值 `First Time`、`Second Time`、`Overall Review`。
  - `--allow-diagram-img`：将局部自绘流程 SVG/PNG 嵌入从 warning 降为放行（不影响禁止原论文外链/截图的提示）。
  - `--format {text,json}`：默认 `text`（输出 `path:line:col [RULE_ID] severity: message`）；`json` 输出结构化对象 `{"path", "mode", "ok", "error_count", "warning_count", "issues": [...]}`。
  - `--fix`：仅执行**100% 确定性且无损**的自动修复，写回原文件后立即重新执行完整检查并报告剩余问题。允许 `--fix` 处理的范围严格限定为：
    1. 非代码块/非行内代码区域内，将聊天数学定界符 `\(...\)` 转为 `$...$`，将独立成行的 `\[` / `\]` 转为独立 `$$`；
    2. 去除行尾多余空白（跳过代码块内部）；
    3. 折叠正文中的连续多个空行（`>=2` 行）为单个空行（跳过代码块与 `$$...$$` 块内部）。
    - **`--fix` 严禁自动改写公式内容、严禁自动删除文字、严禁触碰代码围栏与行内代码、严禁误改货币金额（如 `$5`、`\$100`）。**
  - `--state <path>`：预留可选参数（Phase 3 接入 Sidecar JSON 覆盖检查；Phase 1 若传入且文件存在仅做 JSON 可读性校验或输出明确提示，不得报错崩溃）。
- 退出码：无 `error` 返回 `0`（仅存在 `warning` 时返回 `0`）；存在任意 `error` 返回 `1`；文件不存在或参数错误返回 `2`。

#### 解析器前提（必须先做块级/行内屏蔽，避免误报）
所有规则检查必须先构建**词法/块状态机**，准确区分：
- 围栏代码块（```` ``` ```` 或 `~~~`，支持 3 个及以上相同定界符，闭合前内部一切行均跳过格式/数学/页码/标题检查，且必须检查未闭合围栏）；
- 独立公式块（独占一行的 `$$` 配对；内部空行与内容不按正文排版规则检查，且必须检查未闭合 `$$`）；
- 行内代码（`` `...` `` 或多反引号 `` ``...`` ``，其内部一切符号不触发数学、强调或页码检查）。

#### 必须实现的 11 条确定性规则（Rule ID `R01`–`R11`）

| Rule ID | 规则名称 | `file` 模式精确判定条件 | 关键边界处理 |
| :--- | :--- | :--- | :--- |
| `R01` | 无 frontmatter / 无元信息开场 / 无模板残留 | 第 1 行必须为 `# <论文题名>`（不得以 `---` YAML frontmatter 开头，不得直接以三个固定主分组之一开头）。第 1 行题名与首个主分组 `# First Time`/`# Second Time`/`# Overall Review` 之间只允许空行，不得出现出处/作者/版本/链接等开场文本。全文非代码块处禁止 HTML 注释 `<!-- ... -->` 与模板占位词（`删除本占位说明`、`删除本说明`、`按原文填写`、`用实际英文章节标题`）。 | 跳过代码块内的 `<!-- -->` 和 `---`。 |
| `R02` | 主分组 H1 固定且有序 | 除第 1 行论文题名外，所有一级标题 `# ` 必须是 `["# First Time", "# Second Time", "# Overall Review"]` 的严格递增且无重复子序列。拒绝 `# First Time Part 2` 或任何改写。启用 `--final` 时，除去 `--allow-skipped` 项外三组必须齐全。 | 忽略代码块中的 `#` 注释。 |
| `R03` | 连续英文编号二级标题 & 禁用 H3/H5/H6 | `# First Time` 与 `# Second Time` 下的所有 `## ` 标题必须匹配 `^## (?:<font color="#ff0000">)?(\d+)\.([^\s<].*?)(?:</font>)?$`：在各自组内从 `1` 严格连续递增；序号后为英文 `.` 且紧接标题无空格；标题文本不含中文字符；若使用红色标签，必须同时完整包裹编号与标题（如 `## 3.<font color="#ff0000">Method</font>` 判错）。全文禁止 `### `、`##### `、`###### `。`# Overall Review` 下若出现 `## ` 则报 `warning`。 | 兼容标题中的 `&`、`-`、`/`、`,`、数字、括号等英文字符。 |
| `R04` | 四级图表与算法标题规范 | 所有 `#### ` 标题必须匹配 `^#### (?:<font color="#ff0000">)?(Fig\|Table\|Algorithm)([A-Za-z]*\d+[A-Za-z0-9]*):(?:</font>)?$`。禁止空格/句点（`Fig 1:`、`Fig.1:`、`Figure 1:`、`图1`、`表1`、`Unnumbered`）、禁止中文冒号 `：`、禁止冒号后追加题意文字、禁止 `#### Eq1:` 等公式四级标题；若标红必须完整包裹前缀+编号+冒号。全文被标红的 `Fig`/`Table` 四级标题总数至多 1 个（`Algorithm` 不限）。 | 支持附录编号 `FigA1:`、`TableS1:`、`AlgorithmA1:`。 |
| `R05` | 显式 HTML 锚点与同文件跳转闭环 | `<a id="..."></a>` 必须独占一行、无可见文字、ID 匹配 `^[a-z0-9-]+$`、全文件唯一，且紧邻下一行（0 空行）必须是对应的 `#### ` 标题；锚点 ID 需与标题类型和编号一致（如 `fig1`↔`Fig1:`、`tables1`↔`TableS1:`、`algorithm1`↔`Algorithm1:`，允许附带 `-appendix`/`-supp` 等后缀区分正文与附录重号）。正文中每个同文件链接 `[显示文字](#frag)` 必须指向文件中已存在的 `<a id="frag"></a>`，且若显示文字中包含 `Fig`/`Table`/`Algorithm`+编号，须与目标标题编号一致。 | 忽略 `http://`、`https://`、`mailto:` 外链；允许同一锚点被正文多处引用。 |
| `R06` | 数学定界符规范 | `file` 模式：非代码块/行内代码区域禁止 `\(...\)` 与 `\[...\]`；禁止使用 ```` ```latex ```` / ```` ```math ```` / ```` ```tex ```` 代替公式渲染；独立公式 `$$` 起止定界符必须各占一行（拒绝同行的 `$$expr$$` 或 `$$` 与正文同行）；段内 `$...$` 须在同一行闭合。`chat` 模式：反转检查（要求 `\(...\)` 与独立 `\[...\]`，禁止 `$...$` / `$$` 与 `<font color="#ff0000">`）。 | 正确识别转义 `\$` 及常见货币写法（如 `$5`、`$100M`、`$10–$20`），避免把普通美元金额误判为未闭合数学。 |
| `R07` | Markdown 表格内数学竖线与列数校验 | 在 Markdown 表格行中，检查 `$...$` 内部是否出现未转义裸 `|`（非 `\|`），命中则报错并提示改用 `\mid`、`\lvert`、`\rvert`、`\lVert`、`\rVert`；同时检查同一张表的表头、分隔行与数据行列数一致。 | 跳过表格单元格内行内代码中的 `|`。 |
| `R08` | 数学与强调标记严格隔离 + 禁星标/Callout | 非代码块/行内代码区域：任何 `$...$` 或 `$$` 不得出现在 `<font ...>...</font>`、`**...**`、`__...__`、`*...*`、`_..._`、`==...==`、`<strong>`、`<b>`、`<em>`、`<i>`、`<mark>` 内部。校验 `<font color="#ff0000">...</font>` 成对闭合且色值为 `#ff0000`。禁止强调星标（`★`、`⭐`、`☆`）与 Callout 语法（`^>\s*\[!\w+\]`）。 | **必须先提取数学 span 再检查强调**，确保 `$x_t$`、`$x^*$`、`$a_1 + b_2$` 不会误触发 `_..._` 或 `*...*`；允许 LaTeX 内部 `\mathbf{}` / `\boldsymbol{}` / `\bm{}`。 |
| `R09` | 紧凑空行与表格块边界 | 在非代码块/非 `$$` 内部：禁止连续空行（`>=2`）；`## ` 标题后与正文间 0 空行；同一普通小节或 `#### ` 条目内正文段落间 0 空行；`<a id="..."></a>` 与紧随 `#### ` 间 0 空行；`#### ` 条目正文结束后紧接任何下一标题或锚点（`####`、`<a id>`、`##`、`#`）均为 0 空行；普通 `## ` 小节（非 `#### ` 结尾）结束后与下一 `##`/`#` 间恰好 1 行空行；每个 Markdown 表格前恰好 1 行空行，表格后若接正文/列表或普通小节结束则恰好 1 行空行，若直接接下一 `<a id>`/`####` 条目则 0 空行。H1（`# `）之后允许 1 行空行（若为 0 行则报 `warning` 或按模板统一要求 1 行空行，推荐要求 1 行空行与 `full-reading-template.md` 一致）。 | `## 4.Figure & Table` 等引入说明段过渡到首个 `<a id>` 保持 0 空行；代码块与 `$$` 块内部空行不检查。 |
| `R10` | 禁用原文页码与页数备注 | 非代码块/行内代码/数学区域：匹配并报错 `第\s*\d+(?:\s*[-–—~到至]\s*\d+)?\s*页`、`共\s*\d+\s*页`、`页码\s*[:：]?\s*\d+`、`(?<![A-Za-z0-9_])pp?\.\s*\d+(?:\s*[-–—]\s*\d+)?`、`\bpages?\s+\d+(?:\s*[-–—]\s*\d+)?\b`、`\b\d+\s+pages\b`、`#page=\d+`。 | 不误报 `PageRank`、`page table`、`p-value`、`p < 0.05`、`$p_1$`。 |
| `R11` | 禁嵌原图 & Overall Review 六项完整 & Mermaid 语法基本检查 | 非代码块处检测 `![...](...)`、`![[...]]`、`<img\b`：默认报 `error`（若传入 `--allow-diagram-img` 且目标为本地 `.svg`/`.png` 路径，则放行或降为 `warning`）。若存在 `# Overall Review`，检查是否包含全部六项标签（`主要贡献`、`技术优点`、`潜在不足`、`相关工作定位`、`启发与延伸`、`适合谁读`），缺项在 `--final` 时报 `error`（非 `--final` 时报 `warning`）。若存在 ```` ```mermaid ```` 块，检查围栏闭合且首非空行为合法 Mermaid 图类型（`flowchart`/`graph`/`sequenceDiagram`/`stateDiagram`/`classDiagram`/`erDiagram` 等）。 | 兼容六项标签带 `<font color="#ff0000">主要贡献：</font>` 或中文/英文冒号。 |

---

### Task 1.2：编写单元测试 `tests/test_validate_reading_md.py`

使用 Python 标准库 `unittest` 编写完整测试套件，至少覆盖：
- 完整合法文档（含 `# First Time`、`# Second Time`、`# Overall Review`、表格、Mermaid、`$...$`、`$$`、`#### Fig1:`、`#### Table1:`、`#### Algorithm1:`、附录 `FigA1:` + `fig1-appendix`）在 `--final` 下零报错通过；
- `R01`–`R11` 每条规则至少 1 个**精准反例**（断言对应 Rule ID 命中且退出码为 `1`）及关键**防误报正例**（如货币 `$5`、`$x_t + y_t$`、`$P(y \mid x)$`、`p < 0.05`、`PageRank`、代码块内的 `#` 和 `\(...\)`、表格紧接 `#### Table1:` 的 0 空行）；
- `--mode chat` 的正反例测试；
- `--fix` 测试：验证 `\(...\)` / `\[...\]` 正确转为 `$...$` / `$$`，同时代码块、行内代码与 `$100` 原封不动，且修复后再次运行 `--fix` 幂等；
- 直接对仓库中的 `examples/attention-is-all-you-need.md` 运行 `--final` 的集成断言测试。

---

### Task 1.3：修正 `examples/attention-is-all-you-need.md`

对照 `examples/attention-is-all-you-need.md` 当前内容做以下精确修改（保持“格式片段”的精简定位，同时 100% 合规）：

1. **L1 & L3**：第 1 行改为纯论文题名 `# Attention Is All You Need`；删除 L3 的 `<!-- ... -->` HTML 注释（README 已有清晰范围说明，无需在样例文件头部保留注释）。
2. **L5–18（`# First Time`）**：补齐 `## 1.Title & Authors`（简明展示标题译法、核心主张、作者与等贡献脚注说明），原 `## 1.Abstract` 顺延为 `## 2.Abstract`，原 `## 2.Conclusion` 顺延为 `## 3.Conclusion`；确保各普通小节之间恰好 1 行空行、节内段落 0 空行。
3. **L32（符号表）与 L76–81（`## 4.Attention`）**：
   - 删除符号表中违规新增的辅助符号 `$M$` 这一整行；
   - 将 `## 4.Attention` 中的公式恢复为 *Attention Is All You Need* 原文公式 (1)：
     ```latex
     $$
     \operatorname{Attention}(Q,K,V)=\operatorname{softmax}\left(\frac{QK^\top}{\sqrt{d_k}}\right)V
     $$
     ```
   - 在公式后的自然语言正文里说明：解码器自注意力在 softmax 之前通过将非法连接对应的缩放点积输入置为 $-\infty$ 实现因果 masking，不向公式新增原文未定义的掩码符号。
4. **L39（`## 2.Introduction & Background`）**：移除原文未定义的 `$h_t=f(h_{t-1},x_t)$`，改用与原论文 §2 一致的文字表述（隐藏状态序列按时间步串行依赖前一隐藏状态与当前位置输入）。
5. **L59–60（Mermaid）**：保留清晰的编码器输出到交叉注意力的 `K,V` 连线，避免引入原文未定义的大写 `Z`（可用“编码器最终输出”或小写 `z`）。
6. **L116–118（`#### Table3:` 到 `# Overall Review`）**：删除 L117 的多余空行，使其严格符合图表条目结束与下一标题间 0 空行的规则。
7. **L120–125（`# Overall Review`）**：将六项标签补全为标准名称：`主要贡献：`、`技术优点：`、`潜在不足：`、`相关工作定位：`、`启发与延伸：`、`适合谁读：`（保持 `<font color="#ff0000">...</font>` 包裹纯文字标签）。

---

### Task 1.4：修正 `skills/staged-paper-reading/assets/full-reading-template.md` 模板空行 bug

- 仅删除 `skills/staged-paper-reading/assets/full-reading-template.md` 第 25 行位于 `## <font color="#ff0000">3.Method</font>` 内部的多余空行（使其与紧凑段落规则一致）。
- **本阶段不要改写模板中的其他文字或注释**（模板瘦身属于 Phase 2）。

---

## 4. 禁止事项（Anti-Pattern Guards）

- **严禁越界修改 Phase 2+ 范围内的文件**：本阶段**不要**修改 `SKILL.md`、`references/*.md`、`README.md`、`assets/*.svg`。
- **严禁修改 `docs/plans/00-master-plan.md` 和本提示词文件**。
- **严禁在 `examples/attention-is-all-you-need.md` 中凭空编造 `Algorithm` 章节**（*Attention Is All You Need* 原论文没有 Algorithm 框；算法示范片段将在 Phase 5 单独补充）。
- **严禁引入第三方 Python 包**（不得依赖 `pytest`、`pyyaml`、`markdown-it-py` 等，全部使用 Python 标准库与 `unittest`）。
- **严禁写平台绑定的路径或 shell 逻辑**（如硬编码 `C:\` 或依赖 bash 专属命令）。

---

## 5. 验收检查清单（Verification Checklist）

提交前必须在仓库根目录运行以下全部命令并确保 100% 通过：

```bash
# 1. 运行全部单元测试
python -m unittest discover -s tests -v

# 2. 校验修正后的 Transformer 样例（终稿模式，要求 0 error 0 warning）
python skills/staged-paper-reading/scripts/validate_reading_md.py examples/attention-is-all-you-need.md --final

# 3. 校验 JSON 输出格式正常工作
python skills/staged-paper-reading/scripts/validate_reading_md.py examples/attention-is-all-you-need.md --final --format json

# 4. 确认改动范围干净，无越界文件修改
git status
git diff --stat
```

---

## 6. 提交与交付要求

1. 在 `docs/plans/reports/01-report.md` 写入简洁的 Phase 1 执行报告，包含：
   - 新增/修改文件清单；
   - 上述 4 条验收命令的实际完整输出；
   - 实现中的关键边界处理说明（如有）。
2. 提交到 `refactor/v2-optimization` 分支并推送至远端：
   - 推荐 commit message：`feat(phase-1): add reading-md validator script and align example compliance`
3. 推送完成后通知用户，由架构/审核端拉取审核。
