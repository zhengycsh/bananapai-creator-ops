#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Zero-dependency unit tests for bananapai-creator-ops v1.0."""

import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import apply_delta  # noqa: E402
import funnel_review  # noqa: E402
import pack_skillhub_zip  # noqa: E402
import validate_profile  # noqa: E402
import validate_skill  # noqa: E402


class TestCreatorOps(unittest.TestCase):
    def test_profile_validator(self):
        import json
        prof = json.loads((ROOT / "assets" / "profile.example.json").read_text(encoding="utf-8-sig"))
        errs, warns = validate_profile.validate_profile(prof)
        self.assertEqual(errs, [])
        self.assertEqual(warns, [])

    def test_funnel_review_and_idempotent_delta(self):
        csv_p = ROOT / "assets" / "sample_metrics.csv"
        items = funnel_review.load_csv(csv_p)
        self.assertEqual(len(items), 5)
        html_out = funnel_review.render_html(items)
        self.assertIn("六层内容漏斗复盘", html_out)
        with tempfile.TemporaryDirectory() as td:
            store = Path(td) / "winning_hooks.jsonl"
            a1, s1 = apply_delta.apply_csv_idempotent(csv_p, store)
            a2, s2 = apply_delta.apply_csv_idempotent(csv_p, store)
            self.assertGreater(a1, 0)
            self.assertEqual(s1, 0)
            self.assertEqual(a2, 0)
            self.assertEqual(s2, a1)

    def test_validate_skill_and_pack_zip_clean(self):
        errs, _ = validate_skill.validate_skill_dir(ROOT)
        self.assertEqual(errs, [])
        with tempfile.TemporaryDirectory() as td:
            zp = Path(td) / "ops.zip"
            n = pack_skillhub_zip.pack_zip(ROOT, zp)
            self.assertGreater(n, 8)
            with zipfile.ZipFile(zp) as zf:
                names = zf.namelist()
                self.assertFalse(any("__pycache__" in nm or nm.endswith(".pyc") for nm in names))


if __name__ == "__main__":
    unittest.main()
