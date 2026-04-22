import unittest

from eva_title.catalog import load_layout_catalog
from eva_title.parser import (
    ParseError,
    build_style_example,
    is_help_command,
    parse_command,
    parse_request,
)


class ParserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = load_layout_catalog()

    def test_parse_explicit_style_and_color(self):
        cmd, args = parse_command("/eva e13 黑底白字 使徒 侵入 第拾参話")
        req = parse_request(cmd, args, self.catalog)
        self.assertEqual(req.style_id, "e13")
        self.assertEqual(req.plan, None)
        self.assertEqual(req.texts, ("使徒", "侵入", "第拾参話"))

    def test_parse_help_subcommand(self):
        cmd, args = parse_command("/eva help")
        self.assertEqual(cmd, "eva")
        self.assertEqual(args, ["help"])
        self.assertTrue(is_help_command(cmd, args))

    def test_parse_defaults_style_and_style_plan(self):
        cmd, args = parse_command("/eva 世界の中心でアイを叫んだけもの 最終話")
        req = parse_request(cmd, args, self.catalog)
        self.assertEqual(req.style_id, "e26")
        self.assertEqual(req.plan, "rw")
        self.assertEqual(req.texts, ("世界の中心でアイを叫んだけもの", "最終話"))

    def test_parse_explicit_style_uses_style_default_plan_when_color_missing(self):
        cmd, args = parse_command("/eva e24 最後のシ者")
        req = parse_request(cmd, args, self.catalog)
        self.assertEqual(req.style_id, "e24")
        self.assertEqual(req.plan, "wb")

    def test_parse_rejects_hidden_layout(self):
        cmd, args = parse_command("/eva e25-2 終わる世界 第弐拾伍話")
        with self.assertRaises(ParseError) as ctx:
            parse_request(cmd, args, self.catalog)
        self.assertIn("不支持该样式", str(ctx.exception))

    def test_parse_rejects_wrong_text_count(self):
        cmd, args = parse_command("/eva e13 黑底白字 使徒 侵入")
        with self.assertRaises(ParseError) as ctx:
            parse_request(cmd, args, self.catalog)
        self.assertEqual(
            str(ctx.exception),
            "参数错误，示例：/eva e13 黑底白字 使徒 侵入 第拾参話",
        )

    def test_build_style_example_uses_style_default_plan(self):
        example = build_style_example(self.catalog["e24"])
        self.assertEqual(example, "/eva e24 白底黑字 最後のシ者")


if __name__ == "__main__":
    unittest.main()
