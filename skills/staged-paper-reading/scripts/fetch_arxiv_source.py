"""Download versioned arXiv source files for local reading."""

from __future__ import annotations

import argparse
from contextlib import ExitStack, suppress
import gzip
from http.client import HTTPException
import io
import json
import ntpath
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import shutil
import stat
import sys
import tarfile
from typing import BinaryIO
import unicodedata
from urllib import error, parse, request
import zlib


# arXiv's identifier syntax and change to five sequence digits in 2015:
# https://info.arxiv.org/help/arxiv_identifier.html
MONTH = r"(?:0[1-9]|1[0-2])"
VERSION = r"(?P<version>v[1-9][0-9]*)?"
MODERN_ID = re.compile(
    rf"(?P<date>[0-9]{{2}}{MONTH})\.(?P<sequence>[0-9]{{4,5}}){VERSION}"
)
LEGACY_ID = re.compile(
    rf"[a-z][a-z0-9-]*(?:\.[A-Z]{{2}})?/"
    rf"(?P<date>[0-9]{{2}}{MONTH})(?P<sequence>[0-9]{{3}}){VERSION}"
)
ARXIV_HOSTS = {"arxiv.org", "www.arxiv.org", "export.arxiv.org"}
URL_PATH = re.compile(r"/(abs|pdf|e-print|src)/(.+)")
UNPINNED_VERSION = "No explicit version was given. Verify that the source matches the paper version."
UNPORTABLE_NAME = re.compile(r'[\x00-\x1f<>:"\\|?*]')
NON_TEXT_BYTES = re.compile(rb"[\x00-\x08\x0e-\x1f\x7f]")
HTML_OR_XML = re.compile(rb"(?:<!doctype\s+html\b|<html\b|<\?xml\b)", re.IGNORECASE)
TEX_COMMENT = re.compile(rb"(?<!\\)%[^\r\n]*")
DOCUMENT_CLASS = re.compile(rb"\\documentclass\b")
DOCUMENT_START = re.compile(rb"\\begin\s*\{\s*document\s*\}")
MACRO = re.compile(rb"\\(?:newcommand|DeclareMathOperator)\b")


class SourceError(ValueError):
    """The downloaded data cannot be used as a local source."""


def parse_arxiv_id(value: str) -> tuple[str, bool]:
    """Return the canonical identifier and whether a version suffix was supplied."""
    value = value.strip()
    if "://" in value:
        url = parse.urlsplit(value)
        route = URL_PATH.fullmatch(parse.unquote(url.path))
        if url.scheme not in {"http", "https"} or url.netloc.lower() not in ARXIV_HOSTS or not route:
            raise ValueError("Expected an arXiv abs, pdf, e-print or src URL.")
        value = route[2].removesuffix(".pdf") if route[1] == "pdf" else route[2]
    elif value[:6].lower() == "arxiv:":
        value = value[6:]

    modern = MODERN_ID.fullmatch(value)
    if modern:
        date = int(modern["date"])
        length = 4 if date <= 1412 else 5
        if date >= 704 and len(modern["sequence"]) == length and int(modern["sequence"]):
            return value, modern["version"] is not None
    legacy = LEGACY_ID.fullmatch(value)
    if legacy:
        year, month = int(legacy["date"][:2]), int(legacy["date"][2:])
        date = (1900 + year if year >= 91 else 2000 + year) * 100 + month
        if 199107 <= date <= 200703 and int(legacy["sequence"]):
            return value, legacy["version"] is not None
    raise ValueError("Invalid arXiv identifier.")


def archive_path(member: tarfile.TarInfo) -> Path:
    """Interpret an archive pathname consistently on POSIX and Windows."""
    path = PurePosixPath(member.name)
    if not member.name or path.is_absolute() or any(
        part == ".."
        or part.endswith((" ", "."))
        or UNPORTABLE_NAME.search(part)
        or windows_reserved(part)
        for part in path.parts
    ):
        raise SourceError(f"Unsafe archive path: {member.name!r}")
    if not member.isdir() and member.type not in {tarfile.REGTYPE, tarfile.AREGTYPE}:
        raise SourceError(f"Unsupported archive member type: {member.name!r}")
    if not path.parts and not member.isdir():
        raise SourceError(f"Unsafe archive path: {member.name!r}")
    return Path(*path.parts)


def windows_reserved(name: str) -> bool:
    if hasattr(ntpath, "isreserved"):
        return ntpath.isreserved(name)
    return PureWindowsPath(name).is_reserved()


def inspect_path(path: Path, *, directory: bool) -> None:
    try:
        status = path.lstat()
    except FileNotFoundError:
        return
    attributes = getattr(status, "st_file_attributes", 0)
    if stat.S_ISLNK(status.st_mode) or attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise SourceError(f"Refusing a symbolic link or reparse point: {path}")
    if not directory or not stat.S_ISDIR(status.st_mode):
        raise SourceError(f"Output path already exists: {path}")


def check_destination(root: Path, relative: Path, *, directory: bool) -> Path:
    inspect_path(root, directory=True)
    target = root / relative
    for parent in reversed(relative.parents):
        if parent != Path("."):
            inspect_path(root / parent, directory=True)
    inspect_path(target, directory=directory)
    resolved = target.resolve()
    if resolved == root or not resolved.is_relative_to(root):
        raise SourceError(f"Archive target is outside the output directory: {relative}")
    return target


def plan_archive(archive: tarfile.TarFile, root: Path) -> list[tuple[tarfile.TarInfo, Path]]:
    """Preflight every member and its parents before creating any output."""
    seen: dict[tuple[str, ...], tuple[Path, bool]] = {}

    def register(relative: Path, directory: bool) -> None:
        key = tuple(unicodedata.normalize("NFC", part).casefold() for part in relative.parts)
        existing = seen.get(key)
        if existing:
            if directory and existing[1] and existing[0].as_posix() == relative.as_posix():
                return
            raise SourceError(f"Conflicting paths in the archive: {existing[0]} and {relative}")
        check_destination(root, relative, directory=directory)
        seen[key] = relative, directory

    members = []
    for member in archive:
        relative = archive_path(member)
        if relative == Path("."):
            continue
        for parent in reversed(relative.parents):
            if parent != Path("."):
                register(parent, True)
        register(relative, member.isdir())
        members.append((member, relative))
    return members


def remove_created_path(path: Path, *, directory: bool = False) -> None:
    with suppress(OSError):
        if directory:
            path.rmdir()
        else:
            path.unlink()


def create_directories(path: Path, rollback: ExitStack) -> None:
    missing = []
    while not path.exists():
        missing.append(path)
        path = path.parent
    for directory in reversed(missing):
        try:
            directory.mkdir()
        except FileExistsError:
            inspect_path(directory, directory=True)
        else:
            rollback.callback(remove_created_path, directory, directory=True)


def write_new_file(target: Path, source: BinaryIO, rollback: ExitStack) -> None:
    with target.open("xb") as output:
        rollback.callback(remove_created_path, target)
        shutil.copyfileobj(source, output)


def unpack_archive(archive: tarfile.TarFile, root: Path, rollback: ExitStack) -> list[Path]:
    members = plan_archive(archive, root)
    create_directories(root, rollback)
    files = []
    for member, relative in members:
        target = check_destination(root, relative, directory=member.isdir())
        if member.isdir():
            create_directories(target, rollback)
            continue
        source = archive.extractfile(member)
        if source is None:
            raise SourceError(f"Archive member has no file contents: {member.name!r}")
        with source:
            create_directories(target.parent, rollback)
            target = check_destination(root, relative, directory=False)
            write_new_file(target, source, rollback)
        files.append(relative)
    return files


def discover_tex_files(root: Path, files: list[Path], source_format: str) -> dict:
    tex_files = []
    main_candidates = []
    macro_files = []
    for relative in sorted(files, key=Path.as_posix):
        suffix = relative.suffix.lower()
        if suffix not in {".tex", ".sty", ".cls"}:
            continue
        name = relative.as_posix()
        source = TEX_COMMENT.sub(b"", (root / relative).read_bytes())
        if suffix == ".tex":
            tex_files.append(name)
            if DOCUMENT_CLASS.search(source) and DOCUMENT_START.search(source):
                main_candidates.append(name)
        if MACRO.search(source):
            macro_files.append(name)
    return {
        "source_available": bool(tex_files),
        "source_format": source_format,
        "tex_files": tex_files,
        "main_candidates": main_candidates,
        "macro_files": macro_files,
        **({} if tex_files else {"reason": "no_tex_files"}),
    }


def extract_source_bytes(data: bytes, out_dir: Path) -> dict:
    """Identify and extract arXiv payload bytes without making a network request."""
    compressed = data.startswith(b"\x1f\x8b")
    if compressed:
        data = gzip.decompress(data)
    if data.startswith(b"%PDF-"):
        return {"source_available": False, "source_format": "pdf", "reason": "pdf_only"}

    inspect_path(out_dir, directory=True)
    root = out_dir.resolve()
    with ExitStack() as rollback:
        try:
            archive = tarfile.open(fileobj=io.BytesIO(data), mode="r:")
        except tarfile.ReadError:
            header = data.removeprefix(b"\xef\xbb\xbf").lstrip()
            if not header or HTML_OR_XML.match(header) or NON_TEXT_BYTES.search(data):
                raise SourceError("Expected a tar archive, TeX text or PDF response.") from None
            relative = Path("main.tex")
            create_directories(root, rollback)
            target = check_destination(root, relative, directory=False)
            write_new_file(target, io.BytesIO(data), rollback)
            files = [relative]
            source_format = "tex.gz" if compressed else "tex"
        else:
            with archive:
                files = unpack_archive(archive, root, rollback)
            source_format = "tar.gz" if compressed else "tar"
        result = discover_tex_files(root, files, source_format)
        if result["source_available"]:
            rollback.pop_all()
        return result


def fetch_source(url: str, timeout: float) -> bytes:
    source_request = request.Request(url, headers={"User-Agent": "staged-paper-reading/1.0"})
    with request.urlopen(source_request, timeout=timeout) as response:
        return response.read()


def emit(result: dict, output_format: str) -> None:
    if output_format == "json":
        print(json.dumps(result, indent=2))
        return
    print(f"arXiv: {result['arxiv_id']}")
    print(f"Source URL: {result['url']}")
    print(f"Output directory: {result['out_dir']}")
    if result["dry_run"]:
        print("Dry run: no download or extraction.")
    if result.get("source_available"):
        print(f"TeX files: {', '.join(result['tex_files'])}")
        print(f"Main candidates: {', '.join(result['main_candidates']) or '(none)'}")
        print(f"Macro files: {', '.join(result['macro_files']) or '(none)'}")
    if "message" in result:
        print(result["message"], file=sys.stderr)
    for warning in result["warnings"]:
        print(f"Warning: {warning}", file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paper", help="An arXiv ID or URL")
    parser.add_argument("--out", type=Path, help="Source output directory")
    parser.add_argument("--timeout", type=float, default=30, help="Network timeout in seconds")
    parser.add_argument("--dry-run", action="store_true", help="Resolve the input without using the network")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args(argv)
    if not 0 < args.timeout < float("inf"):
        parser.error("--timeout must be a finite positive number")
    try:
        identifier, versioned = parse_arxiv_id(args.paper)
    except ValueError as exc:
        parser.error(str(exc))

    out_dir = args.out or Path("arxiv-src-" + identifier.replace("/", "-"))
    result = {
        "arxiv_id": identifier,
        "has_explicit_version": versioned,
        "url": f"https://arxiv.org/e-print/{identifier}",
        "out_dir": str(out_dir.absolute()),
        "dry_run": args.dry_run,
        "warnings": [] if versioned else [UNPINNED_VERSION],
    }
    if args.dry_run:
        emit(result, args.format)
        return 0

    try:
        data = fetch_source(result["url"], args.timeout)
    except (error.URLError, HTTPException, OSError) as exc:
        result.update(source_available=False, reason="download_error", message=f"Download failed: {exc}")
    else:
        try:
            result.update(extract_source_bytes(data, out_dir))
        except (SourceError, tarfile.TarError, EOFError, OSError, RuntimeError, zlib.error) as exc:
            result.update(source_available=False, reason="extraction_error", message=f"Extraction failed: {exc}")
        if result.get("reason") == "pdf_only":
            result["message"] = "arXiv returned a PDF without TeX source."
        if result.get("reason") == "no_tex_files":
            result["message"] = "The archive has no .tex files."
    emit(result, args.format)
    return 0 if result["source_available"] else 1


if __name__ == "__main__":
    for output in (sys.stdout, sys.stderr):
        output.reconfigure(errors="backslashreplace")
    sys.exit(main())
