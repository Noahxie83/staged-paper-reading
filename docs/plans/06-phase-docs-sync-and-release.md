# Phase 6 执行提示词：文档全景同步、视觉流程图更新、全量终验与发布收尾

> **执行前提**：请先确认位于仓库根目录与分支 `refactor/v2-optimization`，并执行 `git pull --ff-only origin refactor/v2-optimization` 同步到最新提交（Phase 1–5 均已审核通过，最新提交 `ed6479a`）。  
> **角色定位**：你是本阶段的执行端（Executor，推荐 **agy CLI**）。这是整个 v2 优化计划的**收官阶段**：负责把门面文档 `README.md` 与两张 SVG 流程图全面同步到 v2 最终架构，修清所有失效锚点链接，跑通全仓库终验，并产出可直接用于合并 PR、更新 GitHub 仓库简介与同步本地 Magpie 的发布交付包。

---

## 1. 本阶段目标

1. **全面翻新根目录 `README.md`**：消除全部过时描述与断链，清晰呈现 v2 完整能力（三主阶段 + 命名阅读档位 + arXiv `.tex` 优先取源 + Sidecar 状态持久化 + `R01`–`R12` 确定性校验 + 官方代码对照 + 双格式示范片段 + 零外部硬依赖安装 + 一键离线回归评测）。
2. **同步更新两张 SVG 流程图**：按现有编辑部杂志视觉风格（暖米底 `#f5f2e9`、深墨绿 `#173b42`、柔和灰绿 `#526c6c`、陶土红 `#b44d2c`、保留动画与 `prefers-reduced-motion` 无障碍支持）更新 `assets/workflow.svg` 与 `assets/reading-flow.svg`，使其文案与 v2 最终流程一致（体现 Algorithm 必讲、校验落盘、阅读档位/答疑汇入同一文件）。
3. **全量终验与链接/XML 校验**：跑通 `python evals/run_eval_checks.py`（6/6 checks + 全部 77 项单测）、验证 `README.md` 内全部本地路径与 `#anchor` 锚点 0 断链、验证两份 SVG 为合法 XML。
4. **产出完整发布收尾报告（`docs/plans/reports/06-report.md`）**：包含 v1（`d854a6d`）→ v2 全景演进与体量对比审计、可直接粘贴到 GitHub 的 **PR 合并摘要**、可直接替换旧简介的 **GitHub Repository Description 建议文案（中/英可选）**，以及**本地 Magpie 同步部署命令**。

---

## 2. 必读参考文档（修改前必须完整阅读）

- `docs/plans/00-master-plan.md`（核对 v1 基线数据 `d854a6d` 与全部已锁定不变式）
- `README.md`（全文 L1–206，重点排查现存失效链接与过时表述）
- `assets/workflow.svg`（全文 L1–22）与 `assets/reading-flow.svg`（全文 L1–53）
- `skills/staged-paper-reading/SKILL.md`（核对最新标题锚点、路由表、6 条内置写作原则与核心不变式）
- `skills/staged-paper-reading/references/reading-modes.md`、`source-acquisition.md`、`code-verification.md`、`choices-and-waiting.md`、`reading-markdown.md`
- `examples/attention-is-all-you-need.md` 与 `examples/algorithm-snippet.md`
- `evals/run_eval_checks.py`（核对 `local_links` 校验规则与一键评测命令）

---

## 3. 实施任务清单

### Task 6.1：全面翻新 `README.md`

保留现有干净克制的排版审美（封面图 `assets/cover.png`、顶部 4 枚 SVG 导航按钮 `#workflow` / `#start` / `#notes` / `#files`、折叠 `<details>` 细节块、无多余花哨徽章），完成以下精确更新：

1. **顶部副标题与简介区（L1–25）**：
   - 更新关键词条（体现：简体中文 · 分阶段精读 · `Quick`/`Standard`/`Full-Auto` 档位 · 算法必讲 · 确定性校验 · 累计 Markdown）；
   - 简要交代“零外部硬依赖，开箱即用；内置纯 Python 标准库校验与状态持久化脚本”。
2. **阅读流程与交互更新（`#workflow`）**：
   - 更新 Mermaid 流程图与说明：
     - 将 `实际等待 60 秒，未答默认否` 改为 **默认显式确认（提供快捷回复）；仅宿主明确支持可中断异步唤醒时可选 60 秒默认否**；
     - 体现 Second Time 分模块增量落盘、保存前运行 `validate_reading_md.py` 校验与 Sidecar 状态同步；
   - 新增简洁的 **三档阅读模式** 小节（一张清晰对比表：`Standard` 默认 / `Quick` 快筛及无损原位升级 / `Full-Auto` 一键全通与未决保护），链接 `skills/staged-paper-reading/references/reading-modes.md`；
   - 简洁介绍 **分级取源（arXiv `.tex` 源码优先）** 与 **可选官方代码仓库对照（只读核对实现差异）**，分别链接 `source-acquisition.md` 与 `code-verification.md`；
   - 保留 `两个独立选择`、`正文 Algorithm 默认详解`、`推进确认与结构适配`。
3. **开始使用（`#start`）**：
   - **修复安装说明与断链**：
     - 复制 `skills/staged-paper-reading/` 整个目录时明确保留 **`scripts/`、`references/` 与 `assets/`**；
     - **移除 `anti-defensive-writing` 强制安装要求**：说明本 skill 已在 [内置写作原则](skills/staged-paper-reading/SKILL.md#内置写作原则) 中内置 6 条精炼反防御技术写作原则，零外部依赖即可直接运行；[anti-defensive-writing](https://github.com/Kiterlin/anti-defensive-writing) 现为**可选增强**（已安装可按需参考，未安装完全不阻断）；
     - 修正原 L102 断链（`#默认写作-skill` → `#内置写作原则`）与原 L170 断链（`#文本格式限定` → 指向 `references/reading-markdown.md`）；
     - 注明 Python 3.10+ 标准库脚本用于本地格式校验（`R01`–`R12`）、Sidecar 状态持久化与 arXiv `.tex` 拉取，无 Python 环境下仍可优雅降级；
     - 保留清晰简洁的旧版升级提示（替换整个目录并移除旧版遗留文件，不自动改写历史笔记）。
   - **更新用法示例**：在 `提供论文` / `推进或调整` 中补充 `Quick` 快筛、从 `Quick` 升级 `Standard`、`Full-Auto` 以及提供官方代码仓库做只读对照的自然中文示例。
4. **格式示例（`#notes`）**：
   - 并列展示两份均 100% 通过 `validate_reading_md.py --final` 校验的格式片段：
     - **[Attention Is All You Need 格式片段](examples/attention-is-all-you-need.md)**（演示符号表、Mermaid 流程图、原文公式 (1)、图表跳转与整体格式）；
     - **[Denoising Diffusion Probabilistic Models 算法片段](examples/algorithm-snippet.md)**（演示 `## 3.Algorithms` 集中详解、`Algorithm1:`/`Algorithm2:` 逐行步骤与正文跳转链接）；
   - 保留 `examples/assets/transformer-flow.svg` 预览图及折叠的 `<details>展开阅读文件格式约定</details>`（同步加入 4 条边界细则与 `R01`–`R12` 校验脚本说明）。
5. **完整文件导航与开发验证（`#files`）**：
   - 完整列出运行时目录全部资源（`SKILL.md`、`assets/full-reading-template.md`、全部 **12 份 `references/*.md`**、全部 **3 份 `scripts/*.py`**），所有路径准确无断链；
   - 新增简洁的 **本地校验与离线回归测试** 小节，给出 3 条最常用命令：
     ```bash
     python skills/staged-paper-reading/scripts/validate_reading_md.py "<reading.md>" --final
     python skills/staged-paper-reading/scripts/reading_state.py show --reading-md "<reading.md>"
     python evals/run_eval_checks.py
     ```

---

### Task 6.2：同步更新 `assets/workflow.svg` 与 `assets/reading-flow.svg`

保持与原仓库封面 `assets/cover.png` 及导航按钮完全一致的编辑部暖米配色体系（`#f5f2e9` 背景、`#173b42` 主字、`#526c6c` 副字、`#8fa9a4` / `#d8dfd8` 细线、`#b44d2c` 强调迹线），做克制、精致、高可读的同步更新：

1. **`assets/workflow.svg`**（1280×440 静态英文总览图）：
   - 更新 `<desc>` 与文字，使 `Second Time` 准确体现 `Notation, close reading, algorithms` / `Figures & equations by choice`，并在底部总括条体现单一累计文件与确定性校验（例如：`Quick / Standard / Full-Auto · Every stage and Q&A updates & validates one cumulative Markdown file.`）；
   - 确保所有文字在 1280×440 画布内不裁切、不重叠、对齐工整。
2. **`assets/reading-flow.svg`**（960×356 动画中文流程图）：
   - 保留原有优雅动画（`.trace` / `.ink` / `.finish`）与 `@media(prefers-reduced-motion:reduce)` 无障碍静态回退；
   - 更新 `<desc>` 与 `Second Time` 副标题为 `正文精读与算法详解，图表公式按需展开`（确保文本宽度仍完美落在 `x=36..300` 左侧区域内，不与 `x=308` 连线重叠！）；
   - 更新右侧卡片或底注，体现校验与累计同步（例如底注：`每轮答疑与代码对照也保存在这里，自动校验后交付。` 或简洁保持在卡片宽度内不溢出 `x=924`）。
3. 严禁修改 `assets/cover.png` 与 `assets/nav-*.svg`（保持原视觉资产完整）。

---

### Task 6.3：全仓库终验与生成发布收尾报告 `docs/plans/reports/06-report.md`

在 `docs/plans/reports/06-report.md` 中完整记录：
1. **改动文件清单与 SVG/README 核对说明**；
2. **v1（`d854a6d`）→ v2（当前）全景演进对比表**：
   - 入口 `SKILL.md` 体量变化（`13,585 → 4,329` 字符，`-68.1%`；`192 → 80` 行）；
   - 运行时 Markdown 总量变化（原 11 份 `38,408` 字符 → 现 14 份含 3 份新增扩展指南共 `24,819` 字符，仍下降 `-35.4%`）；
   - 自动化脚本数量（`0 → 3`）、离线单元测试数量（`0 → 77`）、离线回归评测矩阵（`0 → 6 场景 + 17 正反 fixtures 覆盖 R01–R12`）、外部硬依赖（`1 → 0`）；
3. **第 5 节全部终验命令的完整实测输出**；
4. **发布收尾可直接复制的三件套**：
   - **GitHub Pull Request 标题与完整 PR Body**（面向 `refactor/v2-optimization` → `main`）；
   - **GitHub 仓库 Description 建议更新文案**（简洁 ≤120 字符，取代旧版“四阶段…自动精简笔记”）；
   - **本地 Magpie 同步部署指令**（说明合并后将 `skills/staged-paper-reading/` 同步到本机 Magpie 源目录 `C:\Users\noahx\.config\magpie\library\skills\staged-paper-reading`，由 Magpie 自动分发到 `.gemini/config/skills/`，避免只改目标目录被覆盖）。

---

## 4. 禁止事项（Anti-Pattern Guards）

- **严禁修改 `skills/staged-paper-reading/`、`evals/`、`tests/`、`examples/` 下的任何文件**（本阶段只更新门面文档 `README.md`、两张流程图 `assets/workflow.svg` & `assets/reading-flow.svg`，以及收尾报告 `docs/plans/reports/06-report.md`）。
- **严禁修改 `docs/plans/0*.md`、`docs/plans/reviews/*`、`assets/cover.png`、`assets/nav-*.svg`**。
- **严禁在 `README.md` 中残留任何死链接、旧锚点（`#默认写作-skill`、`#文本格式限定`）或已过时描述（如强制安装 `anti-defensive-writing`、默认 60 秒等待）**。
- **严禁直接向 `main` 分支推送或合并**（仍在 `refactor/v2-optimization` 提交推送，等待审核端最终验收后由用户确认合并）。

---

## 5. 验收检查清单（Verification Checklist）

提交前必须在仓库根目录运行以下全部检查并确保 100% 通过：

```bash
# 1. 运行全仓库一键离线回归评测（6/6 checks + 全部 77 项单元测试）
python evals/run_eval_checks.py

# 2. 校验 README.md 全部本地文件链接与 #anchor 锚点零断链，且两份 SVG 为合法 XML
python - <<'PY'
import re
import runpy
import xml.etree.ElementTree as ET
from pathlib import Path

root = Path.cwd()
harness = runpy.run_path(str(root / "evals/run_eval_checks.py"))
local_links = harness["local_links"]

readme_path = root / "README.md"
readme_text = readme_path.read_text(encoding="utf-8")

# Check all Markdown links and anchors (including cross-file anchors into SKILL.md / references)
found_links = local_links(readme_path, readme_text)
print(f"README verified local Markdown links: {len(found_links)}")

# Also check HTML href/src attributes inside README
html_targets = re.findall(r'(?:href|src)="([^"]+)"', readme_text)
anchors = harness["markdown_anchors"](harness["markdown_body"](readme_text))
for target in html_targets:
    if target.startswith(("http://", "https://", "mailto:")):
        continue
    if target.startswith("#"):
        assert target[1:] in anchors, f"Broken internal HTML anchor in README: {target}"
    else:
        path_part = target.split("#", 1)[0]
        assert (root / path_part).exists(), f"Broken HTML asset/link in README: {target}"

# Verify all 12 references, 3 scripts, template, both examples, and eval runner are linked in README
expected_paths = {
    "skills/staged-paper-reading/SKILL.md",
    "skills/staged-paper-reading/assets/full-reading-template.md",
    "examples/attention-is-all-you-need.md",
    "examples/algorithm-snippet.md",
    *{p.relative_to(root).as_posix() for p in (root / "skills/staged-paper-reading/references").glob("*.md")},
    *{p.relative_to(root).as_posix() for p in (root / "skills/staged-paper-reading/scripts").glob("*.py")},
}
missing = sorted(expected_paths - found_links)
assert not missing, f"README is missing links to: {missing}"

# Ensure no stale anchor strings remain
for stale in ("#默认写作-skill", "#文本格式限定", "实际等待 60 秒，未答默认否"):
    assert stale not in readme_text, f"Stale string still in README: {stale}"

# Validate both SVGs as well-formed XML
for svg in ("assets/workflow.svg", "assets/reading-flow.svg"):
    tree = ET.parse(root / svg)
    assert tree.getroot().tag.endswith("svg"), f"Invalid SVG root in {svg}"
    print(f"SVG valid XML: {svg}")

print("ALL PHASE 6 README & SVG CHECKS PASSED!")
PY

# 3. 确认改动范围干净，仅含 README.md、两张 SVG 与报告
git status
git diff --stat
git diff --check
```

---

## 6. 提交与交付要求

1. 写入完整的 `docs/plans/reports/06-report.md`（含演进对比审计、全部验收输出、PR 摘要、GitHub Description 文案与本地 Magpie 同步指引）。
2. 提交到 `refactor/v2-optimization` 分支并推送至远端：
   - 推荐 commit message：`docs(phase-6): refresh README and workflow SVGs for v2 release`
3. 推送完成后通知用户，由架构/审核端完成最终总审并交付合并/部署指令。
