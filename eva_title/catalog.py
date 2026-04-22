from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

from .models import LayoutMetadata

BUNDLED_LAYOUTS_PATH = (
    Path(__file__).resolve().parent / "browser_assets" / "layouts.js"
)
EXCLUDED_STYLE_IDS = {"e25-2"}


def _resolve_layouts_path() -> Path:
    if BUNDLED_LAYOUTS_PATH.exists():
        return BUNDLED_LAYOUTS_PATH
    raise FileNotFoundError("Could not find bundled browser_assets/layouts.js")


def _read_layouts_source() -> str:
    return _resolve_layouts_path().read_text(encoding="utf-8")


def _find_matching(text: str, start: int, open_char: str, close_char: str) -> int:
    depth = 0
    in_string: str | None = None
    in_line_comment = False
    in_block_comment = False
    escaped = False
    idx = start

    while idx < len(text):
        char = text[idx]
        nxt = text[idx + 1] if idx + 1 < len(text) else ""

        if in_line_comment:
            if char == "\n":
                in_line_comment = False
        elif in_block_comment:
            if char == "*" and nxt == "/":
                in_block_comment = False
                idx += 1
        elif in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == in_string:
                in_string = None
        else:
            if char in {"'", '"', "`"}:
                in_string = char
            elif char == "/" and nxt == "/":
                in_line_comment = True
                idx += 1
            elif char == "/" and nxt == "*":
                in_block_comment = True
                idx += 1
            elif char == open_char:
                depth += 1
            elif char == close_char:
                depth -= 1
                if depth == 0:
                    return idx
        idx += 1

    raise ValueError(f"Unmatched {open_char}{close_char} starting at {start}")


def _extract_top_level_objects(array_text: str) -> list[str]:
    objects: list[str] = []
    idx = 0
    in_string: str | None = None
    in_line_comment = False
    in_block_comment = False
    escaped = False

    while idx < len(array_text):
        char = array_text[idx]
        nxt = array_text[idx + 1] if idx + 1 < len(array_text) else ""

        if in_line_comment:
            if char == "\n":
                in_line_comment = False
        elif in_block_comment:
            if char == "*" and nxt == "/":
                in_block_comment = False
                idx += 1
        elif in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == in_string:
                in_string = None
        else:
            if char in {"'", '"', "`"}:
                in_string = char
            elif char == "/" and nxt == "/":
                in_line_comment = True
                idx += 1
            elif char == "/" and nxt == "*":
                in_block_comment = True
                idx += 1
            elif char == "{":
                end = _find_matching(array_text, idx, "{", "}")
                objects.append(array_text[idx : end + 1])
                idx = end
        idx += 1

    return objects


def _extract_array_text(layout_text: str, name: str) -> str:
    match = re.search(rf"{re.escape(name)}\s*:\s*\[", layout_text)
    if not match:
        return ""
    start = match.end() - 1
    end = _find_matching(layout_text, start, "[", "]")
    return layout_text[start + 1 : end]


def _extract_object_text(layout_text: str, name: str) -> str:
    match = re.search(rf"{re.escape(name)}\s*:\s*\{{", layout_text)
    if not match:
        return ""
    start = match.end() - 1
    end = _find_matching(layout_text, start, "{", "}")
    return layout_text[start + 1 : end]


def _parse_layout(layout_text: str) -> tuple[str, LayoutMetadata]:
    header_limit = layout_text.find("make:")
    header_text = layout_text if header_limit == -1 else layout_text[:header_limit]

    style_match = re.search(r"id\s*:\s*'([^']+)'", header_text)
    title_match = re.search(r"title\s*:\s*'([^']+)'", header_text)
    if not style_match or not title_match:
        raise ValueError("Failed to parse layout header")

    style_id = style_match.group(1)
    title = title_match.group(1)

    placeholders: list[str] = []
    has_tab_input = False
    for input_text in _extract_top_level_objects(_extract_array_text(header_text, "inputs")):
        type_match = re.search(r"type\s*:\s*'([^']+)'", input_text)
        input_type = type_match.group(1) if type_match else "text"
        if input_type == "tab":
            has_tab_input = True
            continue

        placeholder_match = re.search(r"placeholder\s*:\s*'([^']*)'", input_text)
        placeholders.append(placeholder_match.group(1) if placeholder_match else "")

    config_text = _extract_object_text(header_text, "config")
    plan_match = re.search(r"plan\s*:\s*'([^']+)'", config_text)
    default_plan = plan_match.group(1) if plan_match else None

    metadata = LayoutMetadata(
        style_id=style_id,
        title=title,
        placeholders=tuple(placeholders),
        text_input_count=len(placeholders),
        default_plan=default_plan,
    )
    return ("__exclude__" if has_tab_input else style_id), metadata


@lru_cache(maxsize=1)
def _load_all_layouts() -> tuple[dict[str, LayoutMetadata], set[str]]:
    source = _read_layouts_source()
    start = source.index("[", source.index("const layouts"))
    end = _find_matching(source, start, "[", "]")
    body = source[start + 1 : end]

    all_ids: set[str] = set()
    supported: dict[str, LayoutMetadata] = {}
    for layout_text in _extract_top_level_objects(body):
        style_id, metadata = _parse_layout(layout_text)
        all_ids.add(metadata.style_id)
        if style_id == "__exclude__":
            continue
        if metadata.style_id in EXCLUDED_STYLE_IDS:
            continue
        supported[metadata.style_id] = metadata
    return supported, all_ids


def load_layout_catalog() -> dict[str, LayoutMetadata]:
    supported, _ = _load_all_layouts()
    return dict(supported)


def load_all_layout_ids() -> set[str]:
    _, all_ids = _load_all_layouts()
    return set(all_ids)
