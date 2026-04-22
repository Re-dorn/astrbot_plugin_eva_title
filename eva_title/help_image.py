from __future__ import annotations

from pathlib import Path

HELP_IMAGE_PATH = Path(__file__).resolve().parent / "assets" / "eva-help.png"


def load_help_image_bytes() -> bytes:
    return HELP_IMAGE_PATH.read_bytes()
