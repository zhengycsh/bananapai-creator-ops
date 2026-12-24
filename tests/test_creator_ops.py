#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Comprehensive zero-dependency unit tests for bananapai-creator-ops v1.5."""

import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import apply_delta  # noqa: E402
import funnel_review  # noqa: E402
import new_skill  # noqa: E402
import pack_skillhub_zip  # noqa: E402
import validate_profile  # noqa: E402
import validate_skill  # noqa: E402


class TestCreatorOpsV15(unittest.TestCase):
    def test_profile_validator(self):
        prof = json.loads((ROOT / "assets" / "profile.example.json").read_text(encoding="utf-8-sig"))
        errs, warns = validate_profile.validate_profile(prof)
        self.assertEqual(errs, [])
        self.assertEqual(warns, [])

    def test_chinese_header_csv_and_percent_parsing(self):
        with tempfile.TemporaryDirectory() as td:
            csv_p = Path(td) / "cn.csv"
            csv_p.write_text(
                "编号,平台,标题,钩子类型,曝光量,点击量,前3秒留存,完播率,收藏数,转发数,涨粉,朱雀分\n"
                "c01,公众号,别乱买会员,账单反差,10000,950,72%,51%,200,80,60,3\n",
                encoding="utf-8-sig",
            )
            items = funnel_review.load_csv(csv_p)
            self.assertEqual(len(items), 1)
            self.assertEqual(items[0]["ctr_pct"], 9.5)
            self.assertEqual(items[0]["stay_3s_pct"], 72.0)
            self.assertTrue(items[0]["winner"])

    def test_funnel_review_and_idempotent_delta(self):
        csv_p = ROOT / "assets" / "sample_metrics.csv"
        with tempfile.TemporaryDirectory() as td:
            store = Path(td) / "winning_hooks.jsonl"
            a1, s1 = apply_delta.apply_csv_idempotent(csv_p, store)
            a2, s2 = apply_delta.apply_csv_idempotent(csv_p, store)
            self.assertGreater(a1, 0)
            self.assertEqual(s1, 0)
            self.assertEqual(a2, 0)
            self.assertEqual(s2, a1)

    def test_new_skill_scaffolder_and_broken_link_detector(self):
        with tempfile.TemporaryDirectory() as td:
            sk = new_skill.scaffold("demo-skill", "tester", Path(td))
            errs, _ = validate_skill.validate_skill_dir(sk)
            self.assertEqual(errs, [])
            (sk / "README.md").write_text("[broken](missing_doc.md)\n", encoding="utf-8")
            errs2, _ = validate_skill.validate_skill_dir(sk)
            self.assertTrue(any("断链" in e for e in errs2))

    def test_validate_skill_and_pack_zip_clean(self):
        errs, _ = validate_skill.validate_skill_dir(ROOT)
        self.assertEqual(errs, [])
        with tempfile.TemporaryDirectory() as td:
            zp = Path(td) / "ops.zip"
            n = pack_skillhub_zip.pack_zip(ROOT, zp)
            self.assertGreater(n, 8)
            with zipfile.ZipFile(zp) as zf:
                self.assertFalse(any("__pycache__" in nm or nm.endswith(".pyc") for nm in zf.namelist()))


if __name__ == "__main__":
    unittest.main()
