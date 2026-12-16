import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from _tools import unpack


REPO_ROOT = Path(__file__).resolve().parents[2]
PACKAGE_ROOT = REPO_ROOT / "irrigation_system"


class TestIrrigationUnpackLayout(unittest.TestCase):
    def install_local_dependency(self, package, version, target_path):
        # Replace the network/cache step only. Let unpack apply the dependency layout.
        self.assertEqual(package, f"{unpack.GITHUB_BASE}/ultrasonic_distance")
        manifest = REPO_ROOT / "ultrasonic_distance" / "package.json"
        _, urls, _ = unpack.parse_package_json(manifest)
        unpack.copy_package_resources(unpack.resolve_urls_with_local_path(urls, target_path))

    def test_package_named_web_subfolder_moves_to_web(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            with patch.object(unpack, "_install_dep", self.install_local_dependency):
                unpack.unpack_package(PACKAGE_ROOT, target)

            self.assertTrue((target / "modules" / "LM_rcwl1670.py").is_file())
            self.assertTrue((target / "modules" / "LM_aqua.py").is_file())
            self.assertTrue((target / "web" / "irrigation_system" / "aqua.html").is_file())
            self.assertTrue((target / "web" / "irrigation_system" / "aqua.css").is_file())
            self.assertTrue((target / "web" / "irrigation_system" / "aqua.js").is_file())
            self.assertFalse((target / "lib" / "irrigation_system" / "irrigation_system" / "aqua.html").exists())
            self.assertTrue((target / "lib" / "irrigation_system" / "pacman.json").is_file())


if __name__ == "__main__":
    unittest.main()
