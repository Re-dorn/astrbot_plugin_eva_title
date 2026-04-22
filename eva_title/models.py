from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class LayoutMetadata:
    style_id: str
    title: str
    placeholders: tuple[str, ...]
    text_input_count: int
    default_plan: str | None


@dataclass(frozen=True)
class RenderRequest:
    style_id: str
    plan: str | None
    texts: tuple[str, ...]


@dataclass(frozen=True)
class RenderResult:
    image_bytes: bytes
    latency_ms: float
    unmatched_chars: tuple[str, ...] = ()
