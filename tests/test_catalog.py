import unittest

from eva_title.catalog import load_layout_catalog


class LayoutCatalogTests(unittest.TestCase):
    def test_catalog_extracts_all_supported_layouts(self):
        catalog = load_layout_catalog()

        self.assertEqual(len(catalog), 15)
        self.assertNotIn("e25-2", catalog)
        self.assertIn("e26", catalog)
        self.assertIn("eng-title", catalog)

    def test_catalog_preserves_input_counts_and_default_plans(self):
        catalog = load_layout_catalog()

        self.assertEqual(catalog["e13"].text_input_count, 3)
        self.assertEqual(catalog["e24"].default_plan, "wb")
        self.assertEqual(catalog["e15"].default_plan, "wb")
        self.assertEqual(catalog["e10"].default_plan, "br")
        self.assertIsNone(catalog["e26"].default_plan)

    def test_catalog_loads_from_bundled_browser_assets(self):
        catalog = load_layout_catalog()
        self.assertIn("e26", catalog)
        self.assertEqual(len(catalog), 15)


if __name__ == "__main__":
    unittest.main()
