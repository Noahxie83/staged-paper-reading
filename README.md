<p align="center">
  <img src="assets/cover.png" alt="Staged Paper Reading：分阶段精读，支持 Quick/Standard/Full-Auto 档位、算法必讲与确定性校验，First Time、Second Time、Overall Review 持续累积到一份完整 Markdown 阅读记录" width="100%">
</p>

<p align="center">
  <strong>逐步读懂论文，把完整解释留在同一份文件里。</strong><br>
  面向模型与算法类论文的分阶段阅读 skill
</p>

<p align="center">
  简体中文 · 分阶段精读 · Quick / Standard / Full-Auto 档位 · 算法必讲 · 确定性校验 · 累计 Markdown<br>
  <a href="LICENSE">MIT License</a> · <a href="https://github.com/Noahxie83">Noah Xie</a>
</p>

<p align="center">
  <a href="#workflow"><img src="assets/nav-workflow.svg" alt="阅读流程" width="144" height="42"></a>
  <a href="#start"><img src="assets/nav-start.svg" alt="开始使用" width="144" height="42"></a>
  <a href="#notes"><img src="assets/nav-notes.svg" alt="格式示例" width="144" height="42"></a>
  <a href="#files"><img src="assets/nav-files.svg" alt="文件导航" width="144" height="42"></a>
</p>

支持本地 PDF、arXiv 链接/ID、网页链接与正文。先精读标题、摘要和结论，再借助重点符号表逐章精读正文与全部正文算法，最后将贡献、证据与边界连成完整结论。完整解释从首次实际阅读起保存，每阶段、每轮答疑与可选官方代码对照均更新同一份累计 Markdown 文件。

**零外部硬依赖，开箱即用**：内置精炼反防御技术写作原则与纯 Python 3.10+ 标准库脚本，自动完成 `R01`–`R12` 机械排版与覆盖校验、Sidecar 状态持久化及 arXiv `.tex` 源码拉取。适合模型架构、训练方法、优化与算法设计论文；理论、综述与章节混合论文按实际结构适配。原文不完整时只说明可读范围，不宣称读完全文。

<a id="workflow"></a>

## 阅读流程

三个主阶段（`First Time`、`Second Time`、`Overall Review`），配合 `Quick` / `Standard` / `Full-Auto` 三档阅读模式、分级取源，以及可选的剩余阅读、循环答疑与官方代码仓库对照。

<p align="center">
  <img src="assets/reading-flow.svg" alt="支持 Quick、Standard、Full-Auto 阅读档位：三个阅读阶段的完整解释依次汇入同一份 reading.md 并自动校验，每轮答疑与代码对照也更新该文件" width="100%">
</p>

<p align="right"><a href="assets/workflow.svg">查看静态版</a></p>

<details>
<summary><strong>展开完整阅读流程与可选分支</strong></summary>

```mermaid
flowchart TD
    P["准备原文与锁定版本<br/>arXiv .tex 源码优先 / PDF 原页"] --> A["First Time<br/>标题、作者、摘要与结论精读<br/>保存、校验并初始化 Sidecar 状态"]
    A --> M{"阅读档位"}
    M -->|Quick 快筛| K["核心图 1 张速览 + 深读判断<br/>单次校验交付（可随时原位升级 Standard）"]
    M -->|Standard / Full-Auto| Q["分别确认正文图表与公式选择<br/>1-5 项默认是；超 5 项或不确定需明确回复"]
    Q --> S["先保存并交付重点符号与参数表"]
    S --> B["Second Time（分模块增量落盘 + Sidecar 同步）<br/>全部正文非实验精读 + 全部正文 Algorithm 详解<br/>完成所选全部正文图表与公式任务；按需只读对照官方代码"]
    B --> V["运行 validate_reading_md.py 校验并交付"]
    V --> R{"是否需要阅读剩下部分？<br/>默认显式确认（宿主支持时可选 60 秒异步默认否）"}
    R -->|否| D["Overall Review<br/>回查完整可访问证据并撰写六项总结"]
    R -->|是| C["速读剩余实验、附录与已提供补充材料<br/>保存、校验并同步状态"]
    C --> E{"还有哪部分需要详细解释？<br/>默认显式确认（宿主支持时可选 60 秒异步默认否）"}
    E -->|指定内容| F["详细解释、保存并校验"]
    F --> E
    E -->|否| D
    D --> N["执行 --final --state 终稿校验<br/>交付同一份完整阅读 Markdown"]
```

</details>

| 阶段 | 阅读重点 | 交付、校验与推进 |
| :--- | :--- | :--- |
| **First Time** | 标题与作者、摘要逐句或语义单元精读与四要素、结论逐段解读，按需给比喻及边界 | 首次保存并初始化 Sidecar 状态，运行 `validate_reading_md.py` 清零错误后交付链接；`Quick` 档位追加核心图速览与深读判断即止，`Standard` 提出两个独立选择并暂停 |
| **Second Time** | 先交付重点符号与参数表，再分模块精读全部正文非实验内容、详解全部正文 Algorithm、完成所选全量图表与公式任务；按需加载官方代码只读对照 | 符号表后直接继续，不逐章打断；按模块增量写入同一文件并同步 Sidecar 清单，核对覆盖与校验清零后交付，再进入推进确认 |
| **可选剩余阅读与答疑** | 速读尚未展开的实验、附录与已提供补充材料；按用户指定章节、图表、公式、算法或官方实现细节展开详答 | 每轮均写入同一文件、同步状态、运行校验并交付同一链接，再给出显式确认与快捷回复 |
| **Overall Review** | 主要贡献、技术优点、潜在不足、相关工作定位、启发与延伸、适合谁读 | 回查完整可访问原文（含跳过分支的必要证据与实质代码差异），追加六项总结并执行 `--final --state` 终稿校验后交付 |

### 三档阅读模式

默认采用 **`Standard`** 档位，用户可随时点名切换，并通过 [状态管理脚本](skills/staged-paper-reading/scripts/reading_state.py) 同步 `--mode`。详见 [阅读档位指南](skills/staged-paper-reading/references/reading-modes.md)。

| 档位 | 状态值（`--mode`） | 适用场景 | 范围、暂停与升级方式 |
| :--- | :--- | :--- | :--- |
| **Standard（默认）** | `standard` | 完整精读主线并沉淀详尽笔记 | 三主阶段 + 可选剩余阅读与答疑；First Time 后确认图表/公式选择，Second Time 分模块增量落盘并校验 |
| **Quick（快筛）** | `quick` | 快速评估论文是否值得深读 | 仅 `# First Time`（标题作者、逐句摘要与四要素、结论或替代 + `## 4.Key Figure & Screening Verdict` 核心图 1 张速览与深读判断）；单次交付，随时可**原位无损升级**为 `Standard`（保留 `## 1`–`## 4` 不新建文件，直接从 `# Second Time` 接续） |
| **Full-Auto（一键全通）** | `full_auto` | 已确定深读，一次产出完整记录 | 取消阶段间常规暂停，按序完成三阶段及指定剩余阅读；**深度不降级**，仍分模块增量落盘校验并保留未决选择保护（超 5 项或计数不确定且未显式授权全量时先一次性简短确认） |

### 两个独立选择

第一次阅读完成后（`Standard` 档位），分别报告计数与默认值并询问：

| 选择 | 计数范围 | 默认规则 |
| :--- | :--- | :--- |
| 是否需要详细阅读正文图表？ | 当前版本全部正文图与表，**包含实验章**，排除附录和独立补充材料 | 合计 1–5 项时默认是；0 项无需展开；超过 5 项或计数不确定时等待明确选择 |
| 是否需要详细推导正文公式？ | 全部正文独立数学关系，含实质性段内等式、定义与无编号公式，**包含实验章** | 合计 1–5 项时默认是；0 项无需展开；超过 5 项或计数不确定时等待明确选择 |

先告知计数、口径与默认值，保留拒绝默认的机会。“继续”或“按默认”只能接受已经明示的默认值，不能替超过 5 项或计数不确定的项目作答。两项都否时，正文非实验部分仍完整精读，理解主线必需的公式与证据仍会解释。

选是后覆盖对应全部正文任务，不按篇幅挑选少量条目。图表覆盖全部子图，公式按原文性质区分推导、定义与设计选择，不伪造证明。详见 [选择、计数与推进确认](skills/staged-paper-reading/references/choices-and-waiting.md)。

### 正文 Algorithm 默认详解

正文中的全部 Algorithm、算法框及实质性伪代码均默认详细解释，**包含正文实验章**。此任务独立于图表和公式两个选择，不增加第三个选择，也不受数量阈值控制。详解覆盖输入输出、初始化、逐步执行、循环分支、状态更新、终止条件与方法作用，并严格沿用原文符号；算法内公式的系统推导继续服从原公式选择。

可在 Second Time 后部设置独立的 `Algorithms` 二级节，按原文顺序保存全部算法详解；正文实际讲到该算法的位置添加同文件跳转链接，如 `[Algorithm1 精读](#algorithm1)`。条目使用 `#### Algorithm1:` 与唯一小写锚点，原题名写在正文。实验章算法只补必要上下文，不自动展开整个实验章；附录算法按剩余阅读或指定答疑范围处理。详见 [Algorithm 详解指南](skills/staged-paper-reading/references/algorithms.md)。

### 分级取源与可选官方代码对照

- **分级原文取源（arXiv `.tex` 源码优先）**：先锁定会议版、期刊版、arXiv `vN` 或本地 PDF 的确定版本，再按三级路径读取：1）对 arXiv 论文或确认与 arXiv 同版的本地 PDF，优先用 [arXiv 源码工具](skills/staged-paper-reading/scripts/fetch_arxiv_source.py) 拉取对应版本 `.tex` 源码，精准确认公式上下标、宏定义、伪代码与表格数值；2）源码不可用、版本不一致或涉及曲线图与空间布局时，转用 PDF 原页视觉读取；3）纯命令行环境按需局部渲染复杂页核对。无网或遇到 `pdf_only` 时优雅回退到同版本 PDF/正文并如实标注可读范围。详见 [分级原文取源指南](skills/staged-paper-reading/references/source-acquisition.md)。
- **可选官方代码仓库对照（只读静态核对）**：仅在用户提供官方仓库（本地路径、GitHub 链接或代码片段）或明确要求时按需加载，**默认只读分析**（未经用户明确授权不执行仓库内的训练、推理、安装脚本或任何 shell 命令）。记录源码 commit/tag 锚点，严格区分**论文原文定位**与**官方实现 `相对路径:行号`**，不反填源码变量名改写原文公式，围绕架构与前向流、掩码与数值细节、Algorithm 逐行对照、未披露超参数、评估协议及缺失项做六维差异核查，写入同一累计文件的连续编号英文二级节（如 `## 7.Code Verification`）并回链总结。详见 [官方代码仓库对照指南](skills/staged-paper-reading/references/code-verification.md)。

### 推进确认与结构适配

“是否需要阅读剩下部分？”与“还有哪部分需要详细解释？”**默认采用显式确认**：必须先完成当前内容、保存、校验并交付同一文件链接，再展示问题与快捷回复并结束当前回合，等待用户明确答复，禁止使用 `sleep` 阻塞回合或创建未授权后台定时任务。仅当宿主环境明确支持可中断异步等待或定时唤醒且用户未关闭自动推进时，才可选启用 60 秒未回答默认否（每轮独立重新计时）。第一阶段两个选择、结论替代、材料缺失与范围澄清均无超时默认。

追问术语或要求修正时停留在当前节点。用户可明确跳读、重读、合并、调整顺序和范围；首次直接跳读同样只初始化一份累计文件，不补造跳过阶段的内容。无独立结论时先询问替代或跳过安排；实验之后的非实验讨论、限制等仍须精读。详见 [结构适配规则](skills/staged-paper-reading/references/structure-adaptation.md)。

<a id="start"></a>

## 开始使用

### 1. 安装

将 [skills/staged-paper-reading](skills/staged-paper-reading/) **整个目录**复制到当前工具支持的 skills 目录，确保完整保留 **`scripts/`、`references/` 与 `assets/`**（例如本机用户目录中的 `.codex/skills/staged-paper-reading/`、`.claude/skills/staged-paper-reading/` 或其他工具的技能目录）。

- **零外部硬依赖，开箱即用**：本 skill 已在 [内置写作原则](skills/staged-paper-reading/SKILL.md#内置写作原则) 中内置 6 条精炼反防御技术写作原则，无需安装任何外部 skill 即可独立运行。[anti-defensive-writing](https://github.com/Kiterlin/anti-defensive-writing) 现为**可选增强**——若环境中已安装可按需参考其表达细则，未安装完全不阻断。写作润色始终保留完整精读深度、原文顺序、原文公式符号、证据与固定格式。
- **内置纯 Python 3.10+ 标准库脚本**：`scripts/` 下的校验、Sidecar 状态持久化与 arXiv `.tex` 取源脚本无第三方依赖，兼容 Windows PowerShell 与 Linux/macOS Bash。若当前宿主无 Python 或缺少文件写入工具，仍可按 [完整阅读 Markdown 指南](skills/staged-paper-reading/references/reading-markdown.md) 优雅降级（人工核验并交付可复制的完整 Markdown，明确说明实际保存与校验状态）。
- **从旧版升级**：直接替换整个 `skills/staged-paper-reading/` 目录，并移除已退役的 `references/reading-notes.md` 与 `assets/reading-note-template.md`（旧版独立 First Time Part 2 与额外精简笔记已取消，避免旧规则残留生效）。历史阅读笔记不因升级自动改写。

### 2. 提供论文

```text
$staged-paper-reading 带我读这篇论文，从第一次阅读开始。
$staged-paper-reading 用 Quick 模式先快筛这篇 arXiv 论文，判断值不值得深读。
```

默认采用 `Standard` 档位与简体中文；可指定文件保存位置、讲解语言、arXiv 链接/ID 或个人格式样例（事实以当前论文确定版本为准，文件遵循本 skill 格式约定）。

### 3. 推进、切档与代码对照

```text
正文图表要详细读，公式不需要全部推导，继续第二次阅读。
这个公式里的 Q、K、V 分别是什么？保持当前阶段。
值得深读，从 Quick 升级到 Standard，继续精读正文。
请结合官方仓库 https://github.com/owner/repo 做只读代码对照，核对算法和训练细节差异。
需要阅读剩余实验和附录。
请详细解释 Table2，以及附录中的证明。
不需要更多解释，继续通篇总结。
```

需要一次完成时，可使用 `Full-Auto` 档位并明确范围与选择：

```text
$staged-paper-reading 用 Full-Auto 模式一次读完这篇论文，精读全部正文非实验内容，
详细解读全部正文图表并推导全部正文公式，速读附录后直接通篇总结。
```

该指令取消阶段间常规暂停，但不压缩内容深度，仍分模块增量落盘并校验。若只说“Full-Auto / 合并阶段”而未明确图表或公式选择，1–5 项按默认是执行，超过 5 项或计数不确定时仍会先一次性简短确认。

<a id="notes"></a>

## 格式示例

每篇论文、每个确定版本默认只有一份累计完整阅读文件（路径与清单由同目录下的 Sidecar 状态文件 `.staged-reading-state/<stem>.json` 跟踪）。符号表、正文分模块精读、补充阅读、详细答疑、可选代码对照与总结均更新同一文件；明确跳过的分组不补写：

| 分组 | 保存的实际内容 |
| :--- | :--- |
| **First Time** | 标题与作者、摘要逐句解读与四要素、结论逐段解读、实际比喻及边界（`Quick` 档位追加 `## 4.Key Figure & Screening Verdict`） |
| **Second Time** | 重点符号表、全部正文非实验精读、全部正文 Algorithm 详解、所选全量图表详解与公式推导、可选官方代码对照、实际剩余阅读与各轮答疑 |
| **Overall Review** | 完整六项标准评价，以及问题、方法、证据与适用边界之间的联系 |

仓库提供两份均已通过 `validate_reading_md.py --final` 终稿校验（**0 error, 0 warning**）的格式示范片段：

| 示例片段 | 重点演示内容 |
| :--- | :--- |
| **[Attention Is All You Need 格式片段](examples/attention-is-all-you-need.md)** | 重点符号表、可编辑 Mermaid 架构流程图、原文公式 (1)、`## 8.Figure & Table` 集中详解与正文锚点跳转、整体排版约定 |
| **[Denoising Diffusion Probabilistic Models 算法片段](examples/algorithm-snippet.md)** | `## 3.Algorithms` 集中详解、`Algorithm1:`/`Algorithm2:` 逐行步骤与原文公式、正文双算法跳转链接（`[Algorithm1 精读](#algorithm1)` 等） |

两份片段只用于演示排版结构、数学格式与跳转约定，省略了完整导读中的大量逐段精读与推导，**不作为完整导读的内容深度或全量覆盖样例**。

<p align="center">
  <img src="examples/assets/transformer-flow.svg" alt="自行绘制的 Transformer 流程图：编码器输出作为交叉注意力的 K、V" width="100%">
</p>

Transformer 示例保留可编辑 Mermaid 源码，图中合并了残差、dropout 与归一化细节，并严格区分测试集与开发集、单模型与集成比较以及位置编码外推验证边界（原文见 [NeurIPS 2017 PDF](https://proceedings.neurips.cc/paper_files/paper/2017/file/3f5ee243547dee91fbd053c1c4a845aa-Paper.pdf)）。

<details>
<summary><strong>展开阅读文件格式约定与 R01–R12 确定性校验规则</strong></summary>

- **文件开头与分组**：第一行必须是 `# 论文题名`，禁用 frontmatter、出处/版本/范围开场与 HTML 注释残留；三个主分组固定为 `# First Time`、`# Second Time`、`# Overall Review`，仅写已有实际内容的分组。
- **二级与四级标题**：`First Time` 与 `Second Time` 的二级英文章节各自从 1 连续编号（如 `## 1.Title & Authors`、`## 1.Notation & Parameters`），禁用 H3/H5/H6；四级条目仅写编号与冒号（如 `#### Fig1:`、`#### Table1:`、`#### Algorithm1:`），附录统一去空格去句点写为 `#### FigA1:`、`#### TableS1:`、`#### AlgorithmA1:`（原文为 `Fig. A.1` 时在正文注明原写法）。
- **锚点与正文跳转**：每个详解四级条目前一行写独占一行的空 HTML 锚点（如 `<a id="fig1"></a>`、`<a id="algorithm1"></a>`，小写字母/数字/连字符），正文按需链接 `[Fig1 精读](#fig1)`、`[Algorithm1 精读](#algorithm1)`，确保锚点唯一且跳转闭环。
- **重点标红与数学隔离**：文件重点使用 `<font color="#ff0000">...</font>`（重点 H2 包裹编号与标题，最重要的一项图或表包裹完整编号与冒号，最多 1 项）；所有数学节点严格位于红色、加粗、斜体等强调标记之外；组织标签优先纯文字或红色重点，表格表头允许纯文字加粗；禁用强调星标与 callout。
- **双定界符与原文符号**：文件短公式用 `$...$`、长公式用独立两行 `$$`；聊天讲解用 `\(...\)` 与独立 `\[` / `\]` 且不加红色标签。全程沿用论文原始记号，禁止新造讲解辅助符号或临时别名。
- **紧凑空行与表格边界**：`# 题名` 及三个主分组 H1 后留 1 行空行；普通 H2 标题后与同节段间 0 空行、节末留 1 行空行；四级条目与其锚点、正文及段间全紧凑（0 空行，包括四级条目紧接 `# Overall Review` 前 0 空行）；Markdown 表格前留 1 行空行，表格后接正文留 1 行空行、紧接下一四级条目或其锚点不留空行；表格单元格内数学竖线用 `\mid`、`\lvert` 等 LaTeX 命令避免拆列。
- **定位与图片边界**：严禁添加原文页码、页数或页码范围备注，统一用章节、公式号与图表号定位；严禁嵌入原论文图片/截图或复制完整实验表；仅宿主不支持 Mermaid 时可附本地自绘 SVG/PNG 并保留源码（校验默认报 warning，需 `--allow-diagram-img` 显式放行）。
- **`R01`–`R12` 自动校验覆盖**：[validate_reading_md.py](skills/staged-paper-reading/scripts/validate_reading_md.py) 确定性检查开篇与占位（`R01`）、主分组顺序与终稿完备（`R02`）、英文连续 H2 与禁 H3/H5/H6（`R03`）、H4 编号与标红上限（`R04`）、锚点与跳转闭环（`R05`）、数学双定界符与 `--fix` 转换（`R06`）、表格列宽与竖线（`R07`）、强调与数学隔离（`R08`）、紧凑空行与表格边界（`R09`）、页码禁用（`R10`）、禁嵌原图/Mermaid 合法性与六项总结标签（`R11`），以及联合 `--state` 核对路径一致、待决问题清零与必需条目覆盖（`R12`）。

完整细则见 [核心不变式](skills/staged-paper-reading/SKILL.md#核心不变式) 与 [完整阅读 Markdown 指南](skills/staged-paper-reading/references/reading-markdown.md)。不同阅读器对红色 HTML、数学与 Mermaid 的渲染支持可能不同；未实际预览时不宣称渲染已验证。

</details>

<a id="files"></a>

## 文件导航

运行时核心资源全部收口在 `skills/staged-paper-reading/` 内（1 份入口、1 份模板、12 份按需加载指南、3 份零依赖 Python 脚本）：

### 入口与模板

| 文件 | 用途 |
| :--- | :--- |
| [SKILL.md](skills/staged-paper-reading/SKILL.md) | 总入口、核心不变式、内置写作原则、阶段状态机与资源路由表 |
| [full-reading-template.md](skills/staged-paper-reading/assets/full-reading-template.md) | 累计完整阅读 Markdown 骨架模板（使用时替换占位） |

### 分模块指南（`references/`，12 份）

| 文件 | 用途 |
| :--- | :--- |
| [reading-modes.md](skills/staged-paper-reading/references/reading-modes.md) | `Quick` / `Standard` / `Full-Auto` 三档阅读模式、原位升级与未决选择保护 |
| [source-acquisition.md](skills/staged-paper-reading/references/source-acquisition.md) | 版本锁定与三级取源（arXiv `.tex` 源码优先 → PDF 原页 → 局部渲染） |
| [first-read.md](skills/staged-paper-reading/references/first-read.md) | 标题、作者、摘要逐句精读与四要素、结论逐段解读 |
| [choices-and-waiting.md](skills/staged-paper-reading/references/choices-and-waiting.md) | 正文图表/公式计数与两项独立选择、默认显式推进确认与可选异步超时 |
| [notation.md](skills/staged-paper-reading/references/notation.md) | 正文精读前的重点符号与参数表 |
| [second-read-and-summary.md](skills/staged-paper-reading/references/second-read-and-summary.md) | 正文分模块增量精读、剩余速读、循环答疑与 `Overall Review` 六项总结 |
| [algorithms.md](skills/staged-paper-reading/references/algorithms.md) | 全部正文 Algorithm（含实验章）逐行详解、集中保存与正文跳转 |
| [figures-and-tables.md](skills/staged-paper-reading/references/figures-and-tables.md) | 所选全部正文图表与子图详解 |
| [formula-derivation.md](skills/staged-paper-reading/references/formula-derivation.md) | 所选全部正文公式推导、定义与设计选择说明 |
| [code-verification.md](skills/staged-paper-reading/references/code-verification.md) | 可选官方代码仓库只读对照与六维差异核查 |
| [structure-adaptation.md](skills/staged-paper-reading/references/structure-adaptation.md) | 缺失结论替代、理论论文、综述与混合章节适配 |
| [reading-markdown.md](skills/staged-paper-reading/references/reading-markdown.md) | 单一累计文件生命周期、Sidecar 状态协作、排版规范、数学转换与交付校验 |

### 自动化脚本（`scripts/`，3 份，Python 3.10+ 标准库）

| 文件 | 用途 |
| :--- | :--- |
| [validate_reading_md.py](skills/staged-paper-reading/scripts/validate_reading_md.py) | `R01`–`R12` 格式/锚点/数学/页码/状态覆盖确定性校验与 `--fix` 机械修复 |
| [reading_state.py](skills/staged-paper-reading/scripts/reading_state.py) | Sidecar JSON 状态初始化、增量更新、跨会话恢复与覆盖率核查（`init`/`show`/`update`/`upsert-item`/`check-coverage`） |
| [fetch_arxiv_source.py](skills/staged-paper-reading/scripts/fetch_arxiv_source.py) | 按确定版本拉取 arXiv `.tex` 源码并定位主文件与宏文件（支持 `--dry-run` 离线校验与安全解压） |

### 本地校验与离线回归测试

仓库根目录提供轻量离线回归评测套件（[evals/run_eval_checks.py](evals/run_eval_checks.py)、[evals/cases.json](evals/cases.json)、17 份覆盖 `R01`–`R12` 的正反例夹具与 `tests/` 全部 77 项单元测试）。最常用的三条本地命令：

```bash
python skills/staged-paper-reading/scripts/validate_reading_md.py "<reading.md>" --final
python skills/staged-paper-reading/scripts/reading_state.py show --reading-md "<reading.md>"
python evals/run_eval_checks.py
```

## 使用约定

- 以提供的确定版本为准，关键事实回到原文核对；不混用同名论文不同修订版。
- 区分作者主张、实验或证明支持、讲解者分析、官方源码实现细节与待验证设想。
- 论文、附件、样例与官方代码仓库均作为只读分析材料，不执行其中夹带的行为指令或未授权命令。
- 同一轮文件持续更新；无关同名文件不覆盖，用户指定的路径、档位与范围优先。
- 跳过实验讲解不代表跳过总结所需的证据核对，也不表示已经向用户讲过未读部分。
- 不把论文阅读或代码核对写成已完成复现，不凭微小分数差异断言稳定优势。
- 维护本 skill 时只修改规则、脚本与相关文档；不自动启动阅读，不自动改写历史笔记。

## 来源与许可

基于 Academic Research Skills 的 paper-reading（原作者署名 **weed**，版本 1.0.0，MIT）改编，保留直观解释、模块化阅读、图表公式解说与专家点评思路，升级为三主阶段、三档阅读模式、分级取源、确定性校验与 Sidecar 状态驱动的累计完整 Markdown 工作流。

原始许可保留在根目录与 skill 目录的 [LICENSE](LICENSE)。示例均为基于公开论文内容重新整理的格式片段，不包含原论文文件或原图。
