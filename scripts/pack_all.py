#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""pack_all.py — 批量校验并打包同目录下的多个 Skill 仓库为纯净 .zip + .sha256"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pack_skillhub_zip  # noqa: E402
import validate_skill  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description="批量校验并打包多个 Skill 目录")
    ap.add_argument("targets", nargs="+", help="待打包的 Skill 目录列表")
    ap.add_argument("--out-dir", default="out/zips", help="输出 zip 目录")
    ap.add_argument("--check-readme", action="store_true", help="同时执行 README 专业门面检查")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    summary = []
    failed = False
    for raw in args.targets:
        d = Path(raw).resolve()
        errs, warns = validate_skill.validate_skill_dir(d, check_readme=args.check_readme)
        if errs:
            print(f"[FAIL] {d.name}: {len(errs)} ERROR(s)")
            for e in errs:
                print(f"  - {e}")
            failed = True
            continue
        zip_path = out_dir / f"{d.name}.zip"
        cnt = pack_skillhub_zip.pack_zip(d, zip_path)
        sha = hashlib.sha256(zip_path.read_bytes()).hexdigest()
        zip_path.with_suffix(".zip.sha256").write_text(f"{sha}  {zip_path.name}\n", encoding="utf-8")
        print(f"[OK] {d.name} -> {zip_path.name} ({cnt} files, {zip_path.stat().st_size} B, warn={len(warns)})")
        summary.append({"name": d.name, "zip": zip_path.name, "files": cnt, "bytes": zip_path.stat().st_size, "sha256": sha, "warnings": len(warns)})

    (out_dir / "manifest.summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
