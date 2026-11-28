import json
import runpy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "evals/fixtures"
CHECKS = [
    "skill_structure_and_ssot",
    "examples_and_template",
    "eval_cases_schema",
    "valid_fixtures",
    "invalid_fixtures",
]


class EvalHarnessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.result = subprocess.run(
            [sys.executable, "-X", "utf8", "evals/run_eval_checks.py", "--skip-unittest", "--format", "json"],
            cwd=ROOT, capture_output=True, encoding="utf-8",
        )

    def test_skip_unittest_passes_five_offline_checks(self) -> None:
        self.assertEqual(self.result.returncode, 0, self.result.stdout + self.result.stderr)
        report = json.loads(self.result.stdout)
        self.assertIs(report["ok"], True)
        self.assertEqual([check["name"] for check in report["checks"]], CHECKS)
        for check in report["checks"]:
            self.assertIs(check["ok"], True, check)

    def test_ddpm_example_is_validated_without_issues(self) -> None:
        report = json.loads(self.result.stdout)
        examples = next(check for check in report["checks"] if check["name"] == "examples_and_template")
        self.assertIs(examples["ok"], True, examples)
        entries = {entry["path"]: entry for entry in examples["details"]["files"]}
        example = "examples/algorithm-snippet.md"
        self.assertIn(example, entries)
        self.assertEqual(entries[example]["error_count"], 0)
        self.assertEqual(entries[example]["warning_count"], 0)

    def test_state_templates_do_not_embed_machine_paths(self) -> None:
        templates = sorted(FIXTURES.rglob("*.state.json"))
        self.assertTrue(templates)
        for template in templates:
            with self.subTest(template=template.relative_to(FIXTURES).as_posix()):
                state = json.loads(template.read_text(encoding="utf-8"))
                self.assertEqual(state["reading_md_path"], "{{READING_MD_PATH}}")
                self.assertNotRegex(json.dumps(state), r"(?i)(?<![a-z0-9+.-])[a-z]:[/\\]|/(?:home|users)/")

    def test_local_links_resolve_markdown_fragments_and_reference_targets(self) -> None:
        check_links = runpy.run_path(str(ROOT / "evals/run_eval_checks.py"))["local_links"]
        with tempfile.TemporaryDirectory() as temporary:
            source = Path(temporary) / "source.md"
            (source.parent / "target.md").write_text(
                '# 文件生命周期\n\n## Quick `Mode`\n\n## Quick `Mode`\n\n<a id="custom"></a>\n',
                encoding="utf-8",
            )
            text = (
                '# Current heading\n\n[Local](#current-heading) and [Section](target.md#文件生命周期)\n'
                '[Repeated](target.md#quick-mode-1) and [Explicit ID][target]\n\n'
                '[target]: target.md#custom\n\n'
                '`[Inline example](#placeholder)`\n\n```markdown\n[Fenced example](#placeholder)\n```\n'
            )
            self.assertEqual(check_links(source, text), {"target.md"})
            for broken, message in (
                ("[Missing](target.md#fixture-missing-anchor)", "broken link"),
                ("[Missing](#fixture-missing-anchor)", "broken link"),
                ("[missing]: missing.md", "broken link"),
                (r"[Missing](missing\(name\).md)", "backslash in link"),
            ):
                with self.subTest(broken=broken), self.assertRaisesRegex(ValueError, message):
                    check_links(source, f"{text}\n{broken}\n")


if __name__ == "__main__":
    unittest.main()
