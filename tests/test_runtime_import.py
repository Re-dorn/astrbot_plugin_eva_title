import importlib
import sys
import unittest
from pathlib import Path


class RuntimeImportTests(unittest.TestCase):
    def test_package_style_internal_import_succeeds_from_parent_path(self):
        parent = Path(__file__).resolve().parents[2]
        original_path = list(sys.path)
        sys.path[:] = [
            entry
            for entry in sys.path
            if Path(entry or ".").resolve() != parent / "astrbot_plugin_eva_title"
        ]
        sys.path.insert(0, str(parent))

        # Simulate AstrBot importing this plugin as a package under the plugins root.
        for name in list(sys.modules):
            if name.startswith("astrbot_plugin_eva_title"):
                sys.modules.pop(name)

        try:
            module = importlib.import_module(
                "astrbot_plugin_eva_title.eva_title.catalog"
            )
        finally:
            sys.path[:] = original_path
            for name in list(sys.modules):
                if name.startswith("astrbot_plugin_eva_title"):
                    sys.modules.pop(name)

        self.assertTrue(hasattr(module, "load_layout_catalog"))


if __name__ == "__main__":
    unittest.main()
