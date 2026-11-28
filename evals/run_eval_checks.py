"""Run the repository's offline staged-paper-reading regression checks."""

from __future__ import annotations

import argparse
from html import unescape
import json
import os
from pathlib import Path, PureWindowsPath
import re
import subprocess
import sys
import tempfile
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/staged-paper-reading"
FIXTURES = ROOT / "evals/fixtures"
VALIDATOR = SKILL / "scripts/validate_reading_md.py"
READING_STATE = SKILL / "scripts/reading_state.py"
TEMPLATE = "assets/full-reading-template.md"
EXAMPLES = (
    ROOT / "examples/attention-is-all-you-need.md",
    ROOT / "examples/algorithm-snippet.md",
    SKILL / TEMPLATE,
)
STATE_PATH_PLACEHOLDER = "{{READING_MD_PATH}}"
READING_MODES = {"standard", "quick", "full_auto"}
CASE_IDS = {
    "case-01-standard-heavy-empirical",
    "case-02-missing-conclusion",
    "case-03-body-algorithms-with-exp",
    "case-04-abstract-only-incomplete",
    "case-05-quick-to-standard-upgrade",
    "case-06-maintenance-guard",
}
RULE_IDS = {f"R{number:02d}" for number in range(1, 13)}
LEGACY_WORDING = re.compile(r"Part\s*2|精简笔记|取消独立")
SSOT = (
    (re.compile(r"页码|页数"), {"SKILL.md", "references/reading-markdown.md"}),
    (re.compile(r"anti-defensive-writing"), {"SKILL.md", "references/reading-markdown.md"}),
    (re.compile(r"60\s*秒|一分钟"), {"SKILL.md", "references/choices-and-waiting.md"}),
)
LINK_DESTINATION = r"(<[^>\n]+>|(?:\\.|[^\s()\\])+)"
LINK_TITLE = r"""(?:[ \t]+(?:"[^"\n]*"|'[^'\n]*'|\([^()\n]*\)))?"""
MARKDOWN_LINK = re.compile(r"\]\(\s*" + LINK_DESTINATION + LINK_TITLE + r"\s*\)")
MARKDOWN_REFERENCE = re.compile(
    r"^ {0,3}\[[^\]\n]+\]:[ \t]*" + LINK_DESTINATION + LINK_TITLE + r"[ \t]*$", re.MULTILINE,
)
CODE_FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
INLINE_CODE = re.compile(r"(?<!`)(`+)(?!`).*?(?<!`)\1(?!`)")
MARKDOWN_HEADING = re.compile(r"^ {0,3}#{1,6}[ \t]+(.+)$", re.MULTILINE)
HTML_ID = re.compile(r"""<[A-Za-z][^>]*?\s+id\s*=\s*(?:"([^"]+)"|'([^']+)'|([^\s>]+))""", re.IGNORECASE)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def read_json(path: Path) -> dict:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ValueError(f"{path.name}: {error}") from error
    require(isinstance(payload, dict), f"{path.name}: expected a JSON object")
    return payload


def read_schema(path: Path) -> dict:
    payload = read_json(path)
    version = payload.get("schema_version")
    require(type(version) is int and version == 1, f"{path.name}: expected schema_version 1")
    return payload


def read_entries(payload: dict, key: str, minimum: int) -> list[dict]:
    entries = payload.get(key)
    require(isinstance(entries, list) and len(entries) >= minimum,
            f"{key}: expected at least {minimum} entries")
    require(all(isinstance(entry, dict) for entry in entries), f"{key}: expected objects")
    return entries


def read_strings(entry: dict, field: str, label: str, minimum: int = 0) -> list[str]:
    values = entry.get(field)
    require(isinstance(values, list) and len(values) >= minimum
            and all(isinstance(value, str) and value.strip() for value in values),
            f"{label}: {field} must be a list of at least {minimum} nonempty strings")
    return values


def portable_file(base: Path, value: str, label: str) -> Path:
    require(isinstance(value, str) and bool(value.strip()), f"{label}: expected a path")
    path = Path(value)
    require(not path.is_absolute() and not PureWindowsPath(value).drive
            and "\\" not in value and ".." not in path.parts,
            f"{label}: expected a relative path with forward slashes, got {value!r}")
    resolved = (base / path).resolve()
    require(resolved.is_relative_to(base) and resolved.is_file(), f"{label}: invalid file {value!r}")
    return resolved


def markdown_body(content: str) -> str:
    """Keep authored Markdown and exclude fenced examples and comments."""
    body = []
    fence = ""
    for line in content.splitlines():
        match = CODE_FENCE.fullmatch(line)
        if fence:
            if match and match[1].startswith(fence) and not match[2].strip():
                fence = ""
        elif match:
            fence = match[1]
            body.append("")
        else:
            body.append(line)
    return re.sub(r"<!--.*?(?:-->|\Z)", "", "\n".join(body), flags=re.DOTALL)


def markdown_anchors(body: str) -> set[str]:
    headings = set()
    for heading in MARKDOWN_HEADING.findall(body):
        title = unescape(re.sub(r"<[^>]*>", "", heading)).lower().strip()
        slug = re.sub(r"[^\w\s-]", "", title).replace(" ", "-")
        anchor = slug
        suffix = 1
        while anchor in headings:
            anchor = f"{slug}-{suffix}"
            suffix += 1
        headings.add(anchor)
    explicit_ids = {unescape(next(value for value in match.groups() if value is not None))
                    for match in HTML_ID.finditer(INLINE_CODE.sub("", body))}
    return headings | explicit_ids


def local_links(source: Path, content: str) -> set[str]:
    links = set()
    body = markdown_body(content)
    prose = INLINE_CODE.sub("", body)
    destinations = MARKDOWN_LINK.findall(prose) + MARKDOWN_REFERENCE.findall(prose)
    for destination in destinations:
        destination = destination.removeprefix("<").removesuffix(">")
        # Inspect path syntax before urlsplit treats a drive letter as a URI scheme.
        require("\\" not in destination, f"{source.name}: backslash in link {destination!r}")
        require(not re.match(r"^[a-zA-Z]:/", destination), f"{source.name}: drive path in link {destination!r}")
        parsed = urlsplit(destination)
        if parsed.scheme or parsed.netloc:
            continue
        path = unquote(parsed.path)
        require("\\" not in path, f"{source.name}: backslash in link {destination!r}")
        target = source.parent / path if path else source
        if path:
            require(target.exists(), f"{source.name}: broken link {destination!r}")
            links.add(path)
        if parsed.fragment and target.suffix.lower() == ".md":
            target_body = markdown_body(target.read_text(encoding="utf-8")) if path else body
            require(unquote(parsed.fragment) in markdown_anchors(target_body),
                    f"{source.name}: broken link {destination!r} (missing anchor)")
    return links


def skill_structure_and_ssot() -> dict:
    documents = {path.relative_to(SKILL).as_posix(): path.read_text(encoding="utf-8")
                 for path in sorted(SKILL.rglob("*.md"))}
    require("SKILL.md" in documents, "SKILL.md is missing")
    skill = documents["SKILL.md"]
    frontmatter = re.match(r"^---\n(.*?)\n---(?:\n|$)", skill, re.DOTALL)
    require(frontmatter is not None, "SKILL.md: missing frontmatter")
    declarations = [line for line in frontmatter[1].splitlines()
                    if line.strip() and not line.startswith((" ", "\t", "#"))]
    fields = [re.fullmatch(r"([\w-]+)[ \t]*:.*", line) for line in declarations]
    require(all(fields) and sorted(field[1] for field in fields) == ["description", "name"],
            "SKILL.md: frontmatter must contain name and description")
    require(not re.search(r"[<>]", frontmatter[1]), "SKILL.md: angle brackets in frontmatter")

    metrics = {"skill_chars": len(skill), "skill_lines": len(skill.splitlines()),
               "runtime_md_chars": sum(map(len, documents.values())), "runtime_md_files": len(documents)}
    for key, limit in (("skill_chars", 4_500), ("skill_lines", 140), ("runtime_md_chars", 25_000)):
        require(metrics[key] <= limit, f"{key}: {metrics[key]} exceeds {limit}")

    links = local_links(SKILL / "SKILL.md", skill)
    for directory, pattern, count in (("references", "*.md", 11), ("scripts", "*.py", 3)):
        files = {path.relative_to(SKILL).as_posix() for path in (SKILL / directory).glob(pattern) if path.is_file()}
        require(len(files) == count, f"{directory}: expected {count} files, found {len(files)}")
        require(files <= links, f"SKILL.md: missing direct links to {', '.join(sorted(files - links))}")
        metrics[f"{directory}_count"] = len(files)
        if directory == "references":
            for filename in sorted(files):
                local_links(SKILL / filename, documents[filename])
    require(TEMPLATE in documents and TEMPLATE in links, f"SKILL.md: missing direct link to {TEMPLATE}")
    require("<!--" not in documents[TEMPLATE], f"{TEMPLATE}: HTML comment is present")

    for filename, content in documents.items():
        if legacy := LEGACY_WORDING.search(content):
            raise ValueError(f"{filename}: legacy wording {legacy[0]!r}")
        for pattern, allowed in SSOT:
            require(filename in allowed or not pattern.search(content),
                    f"{filename}: {pattern.pattern!r} belongs in {', '.join(sorted(allowed))}")
    return metrics


def run_python(*args: str | Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-X", "utf8", *map(str, args)], cwd=ROOT,
        capture_output=True, encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"},
    )


def check_cli_json(label: str, expected_exit: int, *args: str | Path) -> dict:
    result = run_python(*args, "--format", "json")
    require(result.returncode == expected_exit,
            f"{label}: expected exit {expected_exit}, got {result.returncode}\n{result.stdout}{result.stderr}")
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError as error:
        raise ValueError(f"{label}: invalid JSON output: {error}\n{result.stdout}{result.stderr}") from error
    require(isinstance(payload, dict) and payload.get("ok") is (expected_exit == 0),
            f"{label}: unexpected result: {payload}")
    return payload


def examples_and_template() -> dict:
    files = []
    for path in EXAMPLES:
        name = path.relative_to(ROOT).as_posix()
        result = check_cli_json(name, 0, VALIDATOR, name, "--final")
        require(result["error_count"] == result["warning_count"] == 0,
                f"{name}: unexpected issues: {result['issues']}")
        files.append({"path": name, "error_count": result["error_count"], "warning_count": result["warning_count"]})
    return {"files": files}


def eval_cases_schema() -> dict:
    entries = read_entries(read_schema(ROOT / "evals/cases.json"), "cases", len(CASE_IDS))
    seen = set()
    for index, entry in enumerate(entries, start=1):
        for field in ("id", "title", "category", "user_prompt"):
            value = entry.get(field)
            require(isinstance(value, str) and bool(value.strip()), f"case {index}: missing or invalid {field}")
        name = entry["id"]
        require(name not in seen, f"duplicate scenario ID {name!r}")
        seen.add(name)
        mode = entry.get("expected_mode")
        require(isinstance(mode, str) and mode in READING_MODES | {"maintenance"}, f"{name}: invalid expected_mode")
        context = entry.get("input_context")
        require((isinstance(context, dict) and bool(context)) or (isinstance(context, str) and bool(context.strip())),
                f"{name}: missing or empty input_context")
        read_strings(entry, "expected_behavior", name, minimum=3)
        read_strings(entry, "forbidden_behavior", name, minimum=2)
        for field, directory, suffix in (("expected_loaded_refs", "references", ".md"),
                                         ("expected_scripts", "scripts", ".py"),
                                         ("linked_fixtures", "evals/fixtures", "")):
            base = ROOT if field == "linked_fixtures" else SKILL
            minimum = int(field == "linked_fixtures" and mode != "maintenance")
            for value in read_strings(entry, field, name, minimum):
                path = portable_file(base, value, f"{name}.{field}")
                require(path.is_relative_to(base / directory) and (not suffix or path.suffix == suffix),
                        f"{name}.{field}: expected a {directory}/ resource, got {value!r}")
    require(CASE_IDS <= seen, f"missing scenario IDs: {', '.join(sorted(CASE_IDS - seen))}")
    return {"case_ids": sorted(seen)}


def check_warnings(entry: dict, label: str, actual: int) -> None:
    if "min_warnings" in entry:
        minimum = entry["min_warnings"]
        require("expected_warnings" not in entry and type(minimum) is int and minimum >= 0,
                f"{label}: min_warnings must be nonnegative and used alone")
        require(actual >= minimum, f"{label}: expected at least {minimum} warnings, got {actual}")
    else:
        expected = entry.get("expected_warnings", 0)
        require(type(expected) is int and expected >= 0, f"{label}: expected_warnings must be nonnegative")
        require(actual == expected, f"{label}: expected {expected} warnings, got {actual}")


def fixture_path(kind: str, entry: dict, field: str, suffix: str) -> Path:
    path = portable_file(FIXTURES, entry.get(field), f"{kind}.{field}")
    require(path.is_relative_to(FIXTURES / kind) and path.name.endswith(suffix),
            f"{path.name}: expected a {suffix} file under {kind}/")
    return path


def instantiate_state(template: Path, note: Path, directory: Path) -> Path:
    payload = read_json(template)
    require(payload.get("reading_md_path") == STATE_PATH_PLACEHOLDER,
            f"{template.name}: reading_md_path must be {STATE_PATH_PLACEHOLDER}")
    payload["reading_md_path"] = str(note.resolve())
    state_path = directory / template.name
    state_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return state_path


def check_fixture(entry: dict, kind: str, note: Path, template: Path | None, temp: Path) -> dict:
    name = note.relative_to(FIXTURES).as_posix()
    expected_exit = 0 if kind == "valid" else 1
    require(type(entry.get("expected_exit")) is int and entry["expected_exit"] == expected_exit,
            f"{name}: expected_exit must be {expected_exit}")
    mode = entry.get("mode")
    require(mode in ("file", "chat"), f"{name}: validator mode must be file or chat")
    for field in ("final", "check_coverage"):
        require(type(entry.get(field)) is bool, f"{name}: {field} must be a boolean")
    require(template is not None or not entry["check_coverage"], f"{name}: coverage requires a state_template")
    expected_errors = set(read_strings(entry, "expected_rules", name, minimum=1)) if expected_exit else set()
    require(expected_errors <= RULE_IDS, f"{name}: unknown rule IDs {sorted(expected_errors - RULE_IDS)}")
    final_args = ["--final"] if entry["final"] else []
    state = instantiate_state(template, note, temp) if template is not None else None
    state_args = ["--state", state] if state is not None else []
    result = check_cli_json(name, expected_exit, VALIDATOR, note, "--mode", mode, *final_args, *state_args)
    error_rules = {issue["rule_id"] for issue in result["issues"] if issue["severity"] == "error"}
    warning_rules = {issue["rule_id"] for issue in result["issues"] if issue["severity"] == "warning"}
    require(error_rules == expected_errors,
            f"{name}: expected error rules {sorted(expected_errors)}, got {sorted(error_rules)}: {result['issues']}")
    error_count = result["error_count"]
    require(error_count > 0 if expected_exit else error_count == 0, f"{name}: unexpected error count {error_count}")
    check_warnings(entry, name, result["warning_count"])
    if "expected_warning_rules" in entry:
        expected = set(read_strings(entry, "expected_warning_rules", name))
        require(warning_rules == expected,
                f"{name}: expected warning rules {sorted(expected)}, got {sorted(warning_rules)}")
    details = {"path": name, "error_count": result["error_count"], "warning_count": result["warning_count"],
               "error_rules": sorted(error_rules), "warning_rules": sorted(warning_rules)}
    if entry["check_coverage"]:
        coverage = check_cli_json(f"{name} coverage", expected_exit, READING_STATE, "check-coverage", *state_args, *final_args)
        require(bool(coverage["errors"]) == bool(expected_exit), f"{name}: unexpected coverage errors: {coverage['errors']}")
        check_warnings(entry, f"{name} coverage", len(coverage["warnings"]))
        details["coverage"] = {"error_count": len(coverage["errors"]), "warning_count": len(coverage["warnings"])}
    return details


def check_fixtures(kind: str) -> dict:
    entries = read_entries(read_schema(FIXTURES / "manifest.json"), kind, 3 if kind == "valid" else 12)
    registered = set()
    notes = set()
    results = []
    with tempfile.TemporaryDirectory() as directory:
        for entry in entries:
            note = fixture_path(kind, entry, "path", ".md")
            require(note not in notes, f"duplicate fixture path: {entry['path']}")
            notes.add(note)
            registered.add(note)
            template = fixture_path(kind, entry, "state_template", ".state.json") if "state_template" in entry else None
            if template is not None:
                registered.add(template)
            results.append(check_fixture(entry, kind, note, template, Path(directory)))
    fixture_dir = FIXTURES / kind
    discovered = {path.resolve() for pattern in ("*.md", "*.state.json") for path in fixture_dir.rglob(pattern) if path.is_file()}
    unregistered = sorted(path.relative_to(FIXTURES).as_posix() for path in discovered - registered)
    require(not unregistered, f"unregistered {kind} fixtures: {', '.join(unregistered)}")

    details = {"fixtures": results}
    if kind == "invalid":
        covered = {rule for result in results for rule in result["error_rules"]}
        require(covered == RULE_IDS, f"missing fixture coverage for {', '.join(sorted(RULE_IDS - covered))}")
        details["covered_rules"] = sorted(covered)
    return details


def unit_tests() -> dict:
    result = run_python("-m", "unittest", "discover", "-s", "tests", "-v")
    require(result.returncode == 0, f"unittest exited {result.returncode}\n{result.stdout}{result.stderr}")
    summary = [line for line in result.stderr.splitlines() if line.startswith(("Ran ", "OK"))]
    return {"exit_code": result.returncode, "summary": summary}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--skip-unittest", action="store_true", help="Run the five checks outside unittest.")
    args = parser.parse_args(argv)

    checks = [
        ("skill_structure_and_ssot", skill_structure_and_ssot),
        ("examples_and_template", examples_and_template),
        ("eval_cases_schema", eval_cases_schema),
        ("valid_fixtures", lambda: check_fixtures("valid")),
        ("invalid_fixtures", lambda: check_fixtures("invalid")),
    ]
    if not args.skip_unittest:
        checks.append(("unit_tests", unit_tests))
    results = []
    for name, check in checks:
        try:
            details = check()
        except (OSError, ValueError, KeyError, TypeError) as error:
            results.append({"name": name, "ok": False, "details": {"error": str(error)}})
        else:
            results.append({"name": name, "ok": True, "details": details})

    ok = all(result["ok"] for result in results)
    if args.format == "json":
        print(json.dumps({"ok": ok, "checks": results}, indent=2))
    else:
        for result in results:
            status = "PASS" if result["ok"] else "FAIL"
            print(f"[{status}] {result['name']}")
            for label, value in result["details"].items():
                if isinstance(value, list):
                    print(f"  {label}")
                    for item in value:
                        print(f"    {item}")
                else:
                    print(f"  {label} = {value}")
        print(f"{sum(result['ok'] for result in results)}/{len(results)} checks passed")
    return int(not ok)


if __name__ == "__main__":
    for output in (sys.stdout, sys.stderr):
        output.reconfigure(errors="backslashreplace")
    sys.exit(main())
