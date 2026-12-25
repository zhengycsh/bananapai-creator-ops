#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_upstream_licenses.py — 校验仓库内 upstream/ 第三方源码的协议合规与溯源清单（零依赖）"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import List, Tuple

ALLOWED_SPDX = {"MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "ISC", "CC0-1.0", "Unlicense"}


def check_repo_upstream(root: Path) -> Tuple[List[str], List[str]]:
    errors: List[str] = []
    warnings: List[str] = []
    up_dir = root / "upstream"
    if not up_dir.exists():
        return [], []
    mf = up_dir / "UPSTREAM_MANIFEST.json"
    if not mf.exists():
        return [f"[{root.name}] 存在 upstream/ 目录但缺少 UPSTREAM_MANIFEST.json"], []
    data = json.loads(mf.read_text(encoding="utf-8-sig"))
    sources = data.get("sources") or []
    if not sources:
        errors.append(f"[{root.name}] UPSTREAM_MANIFEST.json 的 sources 为空")
    for s in sources:
        slug = s.get("slug", "")
        spdx = s.get("spdx", "")
        sha = s.get("commit_sha", "")
        lic_rel = s.get("license_file", "")
        if spdx not in ALLOWED_SPDX:
            errors.append(f"[{root.name}/{slug}] 不允许的协议：{spdx}（仅限 {sorted(ALLOWED_SPDX)}）")
        if len(sha) < 7:
            errors.append(f"[{root.name}/{slug}] 缺少精确上游 commit_sha")
        lic_path = root / lic_rel if lic_rel else up_dir / slug / "LICENSE"
        if not lic_path.is_file():
            errors.append(f"[{root.name}/{slug}] 缺少保留的原版 LICENSE 文件：{lic_path.relative_to(root)}")
    return errors, warnings


def main() -> int:
    ap = argparse.ArgumentParser(description="检查 Skill 仓库内 upstream/ 第三方源码协议合规性")
    ap.add_argument("dirs", nargs="+", help="待检查仓库目录")
    args = ap.parse_args()
    all_errs = 0
    for d in args.dirs:
        p = Path(d)
        errs, warns = check_repo_upstream(p)
        all_errs += len(errs)
        tag = "PASS" if not errs else "FAIL"
        print(f"[check_upstream_licenses] {tag} | {p.name} | ERROR={len(errs)} | WARN={len(warns)}")
        for e in errs:
            print(f"  ERROR: {e}")
    return 0 if all_errs == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
