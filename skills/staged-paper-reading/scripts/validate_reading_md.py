"""Validate the formatting of staged-paper-reading notes."""

from __future__ import annotations

import argparse
from bisect import bisect_left, bisect_right
from dataclasses import asdict, dataclass, field
import json
from pathlib import Path
import re
import shutil
import sys
import tempfile
import unicodedata


GROUPS = ("First Time", "Second Time", "Overall Review")
REVIEW_LABELS = ("主要贡献", "技术优点", "潜在不足", "相关工作定位", "启发与延伸", "适合谁读")
FONT_OPEN = '<font color="#ff0000">'
FONT_CLOSE = "</font>"
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
BACKTICKS = re.compile(r"`+")
HEADING = re.compile(r"^ {0,3}(#{1,6})(?:[ \t]+(.*)|$)")
NUMBERED_HEADING = re.compile(r"([0-9]+)\.([^\s<].*)")
HAN = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\U00020000-\U000323af]")
ITEM = re.compile(r"(Fig|Table|Algorithm)([A-Za-z]*[0-9]+[A-Za-z0-9]*)")
ANCHOR_TAG = re.compile(r"<a\b[^>]*\s+id\s*=", re.IGNORECASE)
ANCHOR = re.compile(r'<a id="([a-z0-9-]+)"></a>')
LOCAL_LINK = re.compile(
    r"(?<!!)\[((?:\\.|[^\[\]\\]|\[[^\[\]]*\])*)\]\(\s*#([^\s()]*)"
    r"""(?:\s+(?:"[^"]*"|'[^']*'|\([^()]*\)))?\s*\)"""
)
TEMPLATE = re.compile(r"<!--|删除本占位说明|删除本说明|按原文填写|用实际英文章节标题")
MATH_TOKEN = re.compile(r"\$+|\\[()\[\]]")
AMOUNT = re.compile(
    r"[0-9]+(?:,[0-9]{3})*(?:\.[0-9]+)?(?:[kKmMbBtT])?"
    r"(?=$|[\s.,;:!?…–—~\-)\]，。；：！？、）])"
)
DISPLAY_END = {"$$": "$$", r"\[": r"\]"}
EMPHASIS_TAG = re.compile(
    r"<(/?)(font|strong|b|em|i|mark)\b(?:[^\"'<>]|\"[^\"]*\"|'[^']*')*>",
    re.IGNORECASE,
)
FONT_COLOR = re.compile(r"""(?:\s)color\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))""", re.IGNORECASE)
EMPHASIS_RUN = re.compile(r"\*+|_+|==")
PAGE_REFERENCE = re.compile(
    r"第\s*\d+(?:\s*[-–—~到至]\s*\d+)?\s*页|共\s*\d+\s*页|页码\s*[:：]?\s*\d+"
    r"|(?<![A-Za-z0-9_])pp?\.\s*\d+(?:\s*[-–—]\s*\d+)?"
    r"|\bpages?\s+\d+(?:\s*[-–—]\s*\d+)?\b|\b\d+\s+pages\b|#page=\d+",
    re.IGNORECASE,
)
SEPARATOR = re.compile(r"\s*:?-+:?\s*")
REVIEW_LABEL = re.compile(
    r"^\s*(?:(?:[-+*]|\d+[.)])\s+)?(?:\*\*|__|<font\b[^>]*>)?"
    r"(" + "|".join(REVIEW_LABELS) + r")(?:</font>|\*\*|__)?\s*[:：]"
)
IMAGE = re.compile(
    r"!\[[^\[\]]*\]\(\s*(<[^>\n]+>|(?:[^()\s]|\([^()\n]*\))*)"
    r"""(?:\s+(?:"[^"]*"|'[^']*'|\([^()]*\)))?\s*\)"""
    r"|!\[\[([^\]]*)\]\]|(<img\b[^>]*>)",
    re.IGNORECASE,
)
IMAGE_SOURCE = re.compile(r"""\ssrc\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))""", re.IGNORECASE)
IMAGE_TAG_START = re.compile(r"<img\b", re.IGNORECASE)
MERMAID_TYPE = re.compile(
    r"(?:flowchart(?:-elk)?|graph|sequenceDiagram|stateDiagram(?:-v2)?"
    r"|classDiagram(?:-v2)?|erDiagram|journey|gantt|pie|quadrantChart|requirementDiagram"
    r"|gitGraph|C4Context|C4Container|C4Component|C4Dynamic|C4Deployment"
    r"|mindmap|timeline|zenuml|sankey-beta|xychart(?:-beta)?|block(?:-beta)?"
    r"|packet(?:-beta)?|architecture-beta|kanban|radar-beta|treemap(?:-beta)?)"
    r"(?=$|\s|;)"
)
MERMAID_SUBGRAPH = re.compile(r"^\s*subgraph\b", re.IGNORECASE)
_MERMAID_INLINE_MATH_LABEL = (
    r'(?:"[^"\n]*\$\$[^"\n]*"|(?:(?!-->|---|==>|===|\.-)[^\n"|\[\]])*\$\$(?:(?!-->|---|==>|===|\.-)[^\n"|\[\]])*)'
)
MERMAID_EDGE_MATH = re.compile(
    rf"(?<![-=])--\s+{_MERMAID_INLINE_MATH_LABEL}\s+(?:--+>|---+)"
    rf"|(?<![-=])==\s+{_MERMAID_INLINE_MATH_LABEL}\s+(?:==+>|===+)"
    rf"|-\.\s+{_MERMAID_INLINE_MATH_LABEL}\s+(?:\.-+>|\.-+)"
    r"|(?:--+>|---+|==+>|===+|-\.+->|-\.+-|--[ox]|==[ox]|-\.-[ox]|~~~)\s*\|[^|\n]*\$\$[^|\n]*\|"
)
MERMAID_SINGLE_DOLLAR = re.compile(
    r"(?<!\$)\$(?!\$)(?![0-9]+(?:,[0-9]{3})*(?:\.[0-9]+)?(?:[kKmMbBtT])?(?:$|[\s.,;:!?)\]]))"
    r"[^$\n]+(?<!\$)\$(?!\$)"
)


@dataclass(frozen=True)
class Issue:
    line: int
    col: int
    rule_id: str
    severity: str
    message: str


@dataclass(frozen=True)
class MathSpan:
    start: int
    end: int
    opener: str
    closer: str


@dataclass
class Line:
    raw: str
    kind: str = "text"
    code: list[tuple[int, int]] = field(default_factory=list)
    math: list[MathSpan] = field(default_factory=list)
    heading: tuple[int, str] | None = None

    @property
    def without_code(self) -> str:
        return mask(self.raw, self.code)

    @property
    def prose(self) -> str:
        hidden = self.code + [(span.start, span.end) for span in self.math]
        return mask(self.raw, hidden, "\ufffc")

    @property
    def blank(self) -> bool:
        return self.kind == "text" and not self.raw.strip()

    @property
    def anchor(self) -> bool:
        return self.kind == "text" and bool(ANCHOR_TAG.search(self.prose))


def escaped(text: str, index: int) -> bool:
    start = index
    while start and text[start - 1] == "\\":
        start -= 1
    return (index - start) % 2 == 1


def mask(text: str, ranges: list[tuple[int, int]], fill: str = " ") -> str:
    chars = list(text)
    for start, end in ranges:
        chars[start:end] = fill * (end - start)
    return "".join(chars)


def put_inline_code(lines: list[Line]) -> None:
    """Mask exact-length backtick pairs, including pairs spanning soft line breaks."""
    offsets = [0]
    for line in lines:
        offsets.append(offsets[-1] + len(line.raw) + 1)
    source = "\n".join(line.raw for line in lines)
    runs = list(BACKTICKS.finditer(source))
    next_run = {}
    closing = {}
    for index in range(len(runs) - 1, -1, -1):
        length = len(runs[index][0])
        closing[index] = next_run.get(length)
        next_run[length] = index
    index = 0
    while index < len(runs):
        start = runs[index].start()
        close = closing[index]
        if close is None or escaped(source, start):
            index += 1
            continue
        end = runs[close].end()
        first = bisect_right(offsets, start) - 1
        last = bisect_left(offsets, end) - 1
        for row in range(first, last + 1):
            left = max(0, start - offsets[row])
            right = min(len(lines[row].raw), end - offsets[row])
            lines[row].code.append((left, right))
        index = close + 1


def put_inline_math(line: Line, row: int, mode: str, issues: list[Issue]) -> None:
    source = line.without_code
    tokens = [
        token for token in MATH_TOKEN.finditer(source)
        if not escaped(source, token.start())
    ]
    index = 0
    while index < len(tokens):
        token = tokens[index]
        value = token[0]
        start = token.start()
        following = tokens[index + 1] if index + 1 < len(tokens) else None
        if value == "$":
            amount = AMOUNT.match(source, token.end())
            end = following.start() if following else len(source)
            closes = (
                following is not None
                and following[0] == "$"
                and not AMOUNT.match(source, following.end())
                and bool(source[token.end():end].strip())
            )
            if amount:
                if not closes:
                    index += 1
                    continue
                after = source[following.end():following.end() + 1]
                next_token = tokens[index + 2] if index + 2 < len(tokens) else None
                # Brackets after a numeric formula can also start ordinary prose.
                starts_formula = (
                    re.match(r"[A-Za-z0-9]", after)
                    or (source[end - 1].isspace() and after and not after.isspace())
                    or (
                        after in {"\\", "(", "[", "{"}
                        and next_token is not None
                        and next_token[0] == "$"
                        and not source[next_token.start() - 1].isspace()
                    )
                )
                if starts_formula:
                    index += 1
                    continue
            if closes:
                line.math.append(MathSpan(start, following.end(), "$", "$"))
                if mode == "chat":
                    issues.append(Issue(row, start + 1, "R06", "error", r"Use \( ... \) for chat inline math."))
                index += 2
                continue
            message = "Inline dollar math must close on the same line."
        elif value == r"\(" and following is not None and following[0] == r"\)":
            line.math.append(MathSpan(start, following.end(), r"\(", r"\)"))
            if mode == "file":
                issues.append(Issue(row, start + 1, "R06", "error", "Use $ ... $ for file inline math."))
            index += 2
            continue
        elif value in {r"\(", r"\)"}:
            message = r"Inline chat math requires paired \( and \) on the same line."
        else:
            message = "Display math delimiters must be paired on separate lines."
        if value.startswith("$"):
            line.math.append(MathSpan(start, token.end(), value, ""))
        issues.append(Issue(row, start + 1, "R06", "error", message))
        index += 1


def fence_at(line: Line) -> re.Match[str] | None:
    match = FENCE.fullmatch(line.raw)
    if match and match[1][0] == "`" and "`" in match[2]:
        return None
    return match


def scan_inline_code_run(lines: list[Line], start: int) -> int:
    """Find inline code before treating a standalone math marker as a block."""
    end = start
    has_backticks = False
    while end < len(lines):
        line = lines[end]
        if line.blank or fence_at(line):
            break
        if line.raw.strip() in DISPLAY_END and not has_backticks:
            break
        has_backticks = has_backticks or "`" in line.raw
        line.code.clear()
        end += 1
    put_inline_code(lines[start:end])
    return end


def lex(lines: list[Line], mode: str) -> list[Issue]:
    """Assign block types before scanning inline code and math."""
    issues = []
    code_fence = None
    display = None
    inline_code_end = 0
    for index, line in enumerate(lines):
        fence = FENCE.fullmatch(line.raw)
        stripped = line.raw.strip()
        if code_fence is not None:
            marker, language, start = code_fence
            line.kind = "code"
            if (
                fence and fence[1][0] == marker[0] and len(fence[1]) >= len(marker)
                and not fence[2].strip()
            ):
                if language == "mermaid":
                    check_mermaid(lines, start, index, issues)
                code_fence = None
                inline_code_end = index + 1
            continue
        if display is not None:
            expected_end, start = display
            if stripped == expected_end:
                line.kind = "display-delimiter"
                display = None
                inline_code_end = index + 1
            else:
                line.kind = "display"
            continue
        elif fence := fence_at(line):
            line.kind = "code"
            info = fence[2].strip().split(maxsplit=1)
            language = info[0].lower() if info else ""
            code_fence = fence[1], language, index
            if language in {"latex", "tex", "math"}:
                issues.append(Issue(index + 1, 1, "R06", "error", "Use math delimiters in place of a math code fence."))
            continue
        if index >= inline_code_end:
            line.code.clear()
            inline_code_end = scan_inline_code_run(lines, index)
        if stripped in DISPLAY_END and not line.code:
            line.kind = "display-delimiter"
            display = DISPLAY_END[stripped], index
            if (stripped == "$$") != (mode == "file"):
                message = "Use $$ in file mode." if mode == "file" else r"Use \[ and \] in chat mode."
                issues.append(Issue(index + 1, 1, "R06", "error", message))
            continue
        put_inline_math(line, index + 1, mode, issues)
        heading = HEADING.fullmatch(line.raw)
        if heading and not any(left <= heading.start(1) < right for left, right in line.code):
            line.heading = len(heading[1]), (heading[2] or "").rstrip()
    if code_fence is not None:
        _, language, start = code_fence
        rule = "R11" if language == "mermaid" else "R06"
        issues.append(Issue(start + 1, 1, rule, "error", "Unclosed code fence."))
    if display is not None:
        expected_end, start = display
        issues.append(Issue(start + 1, 1, "R06", "error", f"Unclosed display math, expected {expected_end}."))
    return issues


def check_mermaid(lines: list[Line], start: int, end: int, issues: list[Issue]) -> None:
    diagram_found = False
    for index in range(start + 1, end):
        content = lines[index].raw.strip()
        if not content or content.startswith("%%"):
            continue
        if not diagram_found:
            diagram_found = True
            if not MERMAID_TYPE.match(content):
                issues.append(Issue(index + 1, 1, "R11", "error", "Expected a Mermaid diagram type."))
                return
            continue
        if match := MERMAID_SINGLE_DOLLAR.search(lines[index].raw):
            issues.append(Issue(
                index + 1, match.start() + 1, "R11", "error",
                "Use $$ ... $$ instead of single $ for LaTeX math inside Mermaid.",
            ))
        edge_match = MERMAID_EDGE_MATH.search(lines[index].raw)
        if (MERMAID_SUBGRAPH.match(lines[index].raw) and "$$" in content) or edge_match:
            issues.append(Issue(
                index + 1, (edge_match.start() + 1) if edge_match else 1, "R11", "warning",
                "Avoid $$ ... $$ math in Mermaid subgraph titles or edge labels.",
            ))
    if not diagram_found:
        issues.append(Issue(start + 1, 1, "R11", "error", "Mermaid block is missing a diagram type."))


def unwrap_heading(text: str) -> tuple[str, bool]:
    if text.startswith(FONT_OPEN) and text.endswith(FONT_CLOSE):
        return text[len(FONT_OPEN):-len(FONT_CLOSE)], True
    return text, False


def match_item_heading(line: Line) -> tuple[re.Match[str] | None, bool]:
    if not line.heading or line.heading[0] != 4:
        return None, False
    text = line.heading[1]
    content, red = unwrap_heading(text)
    if not content.endswith(":") or line.raw.rstrip() != f"#### {text}":
        return None, red
    return ITEM.fullmatch(content[:-1]), red


def check_structure(
    lines: list[Line], final: bool, skipped: set[str], issues: list[Issue]
) -> tuple[dict[int, str], int | None]:
    title = lines[0].heading if lines else None
    if (
        not title or title[0] != 1 or not title[1] or title[1] in GROUPS
        or lines[0].raw.rstrip() != f"# {title[1]}"
    ):
        issues.append(Issue(1, 1, "R01", "error", "The first line must be the paper title as an H1 heading."))
    latest = -1
    seen = set()
    sequence = 1
    review = None
    items = {}
    red_figures = 0
    for index, line in enumerate(lines):
        if index > 0 and latest == -1 and not line.blank and line.heading not in [(1, group) for group in GROUPS]:
            issues.append(Issue(index + 1, 1, "R01", "error", "Only blank lines may precede the first reading group."))
        if line.kind == "text":
            for match in TEMPLATE.finditer(line.prose):
                issues.append(Issue(index + 1, match.start() + 1, "R01", "error", "Remove the HTML comment or template placeholder."))
        if not line.heading:
            continue
        level, text = line.heading
        if level == 1 and index > 0:
            if text not in GROUPS or GROUPS.index(text) <= latest or line.raw.rstrip() != f"# {text}":
                issues.append(Issue(index + 1, 1, "R02", "error", "Use each fixed reading group at most once and in the prescribed order."))
            if text in GROUPS:
                seen.add(text)
                latest = max(latest, GROUPS.index(text))
                sequence = 1
                if text == GROUPS[-1]:
                    review = index
        elif level in {3, 5, 6}:
            issues.append(Issue(index + 1, 1, "R03", "error", "H3, H5 and H6 headings are forbidden."))
        elif level == 2 and latest in {0, 1}:
            content, _ = unwrap_heading(text)
            match = NUMBERED_HEADING.fullmatch(content)
            if (
                not match or match[1] != str(sequence) or HAN.search(content)
                or line.raw.rstrip() != f"## {text}"
                or re.search(r"</?font\b", content, re.IGNORECASE)
            ):
                issues.append(Issue(index + 1, 1, "R03", "error", f"Expected English H2 heading {sequence}.Title, optionally wrapped in red."))
            sequence += 1
        elif level == 2 and latest == 2:
            issues.append(Issue(index + 1, 1, "R03", "warning", "Use the standard labels under Overall Review."))
        elif level == 4:
            match, red = match_item_heading(line)
            if not match:
                issues.append(Issue(index + 1, 1, "R04", "error", "Use only a Fig, Table or Algorithm ID followed by a colon as the H4 heading."))
                continue
            items[index] = match[0].lower()
            if red and match[1] in {"Fig", "Table"}:
                red_figures += 1
                if red_figures > 1:
                    issues.append(Issue(index + 1, 1, "R04", "error", "At most one Fig or Table heading may be red."))
    if final:
        for group in GROUPS:
            if group not in seen and group not in skipped:
                issues.append(Issue(1, 1, "R02", "error", f"Missing reading group: {group}."))
    return items, review


def matches_anchor(anchor: str, item: str) -> bool:
    base, _, suffix = anchor.partition("-")
    if base == item:
        return not anchor.endswith("-")
    # FigA1 can use fig1-appendix when the appendix letter is carried by the suffix.
    return bool(
        suffix in {"appendix", "supp"}
        and re.sub(r"^(fig|table|algorithm)[as](?=\d)", r"\1", item) == base
    )


def check_navigation(lines: list[Line], items: dict[int, str], issues: list[Issue]) -> None:
    anchors = {}
    links = []
    for index, line in enumerate(lines):
        if line.kind != "text":
            continue
        source = line.prose
        tag = ANCHOR_TAG.search(source)
        if tag:
            anchor = ANCHOR.fullmatch(line.raw)
            item = items.get(index + 1)
            if not anchor:
                issues.append(Issue(index + 1, tag.start() + 1, "R05", "error", "Use a standalone <a id=\"...\"></a> with a lowercase ID."))
            else:
                anchor_id = anchor[1]
                if anchor_id in anchors:
                    issues.append(Issue(index + 1, 1, "R05", "error", f"Duplicate anchor: {anchor_id}."))
                anchors[anchor_id] = item
                if not item or not matches_anchor(anchor_id, item):
                    issues.append(Issue(index + 1, 1, "R05", "error", "An anchor must directly precede its matching H4 heading."))
        links.extend(
            (index, link) for link in LOCAL_LINK.finditer(source)
            if not escaped(source, link.start())
        )
    for index, link in links:
        item = anchors.get(link[2])
        if item is None:
            issues.append(Issue(index + 1, link.start() + 1, "R05", "error", f"Link has no matching H4 anchor: #{link[2]}."))
        elif any(match[0].lower() != item for match in ITEM.finditer(link[1])):
            issues.append(Issue(index + 1, link.start() + 1, "R05", "error", "Link label and target heading have different IDs."))


def pipe_positions(text: str) -> list[int]:
    return [index for index, char in enumerate(text) if char == "|" and not escaped(text, index)]


def cells(text: str) -> list[str]:
    pipes = pipe_positions(text)
    starts = [0, *(position + 1 for position in pipes)]
    ends = [*pipes, len(text)]
    fields = [text[start:end] for start, end in zip(starts, ends)]
    if len(fields) > 1 and not fields[0].strip():
        fields.pop(0)
    if len(fields) > 1 and not fields[-1].strip():
        fields.pop()
    return fields


def find_tables(lines: list[Line], issues: list[Issue]) -> dict[int, int]:
    def eligible(line: Line) -> bool:
        return line.kind == "text" and not (line.blank or line.heading or line.anchor)

    def table_source(line: Line) -> str:
        return mask(line.raw, line.code, "\ufffc")

    tables = {}
    index = 1
    while index < len(lines):
        header, separator = lines[index - 1:index + 1]
        if not (eligible(header) and eligible(separator)):
            index += 1
            continue
        fields = cells(table_source(separator))
        if (
            not (pipe_positions(table_source(header)) or pipe_positions(table_source(separator)))
            or not all(SEPARATOR.fullmatch(cell) for cell in fields)
        ):
            index += 1
            continue
        start = index - 1
        end = index + 1
        cols = len(cells(table_source(header)))
        while end < len(lines) and eligible(lines[end]) and pipe_positions(table_source(lines[end])):
            end += 1
        tables[start] = end - 1
        for row in range(start, end):
            line = lines[row]
            source = table_source(line)
            if len(cells(source)) != cols:
                issues.append(Issue(row + 1, 1, "R07", "error", f"Expected {cols} table columns."))
            for span in line.math:
                if span.closer:
                    for position in pipe_positions(source[span.start:span.end]):
                        issues.append(Issue(
                            row + 1, span.start + position + 1, "R07", "error",
                            r"Use \mid, \lvert, \rvert, \lVert or \rVert in place of a bare math pipe.",
                        ))
        index = end + 1
    return tables


def check_emphasis(lines: list[Line], mode: str, issues: list[Issue]) -> None:
    offsets = [0]
    formulas = []
    for line in lines:
        if line.kind == "display-delimiter":
            formulas.append(offsets[-1] + len(line.raw) - len(line.raw.lstrip()))
        formulas.extend(offsets[-1] + span.start for span in line.math)
        offsets.append(offsets[-1] + len(line.raw) + 1)

    def reject_math(first: int, last: int) -> None:
        index = bisect_left(formulas, first)
        if index < len(formulas) and formulas[index] < last:
            position = formulas[index]
            row = bisect_right(offsets, position) - 1
            issues.append(Issue(
                row + 1, position - offsets[row] + 1, "R08", "error",
                "Keep math outside all emphasis markers.",
            ))

    tags: dict[str, list[tuple[int, int]]] = {}
    markdown: dict[str, list[tuple[int, int]]] = {}
    for row, line in enumerate(lines):
        if line.blank or line.heading or line.kind == "code" or line.anchor:
            markdown.clear()
        if line.kind not in {"text", "display-delimiter"}:
            continue
        if line.kind == "display-delimiter":
            continue
        source = mask(
            line.raw, line.code + [(span.start, span.end) for span in line.math], "\ufffc"
        )
        for match in re.finditer(r"[★⭐☆]|^>\s*\[!\w+\]", line.prose):
            issues.append(Issue(row + 1, match.start() + 1, "R08", "error", "Remove the emphasis star or callout."))
        for match in EMPHASIS_TAG.finditer(source):
            if escaped(source, match.start()):
                continue
            tag = match[2].lower()
            stack = tags.setdefault(tag, [])
            if match[1]:
                if stack:
                    opener, _ = stack.pop()
                    reject_math(opener, offsets[row] + match.start())
                elif tag == "font":
                    issues.append(Issue(row + 1, match.start() + 1, "R08", "error", "Closing font tag has no opener."))
                continue
            if tag == "font":
                color = FONT_COLOR.search(match[0])
                value = next((value for value in color.groups() if value is not None), "") if color else ""
                if value != "#ff0000" or mode == "chat":
                    message = "Font color must be #ff0000." if mode == "file" else "Omit font tags in chat."
                    issues.append(Issue(row + 1, match.start() + 1, "R08", "error", message))
            stack.append((offsets[row] + match.end(), match.start()))
        source = EMPHASIS_TAG.sub(lambda match: " " * len(match[0]), source)
        math_starts = {span.start for span in line.math}
        for match in EMPHASIS_RUN.finditer(source):
            start, end = match.span()
            if escaped(source, start):
                continue
            marker = match[0][0]
            before = source[start - 1] if start else " "
            after = source[end] if end < len(source) else " "
            before_punct = unicodedata.category(before)[0] in {"P", "S"} and before != "\ufffc"
            after_punct = unicodedata.category(after)[0] in {"P", "S"} and after != "\ufffc"
            opens = not after.isspace() and (not after_punct or before.isspace() or before_punct)
            closes = not before.isspace() and (not before_punct or after.isspace() or after_punct)
            if marker == "_":
                opens, closes = (
                    opens and (not closes or before_punct),
                    closes and (not opens or after_punct),
                )
            elif marker == "=":
                opens = closes = True
            stack = markdown.setdefault(marker, [])
            position = offsets[row] + start
            remaining = end - start
            # A formula can immediately follow a label ending in punctuation.
            if closes or (before_punct and end in math_starts):
                while remaining and stack:
                    for index in range(len(stack) - 1, -1, -1):
                        opener, width = stack[index]
                        # A compound run can close nested bold and italic spans.
                        if width == remaining or max(width, remaining) >= 3:
                            break
                    else:
                        break
                    del stack[index:]
                    reject_math(opener, position)
                    if width > remaining:
                        stack.append((opener, width - remaining))
                    remaining -= min(width, remaining)
            if opens and remaining:
                stack.append((offsets[row] + end, remaining))
    for end, start in tags.get("font", []):
        row = bisect_right(offsets, end - 1) - 1
        issues.append(Issue(row + 1, start + 1, "R08", "error", "Font tag must close."))


def check_spacing(lines: list[Line], tables: dict[int, int], issues: list[Issue]) -> None:
    previous = None
    end = -1
    section = None
    index = 0
    while index < len(lines):
        line = lines[index]
        if line.blank:
            if index and lines[index - 1].blank:
                issues.append(Issue(index + 1, 1, "R09", "error", "Collapse consecutive blank lines."))
            index += 1
            continue
        level = line.heading[0] if line.heading else None
        if index in tables:
            kind = "table"
        elif level:
            kind = f"h{level}"
        elif line.anchor:
            kind = "anchor"
        else:
            kind = line.kind
        gap = index - end - 1
        expected = None
        message = ""
        if previous == "anchor":
            expected, message = 0, "An anchor and its H4 heading must touch."
        elif kind == "table":
            expected, message = 1, "Leave one blank line before a Markdown table."
        elif previous == "table":
            compact_end = kind in {"h1", "h2"} and section == "h4"
            expected = 0 if kind in {"anchor", "h4"} or compact_end else 1
            message = "Leave the correct blank-line boundary after the Markdown table."
        elif previous == "h1":
            if gap == 0:
                issues.append(Issue(index + 1, 1, "R09", "warning", "Leave one blank line after an H1 heading."))
        elif section == "h2" and level in {1, 2}:
            expected, message = 1, "Leave one blank line after an ordinary H2 section."
        elif section in {"h2", "h4"}:
            expected, message = 0, "Use compact spacing within a section and after an H4 entry."
        if expected is not None and expected != gap:
            issues.append(Issue(index + 1, 1, "R09", "error", message))
        if level in {1, 2, 4}:
            section = kind
        previous = kind
        if kind == "table":
            end = tables[index]
        elif kind in {"code", "display-delimiter"}:
            end = index
            while end + 1 < len(lines) and lines[end + 1].kind in {kind, "display"}:
                end += 1
        else:
            end = index
        index = end + 1


def check_page_references(lines: list[Line], issues: list[Issue]) -> None:
    for row, line in enumerate(lines, 1):
        if line.kind == "text":
            for match in PAGE_REFERENCE.finditer(line.prose):
                issues.append(Issue(row, match.start() + 1, "R10", "error", "Use a section, figure or equation ID in place of a page reference."))


SELF_DRAWN = re.compile(r"self[\s-]*drawn|own\s+diagram|自绘|自行绘制|手绘|重新绘制", re.IGNORECASE)
SOURCE_IMAGE = re.compile(r"screen[\s_-]*shot|original[\s_-]*(?:paper|figure)|原论文|原图|截图|裁剪", re.IGNORECASE)


def local_diagram(path: str) -> bool:
    return (
        path.lower().endswith((".svg", ".png"))
        and not re.match(r"(?:[a-z][a-z0-9+.-]*:|[/\\]{2})", path, re.IGNORECASE)
    )


def check_images(lines: list[Line], allow_diagram: bool, issues: list[Issue]) -> None:
    for row, line in enumerate(lines, 1):
        if line.kind != "text":
            continue
        source = line.prose
        complete_tags = set()
        for match in IMAGE.finditer(source):
            if escaped(source, match.start()):
                continue
            path = match[1] or (match[2] or "").split("|", 1)[0]
            if match[3]:
                complete_tags.add(match.start())
                src = IMAGE_SOURCE.search(match[3])
                if src:
                    path = next(value for value in src.groups() if value is not None)
            path = path.strip().removeprefix("<").removesuffix(">")
            if local_diagram(path) and not SOURCE_IMAGE.search(match[0]):
                if allow_diagram:
                    continue
                if SELF_DRAWN.search(match[0]):
                    issues.append(Issue(row, match.start() + 1, "R11", "warning", "Use Mermaid where available for a local self-drawn diagram."))
                    continue
            issues.append(Issue(row, match.start() + 1, "R11", "error", "Embedded images are prohibited."))
        for match in IMAGE_TAG_START.finditer(source):
            if match.start() not in complete_tags and not escaped(source, match.start()):
                issues.append(Issue(row, match.start() + 1, "R11", "error", "Embedded images are prohibited."))


def check_review(lines: list[Line], start: int, final: bool, issues: list[Issue]) -> None:
    labels = set()
    for line in lines[start + 1:]:
        if line.heading and line.heading[0] == 1:
            break
        if line.kind == "text":
            match = REVIEW_LABEL.match(line.prose)
            if match:
                labels.add(match[1])
    missing = [label for label in REVIEW_LABELS if label not in labels]
    if missing:
        issues.append(Issue(
            start + 1, 1, "R11", "error" if final else "warning",
            f"Missing Overall Review labels: {', '.join(missing)}.",
        ))


def parse_lines(content: str) -> list[Line]:
    if not content:
        return []
    return [Line(line) for line in content.removesuffix("\n").split("\n")]


def reading_entities(lines: list[Line]) -> tuple[set[str], set[str]]:
    """Find visible H4 item IDs and explicit anchors in already parsed lines."""
    headings = set()
    anchors = set()
    in_comment = False
    for line in lines:
        if line.kind != "text":
            continue
        prose = line.prose
        comment_markers = re.findall(r"<!--|-->", prose)
        if in_comment or comment_markers:
            for marker in comment_markers:
                in_comment = marker == "<!--"
            continue
        heading, _ = match_item_heading(line)
        if heading:
            headings.add(heading[0])
        if anchor := ANCHOR.fullmatch(prose):
            anchors.add(anchor[1])
    return headings, anchors


def extract_entities(content: str) -> tuple[set[str], set[str]]:
    """Apply the same lexical rules to reading state coverage checks."""
    lines = parse_lines(content)
    lex(lines, "file")
    return reading_entities(lines)


def validate(
    content: str,
    mode: str,
    final: bool,
    skipped: set[str],
    allow_diagram: bool,
    *,
    path: Path | None = None,
    state: dict | None = None,
) -> list[Issue]:
    lines = parse_lines(content)
    issues = lex(lines, mode)
    if state is not None:
        skipped = skipped | set(state["skipped_groups"])
        check_state(state, path, lines, mode, final, issues)
    if mode == "file":
        items, review = check_structure(lines, final, skipped, issues)
        check_navigation(lines, items, issues)
        tables = find_tables(lines, issues)
        check_spacing(lines, tables, issues)
        if review is not None:
            check_review(lines, review, final, issues)
        check_images(lines, allow_diagram, issues)
    check_emphasis(lines, mode, issues)
    check_page_references(lines, issues)
    return sorted(set(issues), key=lambda issue: (issue.line, issue.col, issue.rule_id, issue.message))


LINK_DESTINATION = re.compile(r'\]\((?:\\.|[^()\\]|\([^()]*\))*\)|<[a-zA-Z][^>]*>')


def convert_inline_math(line: Line) -> str:
    source = line.raw
    destinations = [match.span() for match in LINK_DESTINATION.finditer(line.without_code)]
    result = source
    for span in reversed(line.math):
        if span.opener != r"\(":
            continue
        if any(
            start < span.end and end > span.start
            for start, end in line.code + destinations
        ):
            continue
        formula = source[span.start + 2:span.end - 2]
        if not formula.strip():
            continue
        result = result[:span.start] + "$" + formula + "$" + result[span.end:]
    if result == source:
        return source

    # The new dollar signs must still delimit the original formulas in context.
    rewritten = Line(result)
    put_inline_code([rewritten])
    put_inline_math(rewritten, 1, "file", [])
    original_content = [math_content(source, span) for span in line.math]
    if [math_content(result, span) for span in rewritten.math] != original_content:
        return source
    return result


def math_content(source: str, span: MathSpan) -> str | None:
    if not span.closer:
        return None
    return source[span.start + len(span.opener):span.end - len(span.closer)]


def fix_content(raw: str, content: str, mode: str) -> str:
    lines = parse_lines(content)
    lex(lines, mode)
    delimiters = [index for index, line in enumerate(lines) if line.kind == "display-delimiter"]
    convert_display = {
        index for index in delimiters[:len(delimiters) // 2 * 2]
        if lines[index].raw.strip() in {r"\[", r"\]"}
    }
    newlines = re.findall(r"\r\n|[\r\n]", raw)
    result = []
    previous_blank = False
    for index, line in enumerate(lines):
        text = line.raw
        if line.blank and previous_blank:
            continue
        if mode == "file" and index in convert_display:
            text = text.replace(r"\[", "$$", 1).replace(r"\]", "$$", 1)
        if line.kind == "text":
            if mode == "file":
                text = convert_inline_math(line)
            # Preserve whitespace inside multiline code spans and Markdown hard breaks.
            if not any(end == len(line.raw) for _, end in line.code):
                stripped = text.rstrip(" \t")
                if stripped and text.endswith("  "):
                    stripped += "  "
                text = stripped
        ending = newlines[index] if index < len(newlines) else ""
        result.append((text, ending))
        previous_blank = line.blank
    if result and not content.endswith("\n"):
        result[-1] = (result[-1][0], "")
    return "".join(text + ending for text, ending in result)


def write_repaired(path: Path, content: str) -> None:
    """Replace the file only after the complete repaired text has been written."""
    destination = path.resolve(strict=True)
    temp = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="", dir=destination.parent, delete=False
        ) as output:
            temp = Path(output.name)
            output.write(content)
        shutil.copymode(destination, temp)
        temp.replace(destination)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--mode", choices=("file", "chat"), default="file")
    parser.add_argument("--final", action="store_true", help="Require all groups and review labels.")
    parser.add_argument("--allow-skipped", action="append", default=[], metavar="GROUP")
    parser.add_argument("--allow-diagram-img", action="store_true", help="Allow a local SVG/PNG self-drawn diagram.")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--fix", action="store_true", help="Apply deterministic formatting repairs.")
    parser.add_argument("--state", type=Path, help="Check coverage against a reading-state sidecar.")
    args = parser.parse_args(argv)
    args.allow_skipped = {group.strip() for value in args.allow_skipped for group in value.split(",")}
    invalid = args.allow_skipped.difference(GROUPS)
    if invalid:
        parser.error(f"invalid --allow-skipped value: {', '.join(repr(group) for group in sorted(invalid))}")
    return args


def check_state(
    state: dict,
    path: Path | None,
    lines: list[Line],
    mode: str,
    final: bool,
    issues: list[Issue],
) -> None:
    from reading_state import check_coverage

    is_file = mode == "file"
    try:
        result = check_coverage(
            state, path, final=final, validator=True,
            entities=reading_entities(lines) if is_file else None,
            verify_entities=is_file,
        )
    except (OSError, ValueError, RuntimeError) as error:
        issues.append(Issue(1, 1, "R12", "error", f"Cannot check reading-state coverage: {error}"))
    else:
        issues.extend(Issue(1, 1, "R12", "error", message) for message in result["errors"])
        issues.extend(Issue(1, 1, "R12", "warning", message) for message in result["warnings"])


def load_sidecar(state_path: Path, path: Path) -> dict:
    from reading_state import load_state

    state = load_state(state_path, minimal=True)
    recorded_path = Path(state["reading_md_path"]).resolve()
    actual_path = path.resolve()
    if recorded_path != actual_path:
        raise ValueError(f"Sidecar reading_md_path is {recorded_path}, not {actual_path}.")
    return state


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    path = args.path
    state = None
    state_issue = None
    try:
        with path.open(encoding="utf-8-sig", newline="") as source:
            raw = source.read()
        content = re.sub(r"\r\n?", "\n", raw)
        if args.state is not None:
            try:
                state = load_sidecar(args.state, path)
            except (OSError, ValueError, RuntimeError) as error:
                state_issue = Issue(1, 1, "R12", "error", f"Cannot load reading state {args.state}: {error}")
        if args.fix and state_issue is None:
            repaired = fix_content(raw, content, args.mode)
            if repaired != raw:
                write_repaired(path, repaired)
                content = re.sub(r"\r\n?", "\n", repaired)
    except (OSError, UnicodeError) as error:
        print(f"{path}: {error}", file=sys.stderr)
        return 2

    issues = validate(
        content, args.mode, args.final, args.allow_skipped, args.allow_diagram_img,
        path=path, state=state,
    )
    if state_issue is not None:
        issues.insert(0, state_issue)
    error_count = sum(issue.severity == "error" for issue in issues)
    warning_count = len(issues) - error_count
    if args.format == "json":
        print(json.dumps({
            "path": str(path),
            "mode": args.mode,
            "ok": error_count == 0,
            "error_count": error_count,
            "warning_count": warning_count,
            "issues": [asdict(issue) for issue in issues],
        }, indent=2))
    else:
        for issue in issues:
            print(f"{path}:{issue.line}:{issue.col} [{issue.rule_id}] {issue.severity}: {issue.message}")
        print(f"{path}: {error_count} error(s), {warning_count} warning(s)")
    return int(error_count != 0)


if __name__ == "__main__":
    for output in (sys.stdout, sys.stderr):
        output.reconfigure(errors="backslashreplace")
    sys.exit(main())
