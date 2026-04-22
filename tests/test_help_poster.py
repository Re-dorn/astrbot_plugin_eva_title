import unittest

from PIL import Image

from eva_title.catalog import load_layout_catalog
from eva_title.models import RenderRequest


class HelpPosterTests(unittest.TestCase):
    def test_build_help_poster_entries_cover_all_supported_styles(self):
        from eva_title.help_poster import build_help_poster_entries

        entries = build_help_poster_entries(load_layout_catalog())

        self.assertEqual(len(entries), 15)
        self.assertEqual({entry.style_id for entry in entries}, set(load_layout_catalog()))
        self.assertEqual(entries[0].style_id, "e26")
        self.assertEqual(
            entries[0].example_command,
            "/eva 红底白字 只有杀 怎么办？",
        )
        self.assertEqual(
            entries[0].preview_request,
            RenderRequest("e26", "rw", ("只有杀", "怎么办？")),
        )

        e13 = next(entry for entry in entries if entry.style_id == "e13")
        self.assertEqual(e13.title, "第拾参話 使徒、侵入")
        self.assertEqual(
            e13.example_command,
            "/eva e13 黑底白字 使徒 侵入 第拾参話",
        )
        self.assertEqual(
            e13.preview_request,
            RenderRequest("e13", None, ("使徒", "侵入", "第拾参話")),
        )

    def test_split_card_title_wraps_problematic_titles(self):
        from eva_title.help_poster import split_card_title

        for style_id, title in (
            ("anno-kandoku", "監督 庵野秀明"),
            ("do-you-love-me", "Do you love me?"),
            ("e20", "第弐拾話 心のかたち 人のかたち"),
        ):
            lines = split_card_title(style_id, title, 260)
            self.assertGreaterEqual(len(lines), 2, style_id)

        self.assertEqual(
            split_card_title("eng-title", "NEON GENESIS EVANGELION Rei II", 260),
            ("NEON GENESIS", "EVANGELION", "Rei II"),
        )

    def test_layout_metrics_keep_intro_and_preview_content_inside_panels(self):
        from eva_title.help_poster import (
            HEADER_HEIGHT,
            PREVIEW_CAP_HEIGHT,
            PREVIEW_BG,
            build_card_layout,
            build_intro_panel_layout,
            build_title_layout,
            layout_intro_lines,
        )

        title = build_title_layout()
        self.assertLessEqual(title["text_y"], 16)

        intro = build_intro_panel_layout()
        lines = layout_intro_lines()
        self.assertFalse(any("显式 style 未写 color" in line for line in lines))
        self.assertFalse(any("说明:" in line for line in lines))
        self.assertLess(intro["text_start_y"], intro["panel_bottom"])
        self.assertLessEqual(
            intro["text_start_y"] + intro["line_step"] * len(lines),
            intro["panel_bottom"] - 8,
        )
        self.assertLess(intro["panel_bottom"], HEADER_HEIGHT)
        self.assertLessEqual(
            intro["panel_bottom"] - (intro["text_start_y"] + intro["line_step"] * len(lines)),
            72,
        )

        card = build_card_layout(0)
        self.assertGreater(card["preview_content_box"][1], card["preview_box"][1] + PREVIEW_CAP_HEIGHT)
        self.assertLessEqual(card["preview_content_box"][3], card["preview_box"][3] - 4)
        self.assertNotEqual(PREVIEW_BG.lower(), "#090909")

    def test_compose_help_poster_returns_large_preview_poster(self):
        from eva_title.help_poster import build_help_poster_entries, compose_help_poster

        entries = build_help_poster_entries(load_layout_catalog())
        previews = {
            entry.style_id: Image.new("RGBA", (640, 320), (24, 24, 24, 255))
            for entry in entries
        }

        poster = compose_help_poster(entries, previews)

        self.assertGreaterEqual(poster.width, 1400)
        self.assertGreaterEqual(poster.height, 2400)
        self.assertLessEqual(poster.height, 3000)
        self.assertEqual(poster.mode, "RGBA")


if __name__ == "__main__":
    unittest.main()
