from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import re

from .models import RenderRequest

ASSETS_DIR = Path(__file__).resolve().parent / "browser_assets"
TRANSFORM_JS_PATH = ASSETS_DIR / "transform-func.js"
MOJI_LIST_JS_PATH = ASSETS_DIR / "eva-matisse-classic-moji-list.js"


@dataclass(frozen=True)
class PreparedRenderRequest:
    request: RenderRequest
    unmatched_chars: tuple[str, ...]


@lru_cache(maxsize=1)
def _load_transform_mapping() -> dict[str, str]:
    source = TRANSFORM_JS_PATH.read_text(encoding="utf-8")
    sc_match = re.search(r"let sc = '([^']*)';", source, re.S)
    tc_match = re.search(r"let tc = '([^']*)';", source, re.S)
    if not sc_match or not tc_match:
        raise RuntimeError("Failed to load simplified/traditional mapping from transform-func.js")

    sc = sc_match.group(1)
    tc = tc_match.group(1)
    if len(sc) != len(tc):
        raise RuntimeError("Unexpected simplified/traditional mapping length mismatch")

    return {simplified: traditional for simplified, traditional in zip(sc, tc)}


@lru_cache(maxsize=1)
def _load_supported_glyphs() -> frozenset[str]:
    source = MOJI_LIST_JS_PATH.read_text(encoding="utf-8")
    match = re.search(
        r"let EVAMatisseClassicMojis = `([\s\S]*)`\.split\(''\);",
        source,
    )
    if not match:
        raise RuntimeError("Failed to load glyph list from eva-matisse-classic-moji-list.js")
    return frozenset(match.group(1))


def to_traditional_text(text: str) -> str:
    mapping = _load_transform_mapping()
    chars = []
    for char in text:
        if ord(char) > 10000 and char in mapping:
            chars.append(mapping[char])
        else:
            chars.append(char)
    return "".join(chars)


def find_unmatched_chars(texts: tuple[str, ...] | list[str]) -> tuple[str, ...]:
    supported = _load_supported_glyphs()
    unmatched = {
        char
        for text in texts
        for char in text
        if not char.isspace() and char not in supported
    }
    return tuple(sorted(unmatched))


def prepare_request(request: RenderRequest) -> PreparedRenderRequest:
    converted_texts = tuple(to_traditional_text(text) for text in request.texts)
    prepared_request = RenderRequest(
        style_id=request.style_id,
        plan=request.plan,
        texts=converted_texts,
    )
    return PreparedRenderRequest(
        request=prepared_request,
        unmatched_chars=find_unmatched_chars(converted_texts),
    )
