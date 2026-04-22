import unittest

from eva_title.models import RenderRequest
from eva_title.text_processing import (
    find_unmatched_chars,
    prepare_request,
    to_traditional_text,
)


class TextProcessingTests(unittest.TestCase):
    def test_to_traditional_text_uses_upstream_mapping(self):
        self.assertEqual(to_traditional_text("怎么办？只有杀"), "怎么辦?只有殺")
        self.assertEqual(to_traditional_text("值"), "値")

    def test_find_unmatched_chars_reports_after_conversion(self):
        converted = ("怎么辦?", "只有殺")
        self.assertEqual(find_unmatched_chars(converted), ("辦",))

    def test_prepare_request_transforms_texts_and_keeps_style(self):
        request = RenderRequest(style_id="e26", plan=None, texts=("怎么办？", "只有杀"))

        prepared = prepare_request(request)

        self.assertEqual(prepared.request.style_id, "e26")
        self.assertEqual(prepared.request.plan, None)
        self.assertEqual(prepared.request.texts, ("怎么辦?", "只有殺"))
        self.assertEqual(prepared.unmatched_chars, ("辦",))


if __name__ == "__main__":
    unittest.main()
