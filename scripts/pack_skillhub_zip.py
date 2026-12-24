#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""pack_skillhub_zip.py — Stage 16: 安全打包 Skill 为纯净 .zip（适配 WorkBuddy / SkillHub / ClawHub）"""

from __future__ import annotations

import argparse
import hashlib
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate_skill  # noqa: E402

EXCLUDE_PARTS = {"__pycache__", ".git", "state", "watch_out", "out", "dist"}
EXCLUDE_NAMES = {".env", ".DS_Store", "Thumbs.db"}


def pack_zip(skill_dir: Path, out_zip: Path, write_sha: bool = True) -> int:
    errs, _ = validate_skill.validate_skill_dir(skill_dir)
    if errs:
        raise RuntimeError(f"打包前校验未通过：{errs}")
    out_zip.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(skill_dir.rglob("*")):
            if not p.is_file():
                continue
            rel = p.relative_to(skill_dir)
            if any(part in EXCLUDE_PARTS for part in rel.parts):
                continue
            if p.name in EXCLUDE_NAMES or p.suffix.lower() in {".pyc", ".pyo", ".zip"}:
                continue
            zf.write(p, arcname=f"{skill_dir.name}/{rel.as_posix()}")
            count += 1
    if write_sha:
        digest = hashlib.sha256(out_zip.read_bytes()).hexdigest()
        out_zip.with_suffix(out_zip.suffix + ".sha256").write_text(f"{digest}  {out_zip.name}\n", encoding="utf-8")
    return count


def main() -> int:
    ap = argparse.ArgumentParser(description="校验并打包 Skill 为可上传 SkillHub/WorkBuddy 的纯净 .zip")
    ap.add_argument("skill_dir", help="Skill 目录")
    ap.add_argument("-o", "--output", default="", help="输出 .zip 路径")
    args = ap.parse_args()
    src = Path(args.skill_dir).resolve()
    out = Path(args.output) if args.output else Path("out") / f"{src.name}.zip"
    n = pack_zip(src, out)
    digest = hashlib.sha256(out.read_bytes()).hexdigest()
    sha_file = out.with_suffix(out.suffix + ".sha256")
    sha_file.write_text(f"{digest}  {out.name}\n", encoding="utf-8")
    print(f"[pack_skillhub_zip] OK -> {out} | files={n} | bytes={out.stat().st_size} | sha256={digest[:16]}...")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
