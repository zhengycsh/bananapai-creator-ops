#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""new_skill.py — Stage 14: 2 秒脚手架新建合规 Agent Skill 目录（零依赖）"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def scaffold(name: str, author: str, out_root: Path) -> Path:
    tpl_dir = Path(__file__).resolve().parent.parent / "templates" / "skill-template"
    target = out_root / name
    target.mkdir(parents=True, exist_ok=True)
    for sub in ("references", "scripts", "assets", "tests"):
        (target / sub).mkdir(exist_ok=True)

    sk_txt = (tpl_dir / "SKILL.md").read_text(encoding="utf-8").replace("your-skill-id", name)
    (target / "SKILL.md").write_text(sk_txt, encoding="utf-8")

    mf = json.loads((tpl_dir / "manifest.json").read_text(encoding="utf-8"))
    mf["name"] = name
    mf["author"] = author
    mf["homepage"] = f"https://github.com/{author}/{name}"
    (target / "manifest.json").write_text(json.dumps(mf, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    (target / "LICENSE").write_text(
        f"MIT License\n\nCopyright (c) 2026 {author}\n\nPermission is hereby granted, free of charge, to any person obtaining a copy...\n",
        encoding="utf-8",
    )
    (target / "README.md").write_text(f"# {name}\n\nDescribe what this Skill does.\n", encoding="utf-8")
    return target


def main() -> int:
    ap = argparse.ArgumentParser(description="从标准模板一键创建新 Skill 目录")
    ap.add_argument("name", help="Skill ID / 目录名（如 my-new-skill）")
    ap.add_argument("--author", default="your-github-handle", help="GitHub 用户名")
    ap.add_argument("--out-dir", default=".", help="生成父目录")
    args = ap.parse_args()
    p = scaffold(args.name, args.author, Path(args.out_dir))
    print(f"[new_skill] OK -> {p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
