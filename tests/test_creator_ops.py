#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Unit tests for bananapai-creator-ops v2.0.0."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import apply_delta  # noqa: E402
import funnel_review  # noqa: E402
import new_skill  # noqa: E402
import pack_skillhub_zip  # noqa: E402
import validate_contract  # noqa: E402
import validate_profile  # noqa: E402
import validate_skill  # noqa: E402


class TestCreatorOpsV2(unittest.TestCase):
    def test_profile_example_valid(self):
        import json
        data = json.loads((ROOT / "assets" / "profile.example.json").read_text(encoding="utf-8-sig"))
        errs, warns = validate_profile.validate_profile(data)
        self.assertEqual(errs, [])
        self.assertEqual(warns, [])

    def test_contract_validator_passes_profile_and_catches_missing_keys(self):
        self.assertEqual(validate_contract.validate_artifact("profile", ROOT / "assets" / "profile.example.json"), [])
        with tempfile.TemporaryDirectory() as td:
            bad = Path(td) / "bad.json"
            bad.write_text('{"account_name":"only_one"}', encoding="utf-8")
            errs = validate_contract.validate_artifact("profile", bad)
            self.assertTrue(any("缺少契约必填字段" in e for e in errs))

    def test_funnel_review_correlation_and_video_comp_rate(self):
        items = funnel_review.load_csv(ROOT / "assets" / "sample_metrics.csv")
        self.assertEqual(len(items), 4)
        self.assertEqual(items[0]["video_comp_pct"], 46.0)
        corr = funnel_review.compute_correlations(items)
        self.assertIsNotNone(corr["low_zq_avg_comp"])
        self.assertIsNotNone(corr["high_zq_avg_comp"])
        doc = funnel_review.render_html(items)
        self.assertIn("转视频完播", doc)
        self.assertIn("相关性观察", doc)

    def test_apply_delta_idempotent_and_rollback(self):
        with tempfile.TemporaryDirectory() as td:
            store = Path(td) / "winning_hooks.jsonl"
            csv_p = ROOT / "assets" / "sample_metrics.csv"
            added1, skipped1, batch1 = apply_delta.apply_csv_idempotent(csv_p, store)
            self.assertGreaterEqual(added1, 1)
            self.assertEqual(skipped1, 0)
            added2, skipped2, _ = apply_delta.apply_csv_idempotent(csv_p, store)
            self.assertEqual(added2, 0)
            self.assertEqual(skipped2, added1)
            self.assertTrue((Path(td) / "delta_history.jsonl").exists())
            removed = apply_delta.rollback_delta(batch1, store)
            self.assertEqual(removed, added1)

    def test_new_skill_10_file_scaffold_passes_validator(self):
        with tempfile.TemporaryDirectory() as td:
            p = new_skill.scaffold("demo-clean-skill", "example-user", Path(td))
            self.assertTrue((p / "README.en.md").exists())
            self.assertTrue((p / "agents" / "openai.yaml").exists())
            self.assertTrue((p / "tests" / "test_smoke.py").exists())
            self.assertTrue((p / ".github" / "workflows" / "validate.yml").exists())
            errs, _ = validate_skill.validate_skill_dir(p)
            self.assertEqual(errs, [], f"Scaffold errs: {errs}")

    def test_readme_quality_gate_blocks_backtick_emoji(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            (d / "README.md").write_text("# Demo\n\n含 `❌/✅` 表情标签\n\n## 安装\nnpx skills add a/b\n", encoding="utf-8")
            errs, _ = validate_skill.check_readme_quality(d)
            self.assertTrue(any("表情" in e for e in errs))

    def test_self_passes_validate_skill_including_readme(self):
        errs, warns = validate_skill.validate_skill_dir(ROOT, check_readme=True)
        self.assertEqual(errs, [], f"Self errors: {errs}")
        self.assertEqual(warns, [], f"Self warnings: {warns}")

    def test_pack_zip_and_sha256(self):
        with tempfile.TemporaryDirectory() as td:
            zp = Path(td) / "ops.zip"
            cnt = pack_skillhub_zip.pack_zip(ROOT, zp)
            self.assertGreaterEqual(cnt, 15)
            self.assertTrue(zp.with_suffix(".zip.sha256").exists())


if __name__ == "__main__":
    unittest.main()
