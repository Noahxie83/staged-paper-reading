"""Persist progress and check coverage for a staged-paper-reading note."""

from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import tempfile


GROUPS = ("First Time", "Second Time", "Overall Review")
SOURCE_TYPES = ("pdf", "arxiv_tex", "url", "text")
MODES = ("standard", "quick", "full_auto")
STAGES = ("prepare", "first_time", "second_time", "remaining", "qa", "overall_review", "completed")
DETAIL_CHOICES = ("pending", "yes", "no", "not_applicable")
REMAINING_CHOICES = ("pending", "yes", "no")
NOTATION_STATUSES = ("pending", "done", "not_applicable")
FORMULA_KINDS = ("derivation", "definition", "empirical", "cited", "unproved")
ITEM_STATUSES = ("pending", "done", "skipped", "missing")
ITEM_SCOPES = {
    "sections": ("body_non_exp", "experiment", "appendix"),
    "figures_tables": ("body", "appendix"),
    "formulas": ("body", "appendix"),
    "algorithms": ("body", "appendix"),
}
ITEM_FIELDS = {
    "sections": {"title": ""},
    "figures_tables": {"subfigures": []},
    "formulas": {"location": "", "kind": "derivation"},
    "algorithms": {"section": ""},
}
CHOICE_ARGUMENTS = {"figures_tables": "choice_figures", "formulas": "choice_formulas", "remaining": "choice_remaining"}
ANCHOR_CATEGORIES = ("figures_tables", "algorithms")
REQUIRED_STATE_KEYS = {"schema_version", "reading_md_path", "inventory"}
ITEM_ARGUMENTS = ("status", "scope", "anchor", "title", "section", "location", "kind", "subfigures")


def resolved_path(path: str | Path) -> Path:
    try:
        return Path(path).resolve()
    except RuntimeError as error:
        raise ValueError(f"Cannot resolve path {path!s}: {error}") from error


def default_state_path(reading_md_path: str | Path) -> Path:
    note = resolved_path(reading_md_path)
    return note.parent / ".staged-reading-state" / f"{note.stem}.json"


def new_state(reading_md_path: str) -> dict:
    return {
        "schema_version": 1,
        "paper": {"title": "", "version": "", "source_type": "pdf", "source_ref": ""},
        "reading_md_path": reading_md_path,
        "initialized": True,
        "mode": "standard",
        "stage": "prepare",
        "choices": {key: "pending" for key in CHOICE_ARGUMENTS},
        "skipped_groups": [],
        "pending_questions": [],
        "notation": {"status": "pending", "count": 0},
        "inventory": {category: [] for category in ITEM_SCOPES},
        "updated_at": "",
    }


def validate_enum(value: object, options: tuple[str, ...], label: str) -> None:
    if value not in options:
        raise ValueError(f"Invalid {label}: {value!r}. Expected one of {', '.join(options)}.")


def require_strings(value: object, label: str) -> None:
    if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
        raise ValueError(f"{label} must be a list of strings.")


def apply_defaults(value: object, defaults: dict, label: str) -> dict:
    if not isinstance(value, dict):
        raise ValueError(f"{label} must be an object.")
    for key, default in defaults.items():
        if key in value and type(value[key]) is not type(default):
            raise ValueError(f"{label}.{key} must be a {type(default).__name__}.")
    return defaults | value


def normalize_item(item: object, category: str) -> dict:
    scopes = ITEM_SCOPES[category]
    defaults = {"id": "", "scope": scopes[0], "status": "pending"} | ITEM_FIELDS[category]
    if category == "figures_tables":
        defaults["subfigures"] = []
    if category in ANCHOR_CATEGORIES and isinstance(item, dict) and "anchor" in item:
        defaults["anchor"] = ""
    label = f"inventory.{category}"
    result = apply_defaults(item, defaults, label)
    if not result["id"].strip():
        raise ValueError(f"{label} item id must be nonempty.")
    label = f"{label} {result['id']!r}"
    validate_enum(result["scope"], scopes, f"{label} scope")
    statuses = ("pending", "done", "missing") if category == "algorithms" else ITEM_STATUSES
    validate_enum(result["status"], statuses, f"{label} status")
    if category == "formulas":
        validate_enum(result["kind"], FORMULA_KINDS, f"{label} kind")
    if category == "figures_tables":
        require_strings(result["subfigures"], f"{label} subfigures")
    return result


def load_state(path: Path, *, minimal: bool = False) -> dict:
    """Load the full state, or the subset needed by the Markdown validator."""
    path = Path(path)
    try:
        with path.open(encoding="utf-8-sig") as source:
            payload = json.load(source)
    except RecursionError as error:
        raise ValueError(f"{path}: JSON nesting is too deep.") from error
    if not isinstance(payload, dict):
        raise ValueError("State must be a JSON object.")

    defaults = new_state("")
    required = REQUIRED_STATE_KEYS if minimal else defaults.keys()
    missing = sorted(required - payload.keys())
    if missing:
        raise ValueError(f"Missing state fields: {', '.join(missing)}.")
    state = apply_defaults(payload, defaults, "state")
    if state["schema_version"] != 1:
        raise ValueError(f"Unsupported schema_version: {state['schema_version']}. Expected 1.")
    if not state["reading_md_path"].strip() or "\0" in state["reading_md_path"]:
        raise ValueError("reading_md_path must be a nonempty file path.")
    if not minimal and not Path(state["reading_md_path"]).is_absolute():
        raise ValueError("reading_md_path must be absolute.")

    for key in ("paper", "choices", "notation", "inventory"):
        state[key] = apply_defaults(state[key], defaults[key], key)
    validate_enum(state["paper"]["source_type"], SOURCE_TYPES, "source_type")
    validate_enum(state["mode"], MODES, "mode")
    validate_enum(state["stage"], STAGES, "stage")
    validate_enum(state["choices"]["figures_tables"], DETAIL_CHOICES, "figures_tables choice")
    validate_enum(state["choices"]["formulas"], DETAIL_CHOICES, "formulas choice")
    validate_enum(state["choices"]["remaining"], REMAINING_CHOICES, "remaining choice")
    validate_enum(state["notation"]["status"], NOTATION_STATUSES, "notation status")
    if state["notation"]["count"] < 0:
        raise ValueError("notation count must be nonnegative.")
    require_strings(state["skipped_groups"], "skipped_groups")
    for group in state["skipped_groups"]:
        validate_enum(group, GROUPS, "skipped group")
    require_strings(state["pending_questions"], "pending_questions")

    for category in ITEM_SCOPES:
        items = [normalize_item(item, category) for item in state["inventory"][category]]
        ids = {item["id"] for item in items}
        if len(ids) != len(items):
            raise ValueError(f"Duplicate item id in inventory.{category}.")
        state["inventory"][category] = items
    return state


def inventory_summary(state: dict) -> dict:
    summary = {}
    for category in ITEM_SCOPES:
        items = state["inventory"][category]
        counts = dict.fromkeys(("done", "pending", "missing"), 0)
        for item in items:
            if item["status"] in counts:
                counts[item["status"]] += 1
        summary[category] = counts | {"total": len(items)}
    return summary


def check_coverage(
    state: dict,
    reading_md_path: str | Path | None = None,
    *,
    final: bool = False,
    validator: bool = False,
    entities: tuple[set[str], set[str]] | None = None,
    verify_entities: bool = True,
) -> dict:
    """Check recorded coverage using either a note or the validator's lexical entities."""
    fixed_path = resolved_path(state["reading_md_path"])
    errors = []
    warnings = []
    if reading_md_path is not None and resolved_path(reading_md_path) != fixed_path:
        errors.append(f"Reading Markdown path does not match reading_md_path: {reading_md_path!s} (expected {fixed_path}).")

    try:
        fixed_path.stat()
        if verify_entities and entities is None:
            # Import lazily so the Markdown validator can use this module too.
            from validate_reading_md import extract_entities

            entities = extract_entities(fixed_path.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        errors.append(f"Reading Markdown file does not exist: {fixed_path}.")

    choices = state["choices"]
    required_work = {
        "sections": "body_non_exp",
        "algorithms": "body",
    }
    for category in ("figures_tables", "formulas"):
        if choices[category] == "yes":
            required_work[category] = "body"

    for category in ITEM_SCOPES:
        for item in state["inventory"][category]:
            item_id, status, scope = item["id"], item["status"], item["scope"]
            if final or not validator:
                if status == "pending" and required_work.get(category) == scope:
                    errors.append(f"Pending {category} item: {item_id}.")
                elif status == "missing":
                    warnings.append(f"Missing source material for {category} item: {item_id}.")
            if not verify_entities or entities is None or status != "done" or category not in ANCHOR_CATEGORIES:
                continue
            if validator and category == "figures_tables" and choices[category] != "yes" and scope != "appendix":
                continue
            headings, anchors = entities
            if item_id not in headings:
                errors.append(f"Missing heading for done {category} item {item_id}: #### {item_id}:.")
            anchor = item.get("anchor")
            if anchor and anchor not in anchors:
                errors.append(f'Missing anchor for done {category} item {item_id}: <a id="{anchor}"></a>.')

    for question in state["pending_questions"]:
        if final:
            errors.append(f"Pending question: {question}")
        elif not validator:
            warnings.append(f"Pending question: {question}")
    return {
        "ok": not errors,
        "errors": errors,
        "warnings": warnings,
        "summary": inventory_summary(state),
    }


@contextmanager
def state_lock(path: Path):
    # Keep the lock inode stable across state replacements and cooperating processes.
    lock_path = path.with_name(f".{path.name}.lock")
    with lock_path.open("ab") as lock:
        if sys.platform == "win32":
            import msvcrt

            # A byte beyond EOF can be locked on an empty file (Python msvcrt docs).
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
            try:
                yield
            finally:
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl

            fcntl.flock(lock, fcntl.LOCK_EX)
            yield


def save_state(path: Path, state: dict) -> None:
    state["updated_at"] = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    temp = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="\n", dir=path.parent, delete=False
        ) as output:
            temp = Path(output.name)
            json.dump(state, output, ensure_ascii=False, indent=2)
            output.write("\n")
        temp.replace(path)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)


def update_list(existing: list[str], additions: list[str], removals: list[str]) -> list[str]:
    removed = set(removals)
    return [item for item in dict.fromkeys(existing + additions) if item not in removed]


def apply_update(state: dict, args: argparse.Namespace) -> None:
    for target, keys in (
        (state, ("stage", "mode")),
        (state["paper"], ("version", "source_type", "source_ref")),
    ):
        for key in keys:
            value = getattr(args, key)
            if value is not None:
                target[key] = value
    for key, argument in CHOICE_ARGUMENTS.items():
        value = getattr(args, argument)
        if value is not None:
            state["choices"][key] = value
    if args.notation_status is not None:
        state["notation"]["status"] = args.notation_status
    if args.notation_count is not None:
        state["notation"]["count"] = args.notation_count
    state["skipped_groups"] = update_list(state["skipped_groups"], args.add_skipped, args.remove_skipped)
    existing_questions = [] if args.clear_pending else state["pending_questions"]
    state["pending_questions"] = update_list(existing_questions, args.add_pending, args.remove_pending)


def upsert_item(state: dict, args: argparse.Namespace) -> None:
    category = args.category
    items = state["inventory"][category]
    fields = {"scope", "status"} | ITEM_FIELDS[category].keys()
    if category in ANCHOR_CATEGORIES:
        fields.add("anchor")
    supplied = {key: getattr(args, key) for key in ITEM_ARGUMENTS if getattr(args, key) is not None}
    invalid = sorted(supplied.keys() - fields)
    if invalid:
        raise ValueError(f"Unsupported fields for {category}: {', '.join(invalid)}.")

    if "subfigures" in supplied:
        supplied["subfigures"] = [part.strip() for part in supplied["subfigures"].split(",") if part.strip()]
    for index, item in enumerate(items):
        if item["id"] == args.id:
            items[index] = normalize_item(item | supplied, category)
            return

    item = {"id": args.id}
    if category in ANCHOR_CATEGORIES:
        item["anchor"] = args.id.lower()
    items.append(normalize_item(item | supplied, category))


def nonnegative_int(value: str) -> int:
    number = int(value)
    if number < 0:
        raise argparse.ArgumentTypeError("must be nonnegative")
    return number


def add_state_lookup(parser: argparse.ArgumentParser) -> None:
    lookup = parser.add_mutually_exclusive_group(required=True)
    lookup.add_argument("--state", type=Path, help="Explicit state file.")
    lookup.add_argument("--reading-md", type=Path, help="Reading note used to locate its default state.")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init", help="Create a new state.")
    init.add_argument("--reading-md", required=True, type=Path)
    init.add_argument("--state", type=Path)
    init.add_argument("--title", required=True)
    init.add_argument("--version", default="")
    init.add_argument("--source-type", choices=SOURCE_TYPES, default="pdf")
    init.add_argument("--source-ref", default="")
    init.add_argument("--mode", choices=MODES, default="standard")
    init.add_argument("--stage", choices=STAGES, default="prepare")
    init.add_argument("--force", action="store_true")

    show = commands.add_parser("show", help="Show saved progress.")
    add_state_lookup(show)

    update = commands.add_parser("update", help="Update progress and reading choices.")
    add_state_lookup(update)
    update.add_argument("--stage", choices=STAGES)
    update.add_argument("--version")
    update.add_argument("--source-type", choices=SOURCE_TYPES)
    update.add_argument("--source-ref")
    update.add_argument("--mode", choices=MODES)
    update.add_argument("--choice-figures", choices=DETAIL_CHOICES)
    update.add_argument("--choice-formulas", choices=DETAIL_CHOICES)
    update.add_argument("--choice-remaining", choices=REMAINING_CHOICES)
    update.add_argument("--notation-status", choices=NOTATION_STATUSES)
    update.add_argument("--notation-count", type=nonnegative_int)
    update.add_argument("--add-skipped", action="append", choices=GROUPS, default=[])
    update.add_argument("--remove-skipped", action="append", choices=GROUPS, default=[])
    update.add_argument("--add-pending", action="append", default=[])
    update.add_argument("--remove-pending", action="append", default=[])
    update.add_argument("--clear-pending", action="store_true")

    upsert = commands.add_parser("upsert-item", help="Add or update one inventory item.")
    add_state_lookup(upsert)
    upsert.add_argument("--category", choices=tuple(ITEM_SCOPES), required=True)
    upsert.add_argument("--id", required=True)
    for key in ITEM_ARGUMENTS:
        upsert.add_argument(f"--{key}")

    coverage = commands.add_parser("check-coverage", help="Check the saved note against the inventory.")
    coverage.add_argument("--state", type=Path)
    coverage.add_argument("--reading-md", type=Path)
    coverage.add_argument("--final", action="store_true")

    for command in (init, show, update, upsert, coverage):
        command.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args(argv)
    if not (args.state or args.reading_md):
        parser.error("check-coverage requires --state or --reading-md")
    return args


def print_inventory(summary: dict) -> None:
    for category, counts in summary.items():
        statistics = ", ".join(f"{status}={count}" for status, count in counts.items())
        print(f"{category}: {statistics}")


def print_state(state: dict, path: Path, output_format: str) -> None:
    if output_format == "json":
        print(json.dumps(state, indent=2))
        return
    paper = state["paper"]
    choices = ", ".join(f"{kind}={value}" for kind, value in state["choices"].items())
    print(f"State: {path}")
    print(f"Reading Markdown: {state['reading_md_path']}")
    print(f"Paper: {paper['title']} (version: {paper['version'] or 'unspecified'})")
    print(f"Stage: {state['stage']}")
    print(f"Choices: {choices}")
    print(f"Pending questions: {', '.join(state['pending_questions']) or 'none'}")
    print_inventory(inventory_summary(state))


def print_coverage(result: dict, output_format: str) -> None:
    if output_format == "json":
        print(json.dumps(result, indent=2))
        return
    for key, label in (("errors", "error"), ("warnings", "warning")):
        for message in result[key]:
            print(f"{label}: {message}")
    print_inventory(result["summary"])
    print(f"{len(result['errors'])} error(s), {len(result['warnings'])} warning(s)")


def init_state(args: argparse.Namespace, path: Path) -> dict:
    reading_md_path = resolved_path(args.reading_md)
    if path == reading_md_path:
        raise ValueError("The state file must be separate from reading_md_path.")
    state = new_state(str(reading_md_path))
    state["paper"].update(
        title=args.title, version=args.version, source_type=args.source_type, source_ref=args.source_ref,
    )
    state.update(mode=args.mode, stage=args.stage)
    path.parent.mkdir(parents=True, exist_ok=True)
    with state_lock(path):
        if path.exists() and not args.force:
            raise FileExistsError(f"State already exists: {path}. Use --force to replace it.")
        save_state(path, state)
    return state


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        path = resolved_path(args.state) if args.state is not None else default_state_path(args.reading_md)
        if args.command == "init":
            state = init_state(args, path)
        elif args.command in {"update", "upsert-item"}:
            with state_lock(path):
                state = load_state(path)
                if path == resolved_path(state["reading_md_path"]):
                    raise ValueError("The state file must be separate from reading_md_path.")
                if args.command == "update":
                    apply_update(state, args)
                else:
                    upsert_item(state, args)
                save_state(path, state)
        else:
            state = load_state(path)
        if args.command == "check-coverage":
            result = check_coverage(state, args.reading_md, final=args.final)
            print_coverage(result, args.format)
            return int(not result["ok"])
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2
    print_state(state, path, args.format)
    return 0


if __name__ == "__main__":
    for output in (sys.stdout, sys.stderr):
        output.reconfigure(errors="backslashreplace")
    sys.exit(main())
