import codecs
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "skills/staged-paper-reading/scripts/reading_state.py"
NOTE = """# A Paper

# Second Time

## 1.Method
Details.
<a id="fig1"></a>
#### <font color="#ff0000">Fig1:</font>
Figure description.
<a id="algorithm1"></a>
#### Algorithm1:
Algorithm description.
"""


class ReadingStateTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name).resolve()
        self.note_path = self.directory / "论文笔记.md"
        self.state_path = self.directory / ".staged-reading-state" / "论文笔记.json"

    def run_cli(self, *args, expected=0):
        result = subprocess.run(
            [sys.executable, "-X", "utf8", str(SCRIPT), *map(str, args)],
            cwd=REPO_ROOT,
            capture_output=True,
            encoding="utf-8",
            timeout=10,
            check=False,
        )
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result

    def init_state(self, *args, expected=0):
        result = self.run_cli(
            "init", "--reading-md", self.note_path, "--title", "论文",
            *args, "--format", "json", expected=expected,
        )
        return json.loads(result.stdout) if expected == 0 else result

    def update(self, *args, expected=0):
        result = self.run_cli("update", "--state", self.state_path, *args, "--format", "json", expected=expected)
        return json.loads(result.stdout) if expected == 0 else result

    def upsert(self, category, item_id, *args, expected=0):
        result = self.run_cli(
            "upsert-item", "--reading-md", self.note_path, "--category", category, "--id", item_id,
            *args, "--format", "json", expected=expected,
        )
        return json.loads(result.stdout) if expected == 0 else result

    def coverage(self, *args, expected=0):
        result = self.run_cli(
            "check-coverage", "--state", self.state_path, *args, "--format", "json", expected=expected,
        )
        return json.loads(result.stdout) if expected in (0, 1) else result

    def test_init_defaults_and_rejects_overwriting_progress(self):
        self.note_path.write_text(NOTE, encoding="utf-8")
        state = self.init_state()
        self.assertEqual(json.loads(self.state_path.read_text(encoding="utf-8")), state)
        self.assertEqual(
            state["paper"],
            {"title": "论文", "version": "", "source_type": "pdf", "source_ref": ""},
        )
        self.assertEqual(state["reading_md_path"], str(self.note_path))
        self.assertEqual(state["schema_version"], 1)
        self.assertIs(state["initialized"], True)
        self.assertEqual(state["mode"], "standard")
        self.assertEqual(state["stage"], "prepare")
        self.assertEqual(state["choices"], {"figures_tables": "pending", "formulas": "pending", "remaining": "pending"})
        self.assertEqual(state["skipped_groups"], [])
        self.assertEqual(state["pending_questions"], [])
        self.assertEqual(state["notation"], {"status": "pending", "count": 0})
        self.assertEqual(state["inventory"], {"sections": [], "figures_tables": [], "formulas": [], "algorithms": []})

        progressed = self.update("--stage", "second_time", "--version", "v2")
        rejected = self.init_state(expected=2)
        self.assertIn("--force", rejected.stderr)
        self.assertEqual(json.loads(self.state_path.read_text(encoding="utf-8")), progressed)
        replaced = self.init_state("--force", "--version", "v3", "--stage", "first_time")
        self.assertEqual(replaced["stage"], "first_time")
        self.assertEqual(replaced["paper"]["version"], "v3")
        self.assertEqual(self.note_path.read_text(encoding="utf-8"), NOTE)

    def test_init_uses_explicit_path_and_cannot_replace_note(self):
        override = self.directory / "custom" / "state.json"
        result = self.init_state(
            "--state", override, "--source-type", "arxiv_tex",
            "--source-ref", "1706.03762v7", "--version", "v7",
        )
        self.assertFalse(self.state_path.exists())
        self.assertEqual(json.loads(override.read_text(encoding="utf-8")), result)
        self.assertEqual(result["paper"]["source_ref"], "1706.03762v7")
        self.note_path.write_text(NOTE, encoding="utf-8")
        rejection = self.init_state("--state", self.note_path, "--force", expected=2)
        self.assertIn("separate", rejection.stderr)
        self.assertEqual(self.note_path.read_text(encoding="utf-8"), NOTE)

    def test_show_outputs_complete_json_and_compact_summary(self):
        initial = self.init_state("--version", "v7")
        self.state_path.write_bytes(codecs.BOM_UTF8 + json.dumps(initial).encode("utf-8"))
        saved = self.run_cli("show", "--reading-md", self.note_path, "--format", "json")
        self.assertEqual(json.loads(saved.stdout), initial)
        self.upsert("sections", "Methods", "--status", "done")
        self.update("--choice-figures", "yes", "--choice-formulas", "no", "--add-pending", "Which appendix?")
        shown = self.run_cli("show", "--state", self.state_path).stdout
        for expected in (
            str(self.note_path), "v7", "prepare", "figures_tables=yes", "formulas=no", "Which appendix?",
            "sections: done=1, pending=0, missing=0, total=1",
            "figures_tables: done=0, pending=0, missing=0, total=0",
            "formulas: done=0, pending=0, missing=0, total=0",
            "algorithms: done=0, pending=0, missing=0, total=0",
        ):
            self.assertIn(expected, shown)

    def test_update_all_choices_and_progress(self):
        initial = self.init_state()
        output = self.update(
            "--stage", "qa", "--version", "v5", "--source-type", "text", "--source-ref", "user excerpt",
            "--mode", "full_auto", "--choice-figures", "not_applicable", "--choice-formulas", "yes",
            "--choice-remaining", "no", "--notation-status", "done", "--notation-count", 12,
            "--add-skipped", "Second Time", "--add-skipped", "First Time", "--add-skipped", "Second Time",
            "--add-pending", "Question A", "--add-pending", "Question B",
        )
        self.assertEqual(output["stage"], "qa")
        self.assertEqual(output["mode"], "full_auto")
        self.assertEqual(
            output["paper"], {"title": "论文", "version": "v5", "source_type": "text", "source_ref": "user excerpt"},
        )
        self.assertEqual(output["choices"], {"figures_tables": "not_applicable", "formulas": "yes", "remaining": "no"})
        self.assertEqual(output["notation"], {"status": "done", "count": 12})
        self.assertEqual(output["skipped_groups"], ["Second Time", "First Time"])
        self.assertEqual(output["pending_questions"], ["Question A", "Question B"])
        self.assertGreater(output["updated_at"], initial["updated_at"])
        self.assertTrue(output["updated_at"].endswith("Z"))
        timestamp = datetime.fromisoformat(output["updated_at"].removesuffix("Z") + "+00:00")
        self.assertEqual(timestamp.tzinfo, timezone.utc)

        output = self.update("--remove-skipped", "Second Time", "--remove-pending", "Question A")
        self.assertEqual(output["skipped_groups"], ["First Time"])
        self.assertEqual(output["pending_questions"], ["Question B"])
        output = self.update("--clear-pending")
        self.assertEqual(output["pending_questions"], [])

    def test_invalid_update_values_leave_state_unchanged(self):
        self.init_state()
        previous = self.state_path.read_bytes()
        for option, value in (
            ("--stage", "next"), ("--mode", "custom"), ("--source-type", "video"), ("--notation-count", "-1"),
            ("--choice-figures", "maybe"), ("--choice-formulas", "maybe"), ("--choice-remaining", "not_applicable"),
            ("--notation-status", "complete"), ("--add-skipped", "Introduction"),
        ):
            with self.subTest(option=option):
                self.update(option, value, expected=2)
                self.assertEqual(self.state_path.read_bytes(), previous)

    def test_upsert_uses_category_defaults_and_merges_exact_ids(self):
        self.init_state()
        self.upsert("sections", "S1", "--title", "Main text")
        self.upsert("figures_tables", "Fig1", "--subfigures", "a, b")
        self.upsert("formulas", "Eq1", "--location", "Methods", "--kind", "definition")
        self.upsert("algorithms", "Algorithm1", "--section", "Training")
        self.upsert("sections", "s1", "--title", "Separate case")
        output = self.upsert("sections", "S1", "--status", "done")
        self.assertEqual(
            output["inventory"],
            {
                "sections": [
                    {"id": "S1", "title": "Main text", "scope": "body_non_exp", "status": "done"},
                    {"id": "s1", "title": "Separate case", "scope": "body_non_exp", "status": "pending"},
                ],
                "figures_tables": [
                    {"id": "Fig1", "anchor": "fig1", "scope": "body", "status": "pending", "subfigures": ["a", "b"]},
                ],
                "formulas": [
                    {"id": "Eq1", "location": "Methods", "kind": "definition", "scope": "body", "status": "pending"},
                ],
                "algorithms": [
                    {"id": "Algorithm1", "section": "Training", "anchor": "algorithm1", "scope": "body", "status": "pending"},
                ],
            },
        )
        output = self.upsert("figures_tables", "Fig1", "--anchor", "fig1-appendix", "--scope", "appendix")
        updated = output["inventory"]["figures_tables"][0]
        self.assertEqual(updated["anchor"], "fig1-appendix")
        self.assertEqual(updated["scope"], "appendix")
        self.assertEqual(updated["subfigures"], ["a", "b"])

    def test_invalid_item_values_leave_state_unchanged(self):
        self.init_state()
        previous = self.state_path.read_bytes()
        for category, option, value in (
            ("sections", "--scope", "body"), ("algorithms", "--status", "skipped"),
            ("formulas", "--kind", "assumed"), ("figures_tables", "--status", "unknown"),
            ("formulas", "--title", "Unused"), ("algorithms", "--scope", "experiment"),
        ):
            with self.subTest(category=category, option=option):
                self.upsert(category, "ID1", option, value, expected=2)
                self.assertEqual(self.state_path.read_bytes(), previous)

    def test_coverage_passes_with_required_items_and_skips_unselected_scopes(self):
        self.note_path.write_text(NOTE, encoding="utf-8")
        self.init_state("--stage", "completed")
        self.update("--choice-figures", "yes", "--choice-formulas", "yes")
        for category, item in (
            ("sections", "Methods"), ("figures_tables", "Fig1"), ("formulas", "Eq1"), ("algorithms", "Algorithm1"),
        ):
            self.upsert(category, item, "--status", "done")
        self.upsert("sections", "Results", "--scope", "experiment")
        self.upsert("figures_tables", "FigA1", "--scope", "appendix")

        summary = self.coverage("--final")
        self.assertIs(summary["ok"], True)
        self.assertEqual(summary["errors"], [])
        self.assertEqual(summary["warnings"], [])
        self.assertEqual(summary["summary"]["algorithms"], {"done": 1, "pending": 0, "missing": 0, "total": 1})
        self.assertEqual(summary["summary"]["sections"], {"done": 1, "pending": 1, "missing": 0, "total": 2})
        default_lookup = self.run_cli("check-coverage", "--reading-md", self.note_path, "--final")
        self.assertIn("0 error(s), 0 warning(s)", default_lookup.stdout)

    def test_coverage_reports_pending_sections_algorithms_and_chosen_items(self):
        self.note_path.write_text(NOTE, encoding="utf-8")
        self.init_state("--stage", "second_time")
        self.update("--choice-figures", "yes", "--choice-formulas", "yes")
        required_items = (
            ("sections", "Methods"), ("figures_tables", "Fig1"), ("formulas", "Eq1"), ("algorithms", "Algorithm1"),
        )
        for category, item in required_items:
            self.upsert(category, item)
        summary = self.coverage(expected=1)
        self.assertIs(summary["ok"], False)
        self.assertEqual(len(summary["errors"]), len(required_items))
        for _, item in required_items:
            self.assertTrue(any(item in error for error in summary["errors"]), summary["errors"])
        self.update("--choice-figures", "no", "--choice-formulas", "not_applicable")
        summary = self.coverage("--final", expected=1)
        self.assertEqual(len(summary["errors"]), 2)
        self.assertNotIn("Fig1", "\n".join(summary["errors"]))
        self.assertNotIn("Eq1", "\n".join(summary["errors"]))

    def test_coverage_requires_done_titles_and_anchors_outside_fences(self):
        self.note_path.write_text(NOTE + '~~~text\n<a id="fig2"></a>\n#### Fig2:\n~~~\n', encoding="utf-8")
        self.init_state()
        self.upsert("figures_tables", "Fig2", "--status", "done")
        self.upsert("algorithms", "Algorithm1", "--status", "done", "--anchor", "old-anchor")
        result = self.coverage(expected=1)
        self.assertEqual(len(result["errors"]), 3)
        self.assertTrue(any("heading" in message and "Fig2" in message for message in result["errors"]))
        self.assertTrue(any("anchor" in message and "fig2" in message for message in result["errors"]))
        self.assertTrue(any("anchor" in message and "old-anchor" in message for message in result["errors"]))

    def test_coverage_missing_source_is_warning_and_pending_question_escalates(self):
        self.note_path.write_text(NOTE, encoding="utf-8")
        self.init_state()
        self.upsert("algorithms", "Algorithm2", "--status", "missing")
        self.update("--add-pending", "Confirm scope")
        result = self.coverage()
        self.assertIs(result["ok"], True)
        self.assertEqual(result["errors"], [])
        self.assertEqual(len(result["warnings"]), 2)
        self.assertIn("Algorithm2", result["warnings"][0])
        self.assertIn("Confirm scope", result["warnings"][1])
        result = self.coverage("--final", expected=1)
        self.assertEqual(len(result["warnings"]), 1)
        self.assertEqual(len(result["errors"]), 1)
        self.assertIn("Confirm scope", result["errors"][0])

    def test_coverage_checks_note_path_and_distinguishes_missing_from_unreadable(self):
        self.init_state()
        result = self.coverage(expected=1)
        self.assertIn("does not exist", result["errors"][0])
        self.note_path.mkdir()
        self.coverage(expected=2)
        self.note_path.rmdir()
        self.note_path.write_text(NOTE, encoding="utf-8")
        alternate = self.directory / "alternate.md"
        alternate.write_text(NOTE, encoding="utf-8")
        result = self.coverage("--reading-md", alternate, expected=1)
        self.assertIn("does not match", result["errors"][0])
        self.state_path.write_text("{invalid", encoding="utf-8")
        self.coverage(expected=2)

    def test_concurrent_init_rejects_replacement_and_updates_serialize(self):
        def concurrent_init(title):
            return subprocess.run(
                [sys.executable, str(SCRIPT), "init", "--reading-md", str(self.note_path), "--title", title],
                cwd=REPO_ROOT, capture_output=True, encoding="utf-8", timeout=10, check=False,
            ).returncode

        with ThreadPoolExecutor(max_workers=2) as pool:
            codes = list(pool.map(concurrent_init, ("First", "Second")))
        self.assertEqual(sorted(codes), [0, 2])

        with ThreadPoolExecutor(max_workers=3) as pool:
            list(pool.map(lambda question: self.update("--add-pending", question), ("One", "Two", "Three")))
        result = self.run_cli("show", "--state", self.state_path, "--format", "json")
        self.assertCountEqual(json.loads(result.stdout)["pending_questions"], ["One", "Two", "Three"])


if __name__ == "__main__":
    unittest.main()
