import unittest
from pathlib import Path


class FontAssetTests(unittest.TestCase):
    def test_render_page_uses_official_source_han_serif_asset(self):
        assets_dir = (
            Path(__file__).resolve().parents[1] / "eva_title" / "browser_assets"
        )
        render_html = (assets_dir / "render.html").read_text(encoding="utf-8")

        self.assertTrue((assets_dir / "SourceHanSerifSC-Heavy.woff2").exists())
        self.assertIn("./SourceHanSerifSC-Heavy.woff2", render_html)
        self.assertNotIn("./NotoSerifCJK-Bold.ttc", render_html)


if __name__ == "__main__":
    unittest.main()
