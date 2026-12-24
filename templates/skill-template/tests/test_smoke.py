import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class TestSkillSmoke(unittest.TestCase):
    def test_required_files_exist(self):
        for rel in ("SKILL.md", "manifest.json", "README.md", "LICENSE"):
            self.assertTrue((ROOT / rel).exists(), f"missing {rel}")

    def test_manifest_valid_json(self):
        d = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8-sig"))
        for k in ("name", "version", "license", "description"):
            self.assertTrue(d.get(k), f"missing manifest key {k}")


if __name__ == "__main__":
    unittest.main()
