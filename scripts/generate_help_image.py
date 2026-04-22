from __future__ import annotations

import asyncio
import io
from pathlib import Path
import sys

from PIL import Image

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from eva_title.catalog import load_layout_catalog
from eva_title.help_poster import build_help_poster_entries, compose_help_poster
from eva_title.renderer_browser import BrowserRenderer
from eva_title.text_processing import prepare_request

OUTPUT_PATH = (
    ROOT_DIR / "eva_title" / "assets" / "eva-help.png"
)


async def render_previews():
    catalog = load_layout_catalog()
    entries = build_help_poster_entries(catalog)
    previews: dict[str, Image.Image] = {}
    renderer = BrowserRenderer(timeout_sec=20)
    try:
        for entry in entries:
            prepared = prepare_request(entry.preview_request)
            image_bytes = await renderer.render(prepared.request)
            previews[entry.style_id] = Image.open(io.BytesIO(image_bytes)).convert("RGBA")
    finally:
        await renderer.close()
    return entries, previews


async def main():
    entries, previews = await render_previews()
    poster = compose_help_poster(entries, previews)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    poster.save(OUTPUT_PATH, format="PNG")
    print(f"saved {OUTPUT_PATH}")


if __name__ == "__main__":
    asyncio.run(main())
