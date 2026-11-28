# 阅读档位

默认 `Standard`；用户指定时切至 `Quick` 或 `Full-Auto`，用 [`reading_state.py`](../scripts/reading_state.py) 同步 `--mode`。排版与交付见[文件指南](reading-markdown.md)。

## 三档模式对照

| 档位 | `reading_state.py --mode` | 适用场景 | 执行范围与暂停策略 |
|---|---|---|---|
| **Standard（默认）** | `standard` | 完整精读主线并沉淀详尽笔记 | 三主阶段与可选剩余阅读/答疑；First Time 后确认两项选择，之后按[推进确认](choices-and-waiting.md)交互 |
| **Quick（快筛）** | `quick` | 快评是否值得深读 | 仅 First Time（标题与作者、逐句摘要与四要素、结论或结构适配）+ 核心图 1 张速览 + 深读判断；单次交付，不读全正文 |
| **Full-Auto（一键全通）** | `full_auto` | 已确认深读，一次产出完整笔记 | 取消阶段间暂停，按序完成三阶段及指定剩余阅读；仍分模块增量落盘并校验 |

## `Quick` 快筛与升级

### 快筛执行

- 状态：沿用唯一 `reading_md_path` 与 Sidecar（`init --mode quick`），用 `update --add-skipped "Second Time" --add-skipped "Overall Review"`；完稿设 `--stage completed`。
- 结构：`# First Time` 写 `## 1.Title & Authors`、`## 2.Abstract`、`## 3.Conclusion`（无独立结论见[结构适配](structure-adaptation.md)），追加 `## 4.Key Figure & Screening Verdict`：
  - **核心图速览**：选 1 张最代表核心机制或证据的正文图（无图选关键表，均无说明），用正文/列表讲清目的、数据流或核心证据及边界；不建 `<a id="fig1"></a>` 与 `#### Fig1:`，防升级后与 `Second Time` 锚点冲突或重排。
  - **深读判断**：用 3–4 条有证据的短项说明研究价值、方法/证据可信度信号、门槛与风险，给“建议升级 `Standard` 深读”或“到此止步”结论与下一步提示。
- 校验：`python scripts/validate_reading_md.py "<reading_md_path>" --state "<state_path>" --final`（`skipped_groups` 与 `--final` 协同），0 error 交付。

### 升级至 `Standard`

- 保留 `# First Time`（`## 1`–`## 4`）原样，不重排编号、不新建文件。
- 用 `update --mode standard --remove-skipped "Second Time" --remove-skipped "Overall Review"` 切档并解除跳过。
- 报告正文图表/公式计数与默认值，按[选择与等待](choices-and-waiting.md)确认两项选择，从 `# Second Time` 的 `## 1.Notation & Parameters` 接续精读、正文算法与已选全量图表/公式；原速览图按 `#### FigN:` 与唯一锚点完整展开。

## `Full-Auto` 触发与护栏

- 仅用户明确要求“合并全部阶段 / 一键全通 / Full-Auto”时启用（`--mode full_auto`），默认 `Standard`。
- **未决选择保护**：已明确选择直接执行；未交代图表/公式选择时，1–5 项按默认“是”，超 5 项或计数不确定且未显式授权全量（如“全量图表和公式都要，中途不要暂停”）时，先一次性简短确认未决选择与缺失结论替代，不擅自跳过或按篇幅删减。
- **深度不降级**：仅取消阶段间暂停，不压缩深度。Second Time 按[正文精读指南](second-read-and-summary.md)分模块增量落盘并同步状态；收尾执行 `check-coverage --final` 与 `validate_reading_md.py --final --state` 清零错误后交付。
