from __future__ import annotations

import re

from .catalog import load_all_layout_ids
from .colors import COLOR_LABEL_TO_PLAN, plan_to_label
from .models import LayoutMetadata, RenderRequest

DEFAULT_STYLE_ID = "e26"
DEFAULT_STYLE_PLAN = "rw"
GEN_COMMANDS = {"eva"}
HELP_COMMANDS = {"eva-help", "eva_help"}


class ParseError(ValueError):
    """Raised when user command does not match plugin contract."""


def parse_command(raw: str) -> tuple[str, list[str]]:
    text = (raw or "").strip()
    if not text:
        return "", []

    if text[0] in {"/", "-"}:
        text = text[1:].strip()
    if not text:
        return "", []

    parts = text.split()
    return parts[0].lower(), parts[1:]


def is_help_command(command: str, args: list[str]) -> bool:
    if command in HELP_COMMANDS:
        return True
    return command == "eva" and len(args) == 1 and args[0].lower() == "help"


def _sanitize_example_token(text: str, fallback: str) -> str:
    token = re.sub(r"\s+", "-", (text or "").strip())
    return token or fallback


def build_style_example(
    layout: LayoutMetadata,
    *,
    include_style: bool = True,
    override_plan: str | None | object = ...,
) -> str:
    plan = layout.default_plan if override_plan is ... else override_plan
    color_label = plan_to_label(plan)
    text_tokens = [
        _sanitize_example_token(placeholder, f"文本{idx}")
        for idx, placeholder in enumerate(layout.placeholders, start=1)
    ]
    prefix = f"/eva {layout.style_id} {color_label}" if include_style else f"/eva {color_label}"
    return prefix + " " + " ".join(text_tokens)


def parse_request(
    command: str,
    args: list[str],
    catalog: dict[str, LayoutMetadata],
) -> RenderRequest:
    if command not in GEN_COMMANDS:
        raise ParseError(f"Unsupported command: {command}")

    all_style_ids = load_all_layout_ids()

    style = catalog[DEFAULT_STYLE_ID]
    cursor = 0
    used_default_style = True
    if args:
        candidate_style = args[0].lower()
        if candidate_style in catalog:
            style = catalog[candidate_style]
            cursor = 1
            used_default_style = False
        elif candidate_style in all_style_ids:
            raise ParseError(f"不支持该样式: {candidate_style}")

    plan = DEFAULT_STYLE_PLAN if used_default_style else style.default_plan
    if cursor < len(args):
        candidate_color = args[cursor]
        if candidate_color in COLOR_LABEL_TO_PLAN:
            plan = COLOR_LABEL_TO_PLAN[candidate_color]
            cursor += 1

    texts = tuple(args[cursor:])
    if len(texts) != style.text_input_count:
        example = build_style_example(
            style,
            include_style=not used_default_style,
            override_plan=DEFAULT_STYLE_PLAN if used_default_style else ...,
        )
        raise ParseError(f"参数错误，示例：{example}")

    return RenderRequest(style_id=style.style_id, plan=plan, texts=texts)
