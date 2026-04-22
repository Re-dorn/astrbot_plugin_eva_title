import io
import unittest

from PIL import Image

from eva_title.help_image import HELP_IMAGE_PATH, load_help_image_bytes


class HelpImageTests(unittest.TestCase):
    def test_help_image_asset_exists_and_is_png(self):
        self.assertTrue(HELP_IMAGE_PATH.exists())

        image_bytes = load_help_image_bytes()
        self.assertTrue(image_bytes.startswith(b"\x89PNG\r\n\x1a\n"))

        with Image.open(io.BytesIO(image_bytes)) as image:
            self.assertEqual(image.format, "PNG")
            self.assertGreaterEqual(image.width, 1200)
            self.assertGreaterEqual(image.height, 2400)


if __name__ == "__main__":
    unittest.main()
