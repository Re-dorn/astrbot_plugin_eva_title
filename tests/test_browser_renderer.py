import io
import importlib.util
import unittest

from PIL import Image

from eva_title.catalog import load_layout_catalog
from eva_title.models import LayoutMetadata
from eva_title.models import RenderRequest
from eva_title.renderer_browser import BrowserRenderer


class BrowserRendererTests(unittest.IsolatedAsyncioTestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = load_layout_catalog()

    def _sample_request(self, layout: LayoutMetadata) -> RenderRequest:
        texts = tuple(
            placeholder or f"文本{idx}"
            for idx, placeholder in enumerate(layout.placeholders, start=1)
        )
        return RenderRequest(
            style_id=layout.style_id,
            plan=layout.default_plan,
            texts=texts,
        )

    @unittest.skipUnless(importlib.util.find_spec("playwright"), "playwright not installed")
    async def test_render_png_for_representative_styles(self):
        samples = [
            RenderRequest(style_id="e24", plan="wb", texts=("最後のシ者",)),
            RenderRequest(style_id="e26", plan=None, texts=("世界の中心でアイを叫んだけもの", "最終話")),
            RenderRequest(
                style_id="e13",
                plan=None,
                texts=("使徒", "侵入", "第拾参話"),
            ),
        ]

        for sample in samples:
            renderer = BrowserRenderer()
            try:
                data = await renderer.render(sample)
                self.assertTrue(data.startswith(b"\x89PNG\r\n\x1a\n"))
            finally:
                await renderer.close()

    @unittest.skipUnless(importlib.util.find_spec("playwright"), "playwright not installed")
    async def test_render_png_for_all_supported_styles(self):
        for layout in self.catalog.values():
            renderer = BrowserRenderer()
            try:
                data = await renderer.render(self._sample_request(layout))
                self.assertTrue(
                    data.startswith(b"\x89PNG\r\n\x1a\n"),
                    msg=f"expected PNG output for {layout.style_id}",
                )
            finally:
                await renderer.close()

    @unittest.skipUnless(importlib.util.find_spec("playwright"), "playwright not installed")
    async def test_render_png_for_chinese_text_has_visible_foreground(self):
        renderer = BrowserRenderer()
        try:
            data = await renderer.render(
                RenderRequest(
                    style_id="e26",
                    plan=None,
                    texts=("怎么办?", "只有杀"),
                )
            )
        finally:
            await renderer.close()

        image = Image.open(io.BytesIO(data)).convert("RGB")
        bright_pixels = sum(
            1 for r, g, b in list(image.getdata()) if max(r, g, b) >= 80
        )
        self.assertGreater(
            bright_pixels,
            15000,
            "Chinese text should render visible foreground, not just punctuation",
        )


if __name__ == "__main__":
    unittest.main()
