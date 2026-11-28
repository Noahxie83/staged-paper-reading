import contextlib
import gzip
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest import mock


REPO_ROOT = Path(__file__).resolve().parents[1]
FETCHER = REPO_ROOT / "skills/staged-paper-reading/scripts/fetch_arxiv_source.py"
SPEC = importlib.util.spec_from_file_location("fetch_arxiv_source", FETCHER)
fetcher = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(fetcher)

MAIN_TEX = b"\\documentclass{article}\n\\begin{document}\nExample.\n\\end{document}\n"
EXAMPLE_URL = "https://arxiv.org/e-print/1706.03762v7"


def source_archive(
    *entries: tuple[str, bytes | None | tarfile.TarInfo],
    mode: str = "w:gz",
) -> bytes:
    output = io.BytesIO()
    with tarfile.open(fileobj=output, mode=mode) as archive:
        for name, content in entries:
            member = tarfile.TarInfo(name)
            if isinstance(content, tarfile.TarInfo):
                archive.addfile(content)
            elif content is None:
                member.type = tarfile.DIRTYPE
                archive.addfile(member)
            else:
                member.size = len(content)
                archive.addfile(member, io.BytesIO(content))
    return output.getvalue()


class FetchArxivSourceTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.workspace = Path(directory.name)
        self.out_dir = self.workspace / "source"

    def run_fetcher(self, *args: str):
        return subprocess.run(
            [sys.executable, "-X", "utf8", str(FETCHER), *args],
            cwd=self.workspace,
            capture_output=True,
            encoding="utf-8",
            timeout=10,
            check=False,
        )

    def test_parses_modern_and_legacy_identifiers(self):
        inputs = (
            ("1706.03762", ("1706.03762", False)),
            ("2305.12345v2", ("2305.12345v2", True)),
            ("arXiv:0706.0001v2", ("0706.0001v2", True)),
            ("cs/0112017v1", ("cs/0112017v1", True)),
            ("hep-th/9901001", ("hep-th/9901001", False)),
            ("math.GT/0309136v3", ("math.GT/0309136v3", True)),
        )
        for value, expected in inputs:
            with self.subTest(value=value):
                self.assertEqual(fetcher.parse_arxiv_id(value), expected)

    def test_parses_arxiv_links_and_preserves_version(self):
        inputs = (
            ("https://arxiv.org/abs/1706.03762v7", ("1706.03762v7", True)),
            ("https://arxiv.org/pdf/1706.03762.pdf#page=4", ("1706.03762", False)),
            ("https://arxiv.org/pdf/2305.12345v2", ("2305.12345v2", True)),
            ("https://export.arxiv.org/e-print/cs/0112017v1", ("cs/0112017v1", True)),
            ("https://arxiv.org/src/hep-th%2F9901001", ("hep-th/9901001", False)),
        )
        for value, expected in inputs:
            with self.subTest(value=value):
                self.assertEqual(fetcher.parse_arxiv_id(value), expected)

    def test_rejects_malformed_ids_and_foreign_urls(self):
        for value in (
            "2305.12345v0",
            "2313.12345v2",
            "2305.1234",
            "0706.00001",
            "cs/0112000",
            "https://example.org/abs/1706.03762",
            "https://arxiv.org.example/abs/1706.03762v7",
            "https://arxiv.org/abs/1706.03762v7/extra",
        ):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    fetcher.parse_arxiv_id(value)
        result = self.run_fetcher("invalid", "--dry-run", "--format", "json")
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("Invalid arXiv identifier", result.stderr)

    def test_dry_run_reports_resolved_target_without_creating_files(self):
        result = self.run_fetcher(
            "https://arxiv.org/abs/1706.03762v7", "--out", str(self.out_dir),
            "--dry-run", "--format", "json",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), {
            "arxiv_id": "1706.03762v7", "has_explicit_version": True, "url": EXAMPLE_URL,
            "out_dir": str(self.out_dir), "dry_run": True, "warnings": [],
        })
        self.assertFalse(self.out_dir.exists())

    def test_unversioned_dry_run_warns_and_does_not_call_the_network(self):
        with (
            mock.patch.object(fetcher.request, "urlopen", side_effect=AssertionError("Network attempted")) as urlopen,
            contextlib.redirect_stdout(io.StringIO()) as output,
        ):
            status = fetcher.main(["hep-th/9901001", "--dry-run", "--format", "json"])
        urlopen.assert_not_called()
        self.assertEqual(status, 0)
        result = json.loads(output.getvalue())
        self.assertFalse(result["has_explicit_version"])
        self.assertTrue(result["warnings"])
        self.assertEqual(result["url"], "https://arxiv.org/e-print/hep-th/9901001")
        self.assertEqual(Path(result["out_dir"]).name, "arxiv-src-hep-th-9901001")

    def test_extracts_archive_and_finds_main_and_macro_sources(self):
        data = source_archive(
            (".", None),
            ("./root.tex", MAIN_TEX),
            ("nested", None),
            ("nested/chapter.tex", b"% \\documentclass{article}\n% \\begin{document}\nChapter."),
            ("nested/macros.tex", b"\\newcommand{\\valueA}{A}"),
            ("macros.sty", b"\\DeclareMathOperator{\\argmin}{argmin}"),
        )
        self.out_dir.mkdir()
        unrelated = self.out_dir / "unrelated.tex"
        unrelated.write_bytes(MAIN_TEX)
        result = fetcher.extract_source_bytes(data, self.out_dir)
        self.assertEqual(result, {
            "source_available": True, "source_format": "tar.gz",
            "tex_files": ["nested/chapter.tex", "nested/macros.tex", "root.tex"],
            "main_candidates": ["root.tex"], "macro_files": ["macros.sty", "nested/macros.tex"],
        })
        self.assertEqual((self.out_dir / "root.tex").read_bytes(), MAIN_TEX)
        self.assertEqual(unrelated.read_bytes(), MAIN_TEX)

    def test_extracts_plain_tar(self):
        result = fetcher.extract_source_bytes(source_archive(("paper.tex", MAIN_TEX), mode="w"), self.out_dir)
        self.assertEqual(result["source_format"], "tar")
        self.assertEqual(result["main_candidates"], ["paper.tex"])

    def test_extracts_single_gzip_tex(self):
        result = fetcher.extract_source_bytes(gzip.compress(MAIN_TEX), self.out_dir)
        self.assertEqual(result["source_format"], "tex.gz")
        self.assertEqual(result["main_candidates"], ["main.tex"])
        self.assertEqual((self.out_dir / "main.tex").read_bytes(), MAIN_TEX)

    def test_extracts_plain_tex_without_transcoding(self):
        source = MAIN_TEX.replace(b"Example", b"Exempl\xe9")
        result = fetcher.extract_source_bytes(source, self.out_dir)
        self.assertTrue(result["source_available"])
        self.assertEqual(result["source_format"], "tex")
        self.assertEqual(result["main_candidates"], ["main.tex"])
        self.assertEqual((self.out_dir / "main.tex").read_bytes(), source)

    def test_pdf_only_status_never_writes_a_tex_file(self):
        for source in (b"%PDF-1.5\n", gzip.compress(b"%PDF-1.5\n")):
            with self.subTest(source=source):
                result = fetcher.extract_source_bytes(source, self.out_dir)
                self.assertFalse(result["source_available"])
                self.assertEqual(result["reason"], "pdf_only")
                self.assertFalse(self.out_dir.exists())

    def test_fetches_with_user_agent_and_emits_pdf_only_error(self):
        with (
            mock.patch.object(fetcher.request, "urlopen", return_value=io.BytesIO(b"%PDF-1.5\n")) as urlopen,
            contextlib.redirect_stdout(io.StringIO()) as output,
        ):
            status = fetcher.main(["1706.03762v7", "--out", str(self.out_dir), "--timeout", "2.5", "--format", "json"])
        urlopen.assert_called_once()
        self.assertEqual(urlopen.call_args.args[0].full_url, EXAMPLE_URL)
        self.assertEqual(urlopen.call_args.args[0].get_header("User-agent"), "staged-paper-reading/1.0")
        self.assertEqual(urlopen.call_args.kwargs, {"timeout": 2.5})
        self.assertEqual(status, 1)
        result = json.loads(output.getvalue())
        self.assertEqual(result["reason"], "pdf_only")
        self.assertFalse(result["source_available"])
        self.assertFalse(self.out_dir.exists())

    def test_rejects_binary_and_html_responses(self):
        for data in (b"\x00\xff", b"<!DOCTYPE html><html>Unavailable</html>", b""):
            with self.subTest(data=data):
                with self.assertRaises(fetcher.SourceError):
                    fetcher.extract_source_bytes(data, self.out_dir)
                self.assertFalse(self.out_dir.exists())

    def test_rejects_traversal_and_unportable_paths_before_writing_any_members(self):
        untouched = self.workspace / "untouched.tex"
        untouched.write_bytes(b"Original")
        for name in (
            "../escape.tex", "/etc/passwd", str(untouched), "nested/../escape.tex",
            r"..\escape.tex", r"C:\escape.tex", "C:/escape.tex", "aux.tex", "dir./file.tex",
            "dir /file.tex", "nested/file.tex:stream",
        ):
            with self.subTest(name=name):
                archive = source_archive(("safe.tex", MAIN_TEX), (name, b"Rejected"))
                with self.assertRaisesRegex(fetcher.SourceError, "Unsafe archive path"):
                    fetcher.extract_source_bytes(archive, self.out_dir)
                self.assertFalse(self.out_dir.exists())
                self.assertFalse((self.workspace / "escape.tex").exists())
                self.assertEqual(untouched.read_bytes(), b"Original")

    def test_rejects_links_and_special_members_before_writing(self):
        for member_type in (tarfile.SYMTYPE, tarfile.LNKTYPE, tarfile.FIFOTYPE, tarfile.CHRTYPE):
            with self.subTest(member_type=member_type):
                member = tarfile.TarInfo("unsafe")
                member.type = member_type
                if member_type in {tarfile.SYMTYPE, tarfile.LNKTYPE}:
                    member.linkname = "../escape.tex"
                archive = source_archive(("safe.tex", MAIN_TEX), ("unsafe", member))
                with self.assertRaisesRegex(fetcher.SourceError, "Unsupported archive member type"):
                    fetcher.extract_source_bytes(archive, self.out_dir)
                self.assertFalse(self.out_dir.exists())
                self.assertFalse((self.workspace / "escape.tex").exists())

    def test_rejects_duplicate_and_conflicting_member_paths(self):
        for first, second in (
            ("a.tex", "./a.tex"), ("a.tex", "A.TEX"), ("a.tex", "a.tex/b.tex"),
            ("Nested/a.tex", "nested/b.tex"),
        ):
            with self.subTest(first=first, second=second):
                archive = source_archive((first, MAIN_TEX), (second, MAIN_TEX))
                with self.assertRaisesRegex(fetcher.SourceError, "Conflicting paths"):
                    fetcher.extract_source_bytes(archive, self.out_dir)
                self.assertFalse(self.out_dir.exists())

    def test_rejects_preexisting_symlink_parent_and_file(self):
        self.out_dir.mkdir()
        outside = self.workspace / "outside"
        outside.mkdir()
        protected = outside / "original.tex"
        protected.write_bytes(b"Original")
        try:
            (self.out_dir / "nested").symlink_to(outside, target_is_directory=True)
            (self.out_dir / "main.tex").symlink_to(protected)
        except (NotImplementedError, OSError) as exc:
            self.skipTest(f"Symlink creation is unavailable: {exc}")
        archive = source_archive(("earlier.tex", MAIN_TEX), ("nested/escape.tex", MAIN_TEX))
        for data in (archive, MAIN_TEX):
            with self.subTest(data=data):
                with self.assertRaisesRegex(fetcher.SourceError, "symbolic link"):
                    fetcher.extract_source_bytes(data, self.out_dir)
                self.assertFalse((self.out_dir / "earlier.tex").exists())
                self.assertFalse((outside / "escape.tex").exists())
                self.assertEqual(protected.read_bytes(), b"Original")

    def test_preexisting_regular_file_is_preserved(self):
        self.out_dir.mkdir()
        original = self.out_dir / "main.tex"
        original.write_bytes(b"Earlier source")
        with self.assertRaisesRegex(fetcher.SourceError, "already exists"):
            fetcher.extract_source_bytes(MAIN_TEX, self.out_dir)
        self.assertEqual(original.read_bytes(), b"Earlier source")

    def test_rolls_back_only_new_files_and_directories_if_a_write_fails(self):
        self.out_dir.mkdir()
        original = self.out_dir / "original.txt"
        original.write_bytes(b"Earlier notes")
        archive = source_archive(("root.tex", MAIN_TEX), ("nested/second.tex", MAIN_TEX))
        copyfileobj = fetcher.shutil.copyfileobj

        def interrupt_second_write(source, output):
            copyfileobj(source, output)
            if Path(output.name).name == "second.tex":
                raise OSError("Simulated write failure")

        with mock.patch.object(fetcher.shutil, "copyfileobj", side_effect=interrupt_second_write):
            with self.assertRaisesRegex(OSError, "Simulated write failure"):
                fetcher.extract_source_bytes(archive, self.out_dir)
        self.assertEqual(list(self.out_dir.iterdir()), [original])
        self.assertEqual(original.read_bytes(), b"Earlier notes")


if __name__ == "__main__":
    unittest.main()
