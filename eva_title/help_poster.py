from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .models import LayoutMetadata, RenderRequest
from .parser import DEFAULT_STYLE_ID, DEFAULT_STYLE_PLAN, build_style_example

POSTER_WIDTH = 1560
POSTER_MARGIN = 48
POSTER_GAP = 24
POSTER_COLUMNS = 3
CARD_WIDTH = (POSTER_WIDTH - POSTER_MARGIN * 2 - POSTER_GAP * (POSTER_COLUMNS - 1)) // POSTER_COLUMNS
CARD_HEIGHT = 430
HEADER_HEIGHT = 390
INTRO_FONT_SIZE = 28
INTRO_TEXT_MAX_WIDTH = 760
INTRO_PANEL_PADDING_X = 28
INTRO_PANEL_PADDING_Y = 24
TITLE_TEXT_Y = 10
TITLE_BAR_TOP = 104
PREVIEW_BOX_HEIGHT = 206
PREVIEW_INSET = 18
PREVIEW_CAP_HEIGHT = 12
PREVIEW_CONTENT_PADDING = 10
TEXT_INSET = 26
CARD_RADIUS = 28
BACKGROUND = "#120607"
BACKGROUND_PANEL = "#221012"
CARD_BG = "#181010"
CARD_BORDER = "#5e1816"
ACCENT = "#d11e1e"
ACCENT_SOFT = "#8e1e1a"
HIGHLIGHT = "#e77728"
BODY = "#f3ede6"
MUTED = "#d8c9bc"
SUBTLE = "#b89f90"
PREVIEW_BG = "#2b1b1e"
LOCAL_FONT_PATH = Path(__file__).resolve().parent / "browser_assets" / "SourceHanSerifSC-Heavy.otf"
SYSTEM_FONT_CANDIDATES = (
    Path("/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"),
    Path("/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc"),
    Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"),
)
RESAMPLING_LANCZOS = getattr(getattr(Image, "Resampling", Image), "LANCZOS")

INTRO_LINES = (
    "生成: /eva [style] [color] <text...>",
    "帮助: /eva help",
    "省略 style: 默认 e26 + 红底白字",
    "颜色: 黑底白字 白底黑字 黑底红字 红底白字 黑底黄字",
)

SHOWCASE_TEXTS = ("只有杀", "怎么办？")
TITLE_LINE_HEIGHT = 32
SPECIAL_TITLE_LINES: dict[str, tuple[str, ...]] = {
    "anno-kandoku": ("監督", "庵野秀明"),
    "eng-title": ("NEON GENESIS", "EVANGELION", "Rei II"),
    "do-you-love-me": ("Do you", "love me?"),
    "e20": ("第弐拾話 心のかたち", "人のかたち"),
}


@dataclass(frozen=True)
class HelpPosterEntry:
    style_id: str
    title: str
    example_command: str
    preview_request: RenderRequest


def _load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in (LOCAL_FONT_PATH, *SYSTEM_FONT_CANDIDATES):
        if path.exists():
            return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default()


def build_help_poster_entries(
    catalog: dict[str, LayoutMetadata],
) -> tuple[HelpPosterEntry, ...]:
    entries: list[HelpPosterEntry] = []
    style_order = [DEFAULT_STYLE_ID] + [
        style_id for style_id in catalog if style_id != DEFAULT_STYLE_ID
    ]
    for style_id in style_order:
        layout = catalog[style_id]
        if style_id == DEFAULT_STYLE_ID:
            entries.append(
                HelpPosterEntry(
                    style_id=layout.style_id,
                    title=layout.title,
                    example_command="/eva 红底白字 只有杀 怎么办？",
                    preview_request=RenderRequest(
                        style_id=layout.style_id,
                        plan=DEFAULT_STYLE_PLAN,
                        texts=SHOWCASE_TEXTS,
                    ),
                )
            )
            continue
        entries.append(
            HelpPosterEntry(
                style_id=layout.style_id,
                title=layout.title,
                example_command=build_style_example(layout),
                preview_request=RenderRequest(
                    style_id=layout.style_id,
                    plan=layout.default_plan,
                    texts=layout.placeholders,
                ),
            )
        )
    return tuple(entries)


def _measure(draw: ImageDraw.ImageDraw, text: str, font) -> int:
    left, _, right, _ = draw.textbbox((0, 0), text, font=font)
    return right - left


def _wrap_text(draw: ImageDraw.ImageDraw, text: str, font, max_width: int) -> list[str]:
    words = text.split(" ")
    if len(words) == 1:
        words = list(text)

    lines: list[str] = []
    current = ""
    separator = " " if " " in text else ""
    for token in words:
        candidate = token if not current else f"{current}{separator}{token}"
        if _measure(draw, candidate, font) <= max_width:
            current = candidate
            continue
        if current:
            lines.append(current)
            current = token
            continue
        segment = ""
        for char in token:
            candidate = segment + char
            if _measure(draw, candidate, font) <= max_width:
                segment = candidate
            else:
                if segment:
                    lines.append(segment)
                segment = char
        current = segment
    if current:
        lines.append(current)
    return lines


def _fit_preview(image: Image.Image, max_size: tuple[int, int]) -> Image.Image:
    preview = image.convert("RGBA")
    preview.thumbnail(max_size, RESAMPLING_LANCZOS)
    return preview


def build_intro_panel_layout() -> dict[str, int]:
    panel_top = 140
    panel_bottom = HEADER_HEIGHT - 22
    text_start_y = panel_top + INTRO_PANEL_PADDING_Y
    return {
        "panel_top": panel_top,
        "panel_bottom": panel_bottom,
        "text_start_y": text_start_y,
        "line_step": 34,
        "panel_left": POSTER_MARGIN,
        "panel_right": POSTER_WIDTH - POSTER_MARGIN,
    }


def build_title_layout() -> dict[str, int]:
    return {
        "text_y": TITLE_TEXT_Y,
        "bar_top": TITLE_BAR_TOP,
    }


def build_card_layout(index: int) -> dict[str, tuple[int, int, int, int] | int]:
    row = index // POSTER_COLUMNS
    col = index % POSTER_COLUMNS
    x = POSTER_MARGIN + col * (CARD_WIDTH + POSTER_GAP)
    y = HEADER_HEIGHT + row * (CARD_HEIGHT + POSTER_GAP)
    preview_box = (
        x + PREVIEW_INSET,
        y + PREVIEW_INSET,
        x + CARD_WIDTH - PREVIEW_INSET,
        y + PREVIEW_INSET + PREVIEW_BOX_HEIGHT,
    )
    preview_content_box = (
        preview_box[0] + PREVIEW_CONTENT_PADDING,
        preview_box[1] + PREVIEW_CAP_HEIGHT + PREVIEW_CONTENT_PADDING,
        preview_box[2] - PREVIEW_CONTENT_PADDING,
        preview_box[3] - PREVIEW_CONTENT_PADDING,
    )
    return {
        "x": x,
        "y": y,
        "card": (x, y, x + CARD_WIDTH, y + CARD_HEIGHT),
        "preview_box": preview_box,
        "preview_content_box": preview_content_box,
    }


def split_card_title(style_id: str, title: str, max_width: int) -> tuple[str, ...]:
    if style_id in SPECIAL_TITLE_LINES:
        return SPECIAL_TITLE_LINES[style_id]

    temp = Image.new("RGBA", (max_width, 120), (0, 0, 0, 0))
    draw = ImageDraw.Draw(temp)
    lines = _wrap_text(draw, title, _load_font(26), max_width)
    if len(lines) <= 2:
        return tuple(lines)
    return (lines[0], "".join(lines[1:]))


def layout_intro_lines() -> tuple[str, ...]:
    intro_layout = build_intro_panel_layout()
    temp = Image.new("RGBA", (POSTER_WIDTH, HEADER_HEIGHT), (0, 0, 0, 0))
    draw = ImageDraw.Draw(temp)
    font = _load_font(INTRO_FONT_SIZE)
    max_width = (
        intro_layout["panel_right"]
        - intro_layout["panel_left"]
        - INTRO_PANEL_PADDING_X * 2
    )
    max_width = min(max_width, INTRO_TEXT_MAX_WIDTH)
    lines: list[str] = []
    for line in INTRO_LINES:
        lines.extend(_wrap_text(draw, line, font, max_width))
    return tuple(lines)


def _draw_centered_text(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    text: str,
    font,
    fill: str,
) -> None:
    left, top, right, bottom = draw.textbbox((0, 0), text, font=font)
    text_width = right - left
    text_height = bottom - top
    x = box[0] + ((box[2] - box[0]) - text_width) / 2 - left
    y = box[1] + ((box[3] - box[1]) - text_height) / 2 - top
    draw.text((x, y), text, fill=fill, font=font)


def _make_preview_panel(
    outer_box: tuple[int, int, int, int],
    inner_box: tuple[int, int, int, int],
    preview: Image.Image | None,
) -> Image.Image:
    width = outer_box[2] - outer_box[0]
    height = outer_box[3] - outer_box[1]
    content = Image.new("RGBA", (width, height), PREVIEW_BG)
    draw = ImageDraw.Draw(content)
    draw.rectangle((0, 0, width, PREVIEW_CAP_HEIGHT), fill=ACCENT)

    if preview is not None:
        inner_width = inner_box[2] - inner_box[0]
        inner_height = inner_box[3] - inner_box[1]
        fitted = _fit_preview(preview, (inner_width, inner_height))
        inner_left = inner_box[0] - outer_box[0]
        inner_top = inner_box[1] - outer_box[1]
        px = inner_left + (inner_width - fitted.width) // 2
        py = inner_top + (inner_height - fitted.height) // 2
        content.alpha_composite(fitted, (px, py))

    mask = Image.new("L", (width, height), 0)
    mask_draw = ImageDraw.Draw(mask)
    mask_draw.rounded_rectangle((0, 0, width, height), radius=20, fill=255)

    panel = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    panel.paste(content, (0, 0), mask)
    return panel


def _draw_background(poster: Image.Image) -> None:
    draw = ImageDraw.Draw(poster)
    width, height = poster.size
    draw.rectangle((0, 0, width, height), fill=BACKGROUND)
    draw.rectangle((0, 0, width, 112), fill=ACCENT_SOFT)
    draw.polygon(
        [(width * 0.58, 0), (width, 0), (width, 210), (width * 0.74, 210)],
        fill=BACKGROUND_PANEL,
    )
    draw.rounded_rectangle(
        (
            POSTER_MARGIN,
            build_intro_panel_layout()["panel_top"],
            width - POSTER_MARGIN,
            build_intro_panel_layout()["panel_bottom"],
        ),
        radius=28,
        fill=BACKGROUND_PANEL,
        outline=CARD_BORDER,
        width=2,
    )
    for offset in range(-height, width, 82):
        draw.line(
            (offset, 0, offset + height, height),
            fill="#1d0d0e",
            width=2,
        )


def compose_help_poster(
    entries: tuple[HelpPosterEntry, ...] | list[HelpPosterEntry],
    previews: dict[str, Image.Image],
) -> Image.Image:
    rows = (len(entries) + POSTER_COLUMNS - 1) // POSTER_COLUMNS
    height = HEADER_HEIGHT + POSTER_MARGIN + rows * CARD_HEIGHT + (rows - 1) * POSTER_GAP + POSTER_MARGIN
    poster = Image.new("RGBA", (POSTER_WIDTH, height), BACKGROUND)
    _draw_background(poster)
    draw = ImageDraw.Draw(poster)

    title_font = _load_font(72)
    subtitle_font = _load_font(INTRO_FONT_SIZE)
    label_font = _load_font(24)
    title_label_font = _load_font(26)
    example_font = _load_font(22)

    title_layout = build_title_layout()
    draw.text((POSTER_MARGIN, title_layout["text_y"]), "EVA 标题样式总览", fill=BODY, font=title_font)
    draw.rounded_rectangle(
        (POSTER_MARGIN, title_layout["bar_top"], POSTER_MARGIN + 328, title_layout["bar_top"] + 14),
        radius=6,
        fill=HIGHLIGHT,
    )
    intro_layout = build_intro_panel_layout()
    intro_y = intro_layout["text_start_y"]
    intro_lines = layout_intro_lines()
    intro_x = intro_layout["panel_left"] + INTRO_PANEL_PADDING_X
    for line in intro_lines:
        draw.text((intro_x, intro_y), line, fill=MUTED, font=subtitle_font)
        intro_y += intro_layout["line_step"]

    for index, entry in enumerate(entries):
        layout = build_card_layout(index)
        x = int(layout["x"])
        y = int(layout["y"])
        card = layout["card"]
        draw.rounded_rectangle(card, radius=CARD_RADIUS, fill=CARD_BG, outline=CARD_BORDER, width=2)

        preview_box = layout["preview_box"]
        preview_content_box = layout["preview_content_box"]
        preview_panel = _make_preview_panel(
            preview_box,
            preview_content_box,
            previews.get(entry.style_id),
        )
        poster.alpha_composite(preview_panel, (preview_box[0], preview_box[1]))

        text_x = x + TEXT_INSET
        badge_y = preview_box[3] + 18
        badge_w = _measure(draw, entry.style_id, label_font) + 28
        badge_box = (text_x, badge_y, text_x + badge_w, badge_y + 34)
        draw.rounded_rectangle(
            badge_box,
            radius=14,
            fill=ACCENT,
        )
        _draw_centered_text(draw, badge_box, entry.style_id, label_font, BODY)

        title_y = badge_y + 48
        for line in split_card_title(entry.style_id, entry.title, CARD_WIDTH - TEXT_INSET * 2):
            draw.text((text_x, title_y), line, fill=BODY, font=title_label_font)
            title_y += TITLE_LINE_HEIGHT

        example_y = title_y + 10
        for line in _wrap_text(
            draw,
            entry.example_command,
            example_font,
            CARD_WIDTH - TEXT_INSET * 2,
        ):
            draw.text((text_x, example_y), line, fill=SUBTLE, font=example_font)
            example_y += 30

    return poster
