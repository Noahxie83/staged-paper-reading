# Phase 1 审核报告（Request Changes — 2 处解析边界缺陷待修）

- **审核提交**：`8c3eadb` (`feat(phase-1): add reading-md validator script and align example compliance`)
- **审核结论**：**有条件退回修复（2 处聚焦于 `validate_reading_md.py` 的真实边界误报）**
- **总体评价**：本次交付质量很高——改动范围零越界，纯标准库实现干净严谨（含原子写回、BOM/换行保真、Windows 控制台编码兼容），28 项单元测试全部通过，`examples/attention-is-all-you-need.md` 与 `full-reading-template.md` 均已 100% 对齐规范。但独立红队边界测试发现 `validate_reading_md.py` 存在 **2 处高频中文/公式真实场景误报**，建议在本阶段直接修干净，再进入 Phase 2。

---

## 已通过验收的部分（无需改动）

1. **改动范围控制**：仅触达 5 个允许文件，未修改 `SKILL.md`、`references/*.md`、`README.md`、`assets/*.svg` 或 `docs/plans/0*.md`。
2. **`examples/attention-is-all-you-need.md`**：补齐 `## 1.Title & Authors`（并核对原文随机排序/等贡献脚注），彻底移除违规辅助符号 `$M$` 与 `$h_t=f(h_{t-1},x_t)$`，恢复原文公式 (1)，修正 `Table3:` 后空行与六项 `Overall Review` 标准标签；`--final` 0 error / 0 warning。
3. **`skills/staged-paper-reading/assets/full-reading-template.md`**：精准删除第 25 行多余空行（`-1` 行）。
4. **独立复跑验证**：在 Windows + Python 3.14.7 环境下，`python -m unittest discover -s tests -v`（28/28 ok）及两条 `examples/attention-is-all-you-need.md --final` 校验命令均退出码 `0`。

---

## 待修复缺陷（共 2 项）

### Defect 1（R06 & `--fix`）：货币金额位于 LaTeX 命令/括号开头公式同行之前时误报未闭合公式，且导致 `--fix` 静默跳过转换

- **定位**：`skills/staged-paper-reading/scripts/validate_reading_md.py` L185–187（`put_inline_math`）
- **最小复现输入**：
  1. `Training costs $5 and uses $\alpha = 0.1$.` → 误报 `[R06] error: Inline dollar math must close on the same line.`
  2. `Cost is $10–$20 and uses $\alpha = 0.1$.` → 误报 `[R06] error`
  3. `Budget is $5 and $(a+b)=c$.` → 误报 `[R06] error`
  4. `费用为 $5，参数为$\alpha = 0.1$。` → 误报 `[R06] error`
  5. `--fix` 输入 `Cost is $5 and \(\alpha = 0.1\).` → 因往返校验命中上述 bug，导致 `\(\alpha = 0.1\)` 未被转换为 `$\alpha = 0.1$`。
- **根因**：L186 仅检查 `re.match(r"[A-Za-z0-9]", source[following.end():])`，遗漏了以 `\`（如 `\alpha`、`\operatorname`）、`(`、`[`、`{` 等开头的 LaTeX 公式，以及 `following` 前本身为空白符（闭合 `$` 前通常不为空白）的情形。
- **修复要求**：
  - 放宽 `following` 被识别为“下一段公式起始 `$`”的条件（例如 `source[following.end():]` 以 `[A-Za-z0-9\\(\[{]` 开头，或 `following` 前一个字符为空白且其后紧跟非空白字符），确保上述 5 个复现用例全部通过且 `--fix` 正常完成转换；
  - 同时保持回归用例 `$1-2$`、`$0.5 x$`、`$1-2$倍` 仍被正确识别为行内数学，且 chat 模式下 `$1-2$` 仍报 `R06`。

---

### Defect 2（R08）：中文全角标点紧接闭合 `**` 且后紧贴行内公式（无空格）时，强调栈未闭合导致后续公式误报 `R08`

- **定位**：`skills/staged-paper-reading/scripts/validate_reading_md.py` L535–559（`check_emphasis`）
- **最小复现输入**：
  1. `**注意：**$x_t$满足**条件：**$y_t$。` → 在 `$x_t$` 处误报 `[R08] error: Keep math outside all emphasis markers.`
  2. `**模型（Base）**$d_k=64$且**模型（Big）**$d_k=64$。` → 在 `$d_k=64$` 处误报 `[R08] error`
- **根因**：中文技术笔记极常出现 `**标签：**$x_t$` 或 `**名称（缩写）**$x_t$`（标点在 `**` 内、后紧接数学无空格）。由于数学被掩码为 `\ufffc`（既非空白也非标点），L545 的 CommonMark 标点 flanking 条件 `not before_punct or after.isspace() or after_punct` 将闭合 `**` 判为 `closes = False`、`opens = True`，导致强调栈未弹出并在下一个 `**` 出现时把夹在中间的合法数学误判为“位于强调标记内部”。
- **修复要求**：
  - 修正 Markdown 强调闭合判定（例如：当对应标记栈已有未闭合开标签时，若 `after == "\ufffc"` 或 `before` 为常见中文/闭合标点且当前 run 长度与栈顶匹配，正确将其识别为闭合标签；同时兼顾 `*` 与 `**` 长度配对，避免单双星号错配）；
  - 必须确保所有**真正包裹数学的强调**仍 100% 触发 `R08`（包括 `**$x_t$**`、`*$x_t$*`、`**注意：$x_t$ 很关键**`、`**a** $x_t$ **b $y_t$ c**` 等）。

---

## 修复与复验要求

1. 仅修改以下文件：
   - `skills/staged-paper-reading/scripts/validate_reading_md.py`
   - `tests/test_validate_reading_md.py`（为 Defect 1 与 Defect 2 补齐全部上述正反回归测试用例）
   - `docs/plans/reports/01-report.md`（追加“Phase 1 复修记录”与最新验收输出）
2. 禁止修改 `docs/plans/0*.md`、`docs/plans/reviews/*`、`SKILL.md`、`references/*.md` 或 `examples/*`。
3. 跑通全部验收命令并确认退出码为 `0`：
   ```bash
   python -m unittest discover -s tests -v
   python skills/staged-paper-reading/scripts/validate_reading_md.py examples/attention-is-all-you-need.md --final
   python skills/staged-paper-reading/scripts/validate_reading_md.py examples/attention-is-all-you-need.md --final --format json
   ```
4. 提交（推荐 `fix(phase-1): handle latex starters after currency and cjk bold before math`）并推送至 `origin/refactor/v2-optimization`，完成后再次通知审核。
