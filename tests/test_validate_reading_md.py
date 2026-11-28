import codecs
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = REPO_ROOT / "skills/staged-paper-reading/scripts/validate_reading_md.py"
EXAMPLE = REPO_ROOT / "examples/attention-is-all-you-need.md"

FIRST_TIME = """# A Paper Title

# First Time

## 1.Abstract
Abstract text.
"""

REVIEW = """# Overall Review

- <font color="#ff0000">主要贡献：</font> The contribution.
- 技术优点: An advantage.
- 潜在不足：A limitation.
- 相关工作定位：Related work.
- 启发与延伸：A research direction.
- 适合谁读：The intended audience.
"""

COMPLETE = FIRST_TIME + r"""
# Second Time

## 1.Method, Results & Notes (A/B)
See [Fig1 details](#fig1), [Table1 details](#table1), and [Algorithm1 details](#algorithm1).
See [FigA1 details](#fig1-appendix) and [TableS1 details](#tables1).
The budget ranged from $10–$20. Other amounts include $5, $100M, and \$100.
The nominal fee is $5 and the variable is $x_t$.
PageRank uses a page table example here. The p-value satisfies p < 0.05 and $p_1$ is a variable.
Inline math includes $x_t + y_t$, $x^*$, $a_1 + b_2$, and $\mathbf{x}$. `` ` $ p. 5 ★ <!-- --> `` is literal.
````markdown
# Apparent title
### Apparent forbidden heading
\(x\)
```
<!-- Literal comment and page 10 -->


````
~~~text
---
删除本说明
```math
$$
~~~
```mermaid

flowchart TD
    A --> B
```
$$
y_t = x_t + 1


+ z_t
$$

## <font color="#ff0000">2.Figures, Tables & Algorithms</font>
See [Fig1 again](#fig1) and [an external link](https://example.test/#unrelated).
<a id="fig1"></a>
#### <font color="#ff0000">Fig1:</font>
An explanation of the first figure.
<a id="table1"></a>
#### Table1:
An explanation of the first table.

| **Variable** | Meaning |
|---|:---|
| $P(y \mid x)$ | Conditional probability |
| $\lvert x \rvert$ | Absolute value |
| $x \| y$ | Escaped pipe |
| `a|b` | Literal pipe |

The table ends before this paragraph.
<a id="algorithm1"></a>
#### <font color="#ff0000">Algorithm1:</font>
An explanation of the first algorithm.
<a id="fig1-appendix"></a>
#### FigA1:
The first figure in the appendix.
<a id="tables1"></a>
#### TableS1:
The first supplemental table.
""" + REVIEW


class ValidateReadingMarkdownTests(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.directory = Path(workspace.name)
        self.input_path = self.directory / "reading.md"
        self.state_path = self.directory / "state.json"

    def run_validator(self, path, *args):
        return subprocess.run(
            [sys.executable, "-X", "utf8", str(VALIDATOR), str(path), *args],
            cwd=REPO_ROOT,
            capture_output=True,
            encoding="utf-8",
            timeout=10,
            check=False,
        )

    def validate(self, document, *args):
        self.input_path.write_bytes(document.encode("utf-8"))
        return self.run_validator(self.input_path, *args)

    def write_state(self, **fields):
        state = {
            "schema_version": 1,
            "reading_md_path": str(self.input_path.resolve()),
            "inventory": {},
            **fields,
        }
        self.state_path.write_text(json.dumps(state), encoding="utf-8")

    def validate_with_state(self, document, *args):
        return self.validate(document, "--state", str(self.state_path), "--format", "json", *args)

    def assert_exit(self, result, expected):
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)

    def assert_no_issues(self, result, path, mode="file"):
        self.assert_exit(result, 0)
        self.assertEqual(
            json.loads(result.stdout),
            {
                "path": str(path),
                "mode": mode,
                "ok": True,
                "error_count": 0,
                "warning_count": 0,
                "issues": [],
            },
        )

    def assert_issue(self, document, rule, *args, severity="error"):
        result = self.validate(document, *args)
        self.assert_exit(result, 1 if severity == "error" else 0)
        self.assertRegex(
            result.stdout,
            rf"{re.escape(str(self.input_path))}:[1-9]\d*:[1-9]\d* \[{rule}\] {severity}:",
        )

    def test_complete_file_passes_final_with_zero_issues(self):
        result = self.validate(COMPLETE, "--final", "--format", "json")
        self.assert_no_issues(result, self.input_path)

    def test_r01_frontmatter_metadata_and_template_residue(self):
        cases = {
            "YAML frontmatter": "---\ntitle: A Paper\n---\n" + FIRST_TIME,
            "reserved group as title": FIRST_TIME.split("\n\n", 1)[1],
            "metadata before group": FIRST_TIME.replace(
                "# First Time", "作者：Example Author\n\n# First Time"
            ),
            "HTML comment": FIRST_TIME + "<!-- hidden -->\n",
            "template marker": FIRST_TIME + "按原文填写\n",
        }
        for description, document in cases.items():
            with self.subTest(description=description):
                self.assert_issue(document, "R01")

    def test_r02_group_names_order_and_final_requirements(self):
        cases = {
            "rewritten group": FIRST_TIME.replace("# First Time", "# First Time Part 2"),
            "out of order": FIRST_TIME.replace("# First Time", "# Second Time")
            + "\n# First Time\n\n## 1.Abstract\nOther text.\n",
            "duplicate group": FIRST_TIME + "\n# First Time\n\n## 1.Abstract\nOther text.\n",
        }
        for description, document in cases.items():
            with self.subTest(description=description):
                self.assert_issue(document, "R02")
        self.assert_issue(FIRST_TIME, "R02", "--final")

    def test_final_allows_repeated_and_comma_separated_skips(self):
        skip_options = (
            ["--allow-skipped", "Second Time", "--allow-skipped", "Overall Review"],
            ["--allow-skipped", "Second Time,Overall Review"],
        )
        for options in skip_options:
            with self.subTest(options=options):
                result = self.validate(FIRST_TIME, "--final", *options, "--format", "json")
                self.assert_no_issues(result, self.input_path)

    def test_r03_secondary_heading_number_text_and_level(self):
        invalid_headings = (
            "## 2.Abstract",
            "## 1. Abstract",
            "## 1.摘要",
            '## 1.<font color="#ff0000">Abstract</font>',
            '## <font color="#ff0000">1.Abstract',
            '## 1.Abstract</font>',
            "### Abstract",
            "##### Abstract",
            "###### Abstract",
        )
        for heading in invalid_headings:
            with self.subTest(heading=heading):
                self.assert_issue(FIRST_TIME.replace("## 1.Abstract", heading), "R03")

    def test_r04_fourth_level_shape_and_highlight_limit(self):
        for heading in (
            "#### Fig 1:",
            "#### Fig.1:",
            "#### Fig1：",
            "#### Table1: Results",
            "#### AlgorithmUnnumbered:",
            "#### Eq1:",
            '#### <font color="#ff0000">Fig1</font>:',
        ):
            with self.subTest(heading=heading):
                self.assert_issue(FIRST_TIME + f"{heading}\nDetails.\n", "R04")
        highlighted_entries = (
            '#### <font color="#ff0000">Fig1:</font>\nFigure details.\n'
            '#### <font color="#ff0000">Table1:</font>\nTable details.\n'
        )
        self.assert_issue(FIRST_TIME + highlighted_entries, "R04")

    def test_r05_anchor_and_link_integrity(self):
        cases = (
            '[Fig1 details](#fig1)\n',
            '[Fig2 details](#fig1)\n<a id="fig1"></a>\n#### Fig1:\nFigure details.\n',
            '<a id="fig2"></a>\n#### Fig1:\nFigure details.\n',
            '<a id="Fig1"></a>\n#### Fig1:\nFigure details.\n',
            '<a id="fig1"></a>\n\n#### Fig1:\nFigure details.\n',
            'Lead <a id="fig1"></a>\n#### Fig1:\nFigure details.\n',
            '<a id="fig1"></a>\n#### Fig1:\nOne note.\n'
            '<a id="fig1"></a>\n#### Fig1:\nAnother note.\n',
        )
        for case in cases:
            with self.subTest(case=case):
                self.assert_issue(FIRST_TIME + case, "R05")

    def test_r06_file_math_delimiters_and_block_closure(self):
        for case in (
            r"Inline \(x_t\)." + "\n",
            "\\[\nx_t\n\\]\n",
            "$$x_t$$\n",
            "Text before $$\nx_t\n$$\n",
            "Unclosed $x_t\n",
            "$$\nx_t\n",
            "```latex\nx_t\n```\n",
            "~~~tex\nx_t\n~~~\n",
            "```math\nx_t\n```\n",
        ):
            with self.subTest(case=case):
                self.assert_issue(FIRST_TIME + case, "R06")
        result = self.validate(FIRST_TIME + "````plain\n```\n")
        self.assert_exit(result, 1)

    def test_r06_numeric_leading_math_is_distinct_from_currency(self):
        for math in ("$1-2$", "$0.5 x$", "$1-2$倍"):
            with self.subTest(math=math):
                line = f"Numeric expression: {math}.\n"
                result = self.validate(FIRST_TIME + line, "--format", "json")
                self.assert_no_issues(result, self.input_path)
                self.assert_issue(line, "R06", "--mode", "chat")

    def test_r06_currency_before_latex_and_grouped_inline_math(self):
        for line in (
            r"Training costs $5 and uses $\alpha = 0.1$.",
            r"Cost is $10–$20 and uses $\alpha = 0.1$.",
            "Budget is $5 and $(a+b)=c$.",
            r"费用为 $5，参数为$\alpha = 0.1$。",
            "Budget is $5 and $[a+b]=c$.",
            "Budget is $5 and ${a+b}=c$.",
        ):
            with self.subTest(line=line):
                result = self.validate(FIRST_TIME + line + "\n", "--format", "json")
                self.assert_no_issues(result, self.input_path)
                self.assert_issue(line + "\n", "R06", "--mode", "chat")
        self.assert_issue(FIRST_TIME + r"Budget is $5 and $\alpha" + "\n", "R06")
        document = FIRST_TIME + "Numeric: $1-2$(see above) and $x$.\n"
        result = self.validate(document, "--format", "json")
        self.assert_no_issues(result, self.input_path)

    def test_r06_multiline_inline_code_masks_an_isolated_display_delimiter(self):
        document = FIRST_TIME + "Literal code: ``start\n$$\np. 5 **$x$**\nend`` continues.\n"
        result = self.validate(document, "--format", "json")
        self.assert_no_issues(result, self.input_path)

    def test_r07_math_pipes_and_table_width(self):
        for row in ("| $P(y | x)$ | Example |", "| Cell |", "| Extra | Data | Cell |"):
            with self.subTest(row=row):
                case = f"\n| Name | Value |\n|---|---|\n{row}\n"
                self.assert_issue(FIRST_TIME + case, "R07")
        self.assert_issue(FIRST_TIME + "\n| Name | Value |\n|---|\n| A | B |\n", "R07")

    def test_r07_allows_unframed_table_with_literal_pipe_in_first_cell(self):
        table = "\nName | Value\n--- | ---\n`a|b` | Data\n"
        result = self.validate(FIRST_TIME + table, "--format", "json")
        self.assert_no_issues(result, self.input_path)

    def test_r08_emphasized_math_and_disallowed_markup(self):
        for case in (
            '<font color="#ff0000">$x_t$</font>',
            "**$x_t$**",
            "__$x_t$__",
            "*$x_t$*",
            "_$x_t$_",
            "==$x_t$==",
            "<strong>$x_t$</strong>",
            "<b>$x_t$</b>",
            "<em>$x_t$</em>",
            "<i>$x_t$</i>",
            "<mark>$x_t$</mark>",
            '<font color="#ff0000">\n$$\nx_t\n$$\n</font>',
            '<strong>\n$$\nx_t\n$$\n</strong>',
            '<font color="#00ff00">Label</font>',
            '<font color="#ff0000">Unclosed',
            "Unopened</font>",
            "★ Highlight",
            "⭐ Highlight",
            "☆ Highlight",
            "> [!NOTE] Callout",
        ):
            with self.subTest(case=case):
                self.assert_issue(FIRST_TIME + case + "\n", "R08")

    def test_r08_cjk_emphasized_labels_can_touch_math(self):
        for line in (
            "**注意：**$x_t$满足**条件：**$y_t$。",
            "**模型（Base）**$d_k=64$且**模型（Big）**$d_k=64$。",
            "*注意：*$x_t$满足**条件：**$y_t$。",
            "**说明：*注意***$x_t$。",
            "**前缀 *附注** $x_t$ *补充*。",
        ):
            with self.subTest(line=line):
                result = self.validate(FIRST_TIME + line + "\n", "--format", "json")
                self.assert_no_issues(result, self.input_path)

    def test_r08_flags_the_math_inside_emphasis_only(self):
        for line, math in (
            ("**$x_t$**", "$x_t$"),
            ("*$x_t$*", "$x_t$"),
            ("**注意：$x_t$ 很关键**", "$x_t$"),
            ("**a** $x_t$ **b $y_t$ c**", "$y_t$"),
            ("**注意：**$x_t$满足**条件：$y_t$。**", "$y_t$"),
            ("**说明：*$x_t$***", "$x_t$"),
            ("**a *b $x_t$**", "$x_t$"),
        ):
            with self.subTest(line=line):
                result = self.validate(FIRST_TIME + line + "\n", "--format", "json")
                self.assert_exit(result, 1)
                summary = json.loads(result.stdout)
                self.assertEqual(summary["error_count"], 1)
                self.assertEqual(
                    [(issue["rule_id"], issue["line"], issue["col"]) for issue in summary["issues"]],
                    [("R08", len(FIRST_TIME.splitlines()) + 1, line.index(math) + 1)],
                )

    def test_r09_compact_spacing_and_table_boundaries(self):
        cases = (
            FIRST_TIME.replace("## 1.Abstract\n", "## 1.Abstract\n\n"),
            FIRST_TIME + "\n\nAnother paragraph.\n",
            FIRST_TIME + "\nAnother paragraph.\n",
            FIRST_TIME + "## 2.Method\nMethod text.\n",
            FIRST_TIME + "#### Fig1:\nDetails.\n\n#### Table1:\nMore details.\n",
            FIRST_TIME + '<a id="fig1"></a>\n\n#### Fig1:\nDetails.\n',
            FIRST_TIME + "| A | B |\n|---|---|\n| C | D |\n",
            FIRST_TIME + "\n| A | B |\n|---|---|\n| C | D |\nText.\n",
            FIRST_TIME + "\n| A | B |\n|---|---|\n| C | D |\n\n#### Table1:\nDetails.\n",
        )
        for case in cases:
            with self.subTest(case=case):
                self.assert_issue(case, "R09")
        compact_table = (
            "\n# Second Time\n\n## 1.Figure & Table\n"
            '<a id="fig1"></a>\n#### Fig1:\nDetails.\n\n'
            "| A | B |\n|---|---|\n| C | D |\n#### Table1:\nMore details.\n"
        )
        result = self.validate(FIRST_TIME + compact_table, "--format", "json")
        self.assert_no_issues(result, self.input_path)

    def test_r10_page_locators_and_counts(self):
        for locator in (
            "第 12 页", "第2到4页", "共 10 页", "页码：7", "p. 2",
            "pp. 6–9", "page 4", "pages 5–7", "10 pages", "paper.pdf#page=2",
        ):
            with self.subTest(locator=locator):
                self.assert_issue(FIRST_TIME + locator + "\n", "R10")

    def test_r11_original_images_require_removal(self):
        for markup in (
            "![Paper figure](https://example.test/figure.png)",
            "![[capture.jpg]]",
            '<img src="https://example.test/figure.svg">',
        ):
            with self.subTest(markup=markup):
                self.assert_issue(FIRST_TIME + markup + "\n", "R11", "--allow-diagram-img")

    def test_r11_allows_explicit_local_diagram_fallback(self):
        document = FIRST_TIME + "![Self-drawn diagram](assets/process.svg)\n"
        self.assert_issue(document, "R11", severity="warning")
        result = self.validate(
            document,
            "--allow-diagram-img",
            "--format",
            "json",
        )
        self.assert_exit(result, 0)
        self.assertEqual(json.loads(result.stdout)["error_count"], 0)

    def test_r11_missing_review_labels_warn_during_draft_and_error_in_final(self):
        incomplete = COMPLETE.replace("- 适合谁读：The intended audience.\n", "")
        self.assert_issue(incomplete, "R11", severity="warning")
        self.assert_issue(incomplete, "R11", "--final")

    def test_r11_mermaid_requires_a_diagram_type_and_closed_fence(self):
        for code in (
            "```mermaid\nwrongtype\n    A --> B\n```\n",
            "```mermaid\n```\n",
            "````mermaid\ngraph TD\nA --> B\n```\n",
        ):
            with self.subTest(code=code):
                self.assert_issue(FIRST_TIME + code, "R11")

    def test_r11_mermaid_latex_math_delimiters_and_label_placement(self):
        valid = (
            "```mermaid\n"
            "%%{init: {'theme': 'neutral'}}%%\n"
            "flowchart TD\n"
            '    subgraph S["1. Offline"]\n'
            '        A["Operator $$\\mathcal{A}$$ → $$q_{\\mathcal{A},\\lambda}(t)$$"]\n'
            '        N{"$$i \\lt N$$ ?"}\n'
            '        C["MPA Conflict: $$|z_t^{\\mathrm{dc}} - z_t^{\\mathrm{pri}}|$$"]\n'
            '        A -- "Carry state" --> N\n'
            '        A -->|x| B["$$z_t$$"] -->|y| C\n'
            '        A -- Next --> D["$$B_t$$"] -- Done --> C\n'
            "    end\n```\n"
        )
        result = self.validate(FIRST_TIME + valid, "--format", "json")
        self.assert_exit(result, 0)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["error_count"], 0)
        self.assertEqual(payload["warning_count"], 0)

        single_dollar = '```mermaid\nflowchart TD\n    A["Latent $z_t$"] --> B["Out"]\n```\n'
        self.assert_issue(FIRST_TIME + single_dollar, "R11", severity="error")

        for placement in (
            '```mermaid\nflowchart TD\n    subgraph S["Step $$t_i$$"]\n        A["Node"]\n    end\n```\n',
            '```mermaid\nflowchart TD\n    A["In"] -- "$$z_t$$" --> B["Out"]\n```\n',
            '```mermaid\nflowchart TD\n    A["In"] -- $$z_t$$ --> B["Out"]\n```\n',
            '```mermaid\nflowchart TD\n    A["In"] -. "$$z_t$$" .-> B["Out"]\n```\n',
            '```mermaid\nflowchart TD\n    A["In"] -. $$z_t$$ .-> B["Out"]\n```\n',
            '```mermaid\nflowchart TD\n    A["In"] == "$$z_t$$" ==> B["Out"]\n```\n',
            '```mermaid\nflowchart TD\n    A["In"] -->|$$z_t$$| B["Out"]\n```\n',
            '```mermaid\nflowchart TD\n    A["In"] -.->|$$z_t$$| B["Out"]\n```\n',
        ):
            with self.subTest(placement=placement):
                self.assert_issue(FIRST_TIME + placement, "R11", severity="warning")

    def test_chat_mode_allows_chat_math_and_literal_currency(self):
        chat = r"""The inline value is \(x_t + y_t\). Prices are $5 and $10–$20.
\[
x_t = \mathbf{a}_t + b_t
\]
Literal code: ``$x$ <font color="#ff0000">text</font>``.
"""
        result = self.validate(chat, "--mode", "chat", "--format", "json")
        self.assert_no_issues(result, self.input_path, mode="chat")

    def test_chat_mode_rejects_file_math_and_red_highlighting(self):
        cases = (
            ("File math: $x_t$.\n", "R06"),
            ("$$\nx_t\n$$\n", "R06"),
            (r"Display math: \[x_t\]." + "\n", "R06"),
            (r"Unclosed \(x_t" + "\n", "R06"),
            (r"\[" + "\nx_t\n", "R06"),
        )
        for chat, rule in cases:
            with self.subTest(chat=chat):
                self.assert_issue(chat, rule, "--mode", "chat")
        red = self.validate('<font color="#ff0000">Highlight</font>\n', "--mode", "chat")
        self.assert_exit(red, 1)

    def test_fix_preserves_formula_contents_code_currency_and_crlf(self):
        display_body = "  x_t   +  y_t\n\n\n  + z_t\n"
        code = (
            "~~~~text  \n"
            "  \\(leave_this\\) $100  \n"
            "\\[\n\n\n\\]\n"
            "~~~~  \n"
        )
        inline_code = r"`` \(literal\) \[literal\] $100 ``"
        document = (
            FIRST_TIME.replace("# A Paper Title\n\n", "# A Paper Title\n\n\n")
            + "Inline \\(x_t   + y_t\\). " + inline_code + " Price $100.\t\n"
            + "\\[\n" + display_body + "\\]\n"
            + code
        )
        expected = (
            FIRST_TIME
            + "Inline $x_t   + y_t$. " + inline_code + " Price $100.\n"
            + "$$\n" + display_body + "$$\n"
            + code
        ).replace("\n", "\r\n").encode("utf-8")
        self.input_path.write_bytes(codecs.BOM_UTF8 + document.replace("\n", "\r\n").encode("utf-8"))

        first = self.run_validator(self.input_path, "--fix", "--format", "json")
        self.assert_no_issues(first, self.input_path)
        self.assertEqual(self.input_path.read_bytes(), expected)

        second = self.run_validator(self.input_path, "--fix", "--format", "json")
        self.assert_no_issues(second, self.input_path)
        self.assertEqual(self.input_path.read_bytes(), expected)

    def test_fix_reports_remaining_errors(self):
        result = self.validate(FIRST_TIME + r"\(x\) on p. 5." + "\n", "--fix")
        self.assert_exit(result, 1)
        self.assertIn("[R10] error:", result.stdout)
        self.assertNotIn("[R06]", result.stdout)
        self.assertEqual(self.input_path.read_bytes(), (FIRST_TIME + "$x$ on p. 5.\n").encode("utf-8"))

    def test_fix_converts_latex_math_after_currency_and_is_idempotent(self):
        document = FIRST_TIME + r"Cost is $5 and \(\alpha = 0.1\)." + "\n"
        expected = (FIRST_TIME + r"Cost is $5 and $\alpha = 0.1$." + "\n").encode("utf-8")

        result = self.validate(document, "--fix", "--format", "json")
        self.assert_no_issues(result, self.input_path)
        self.assertEqual(self.input_path.read_bytes(), expected)

        result = self.run_validator(self.input_path, "--fix", "--format", "json")
        self.assert_no_issues(result, self.input_path)
        self.assertEqual(self.input_path.read_bytes(), expected)

    def test_fix_preserves_mixed_newlines_in_protected_blocks(self):
        protected = (
            b"~~~text\r\nLiteral \\(x\\)  \r\n\r\n\r\n~~~\r\n"
            b"$$\r\n  x_t  \r\n\r\n\r\n  + y_t\r\n$$\r\n"
        )
        prefix = FIRST_TIME.encode("utf-8")
        self.input_path.write_bytes(prefix + b"Inline \\(x\\).\t\n" + protected + b"End.\n")

        result = self.run_validator(self.input_path, "--fix", "--format", "json")
        self.assert_no_issues(result, self.input_path)
        self.assertEqual(self.input_path.read_bytes(), prefix + b"Inline $x$.\n" + protected + b"End.\n")

    def test_fix_leaves_unpaired_and_inline_display_delimiters(self):
        for line in (r"Unclosed \(x", r"Inline display \[x\].", r"\[" + "\nx"):
            with self.subTest(line=line):
                document = FIRST_TIME + line + "\n"
                self.assert_issue(document, "R06", "--fix")
                self.assertEqual(self.input_path.read_bytes(), document.encode("utf-8"))

    def test_state_argument_accepts_readable_json(self):
        self.write_state()
        self.assert_no_issues(self.validate_with_state(FIRST_TIME), self.input_path)

    def test_r12_checks_completed_headings_and_anchors(self):
        self.write_state(
            choices={"figures_tables": "yes"},
            inventory={
                "algorithms": [
                    {"id": "Algorithm1", "anchor": "algorithm1", "scope": "body", "status": "done"},
                ],
                "figures_tables": [
                    {"id": "Fig1", "anchor": "fig1", "scope": "body", "status": "done"},
                    {"id": "Table1", "scope": "body", "status": "done"},
                    {"id": "FigA1", "anchor": "fig1-appendix", "scope": "appendix", "status": "done"},
                ],
            },
        )
        result = self.validate_with_state(COMPLETE, "--final")
        self.assert_no_issues(result, self.input_path)

    def test_r12_reports_missing_invalid_or_incomplete_state(self):
        self.assert_issue(FIRST_TIME, "R12", "--state", str(self.state_path))
        for payload in (
            "{broken",
            "[]",
            "{}",
            '{"schema_version": 1, "reading_md_path": false, "inventory": {}}',
            '{"schema_version": 1, "reading_md_path": "reading.md", "inventory": []}',
        ):
            with self.subTest(payload=payload):
                self.state_path.write_text(payload, encoding="utf-8")
                result = self.validate_with_state(FIRST_TIME)
                self.assert_exit(result, 1)
                self.assertEqual(
                    [(issue["rule_id"], issue["severity"]) for issue in json.loads(result.stdout)["issues"]],
                    [("R12", "error")],
                )

    def test_r12_rejects_reading_path_drift(self):
        other_note = self.directory / "other.md"
        other_note.write_text(FIRST_TIME, encoding="utf-8")
        self.write_state(reading_md_path=str(other_note.resolve()))
        self.assert_issue(FIRST_TIME, "R12", "--state", str(self.state_path))

    def test_r12_fix_requires_a_valid_sidecar_for_the_current_path(self):
        original = FIRST_TIME + r"Inline \(x\)." + "\n"
        self.write_state(reading_md_path=str(self.directory / "other.md"))
        for state_path in (self.state_path, self.directory / "missing.json"):
            with self.subTest(state_path=state_path):
                self.assert_issue(original, "R12", "--state", str(state_path), "--fix")
                self.assertEqual(self.input_path.read_text(encoding="utf-8"), original)

        self.write_state()
        result = self.validate_with_state(original, "--fix")
        self.assert_no_issues(result, self.input_path)
        self.assertEqual(self.input_path.read_text(encoding="utf-8"), FIRST_TIME + "Inline $x$.\n")

    def test_r12_requires_visible_items_outside_code_and_math(self):
        fake_item = '<a id="algorithm7"></a>\n#### Algorithm7:\n'
        document = FIRST_TIME + f"~~~markdown\n{fake_item}~~~\n$$\n{fake_item}$$\n"
        self.write_state(inventory={
            "algorithms": [
                {"id": "Algorithm7", "anchor": "algorithm7", "scope": "body", "status": "done"},
            ],
        })
        self.assert_issue(document, "R12", "--state", str(self.state_path))
        result = self.validate_with_state(document)
        self.assert_exit(result, 1)
        issues = json.loads(result.stdout)["issues"]
        self.assertTrue(all(issue["rule_id"] == "R12" for issue in issues))
        self.assertTrue(any("Algorithm7" in issue["message"] for issue in issues))
        self.assertTrue(any("algorithm7" in issue["message"] for issue in issues))

    def test_r12_checks_explicit_anchor_and_appendix_items_independently(self):
        self.write_state(
            choices={"figures_tables": "no"},
            inventory={
                "figures_tables": [
                    {"id": "Fig1", "scope": "body", "status": "done"},
                    {"id": "TableA1", "anchor": "tablea1", "scope": "appendix", "status": "done"},
                ],
            },
        )
        document = FIRST_TIME + "#### TableA1:\nAppendix table details.\n"
        result = self.validate_with_state(document)
        self.assert_exit(result, 1)
        issues = json.loads(result.stdout)["issues"]
        self.assertEqual([issue["rule_id"] for issue in issues], ["R12"])
        self.assertIn("tablea1", issues[0]["message"])
        document = document.replace("#### TableA1:", '<a id="tablea1"></a>\n#### TableA1:')
        self.assert_no_issues(self.validate_with_state(document), self.input_path)

    def test_r12_final_checks_pending_required_items_and_questions(self):
        question = "What is the experiment boundary?"
        self.write_state(
            choices={"figures_tables": "yes", "formulas": "yes"},
            pending_questions=[question],
            inventory={
                "sections": [{"id": "method", "scope": "body_non_exp", "status": "pending"}],
                "algorithms": [{"id": "Algorithm7", "scope": "body", "status": "pending"}],
                "figures_tables": [{"id": "Fig7", "scope": "body", "status": "pending"}],
                "formulas": [{"id": "Eq7", "scope": "body", "status": "pending"}],
            },
        )
        self.assert_no_issues(self.validate_with_state(COMPLETE), self.input_path)
        result = self.validate_with_state(COMPLETE, "--final")
        self.assert_exit(result, 1)
        summary = json.loads(result.stdout)
        self.assertFalse(summary["ok"])
        self.assertTrue(all(issue["rule_id"] == "R12" for issue in summary["issues"]))
        self.assertEqual(summary["error_count"], 5)
        messages = "\n".join(issue["message"] for issue in summary["issues"])
        for label in ("method", "Algorithm7", "Fig7", "Eq7", question):
            with self.subTest(label=label):
                self.assertIn(label, messages)

    def test_r12_final_reports_missing_items_as_warnings(self):
        self.write_state(inventory={
            "algorithms": [{"id": "Algorithm7", "scope": "body", "status": "missing"}],
            "sections": [{"id": "appendix", "scope": "appendix", "status": "missing"}],
        })
        result = self.validate_with_state(COMPLETE, "--final")
        self.assert_exit(result, 0)
        summary = json.loads(result.stdout)
        self.assertTrue(summary["ok"])
        self.assertEqual(summary["error_count"], 0)
        self.assertGreater(summary["warning_count"], 0)
        self.assertTrue(all(
            (issue["rule_id"], issue["severity"]) == ("R12", "warning")
            for issue in summary["issues"]
        ))

    def test_r12_allows_union_of_state_and_cli_skipped_groups(self):
        self.write_state(skipped_groups=["Second Time"])
        result = self.validate_with_state(FIRST_TIME, "--final", "--allow-skipped", "Overall Review")
        self.assert_no_issues(result, self.input_path)
        self.write_state(skipped_groups=["Unrecognized"])
        self.assert_issue(
            FIRST_TIME, "R12", "--state", str(self.state_path),
            "--final", "--allow-skipped", "Second Time,Overall Review",
        )

    def test_r12_chat_mode_does_not_check_markdown_entities(self):
        self.write_state(inventory={
            "algorithms": [
                {"id": "Algorithm7", "anchor": "algorithm7", "scope": "body", "status": "done"},
            ],
        })
        result = self.validate_with_state(r"Inline \(x\).", "--mode", "chat")
        self.assert_no_issues(result, self.input_path, mode="chat")

    def test_cli_returns_usage_error_for_missing_file_or_invalid_option(self):
        self.assert_exit(self.run_validator(self.input_path), 2)
        self.assert_exit(self.validate(FIRST_TIME, "--allow-skipped", "Unknown"), 2)
        self.assert_exit(self.validate(FIRST_TIME, "--mode", "unknown"), 2)

    def test_repository_example_passes_final_with_zero_issues(self):
        result = self.run_validator(EXAMPLE, "--final", "--format", "json")
        self.assert_no_issues(result, EXAMPLE)


if __name__ == "__main__":
    unittest.main()
