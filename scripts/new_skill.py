#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""new_skill.py — v2.0 从完整 10 文件标准脚手架一键创建合规 Agent Skill 目录（零依赖）"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

MIT_TEXT = """MIT License

Copyright (c) 2026 {author}

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""


def scaffold(name: str, author: str, out_root: Path) -> Path:
    tpl_dir = Path(__file__).resolve().parent.parent / "templates" / "skill-template"
    target = out_root / name
    target.mkdir(parents=True, exist_ok=True)
    for sub in ("references", "scripts", "assets", "examples", "docs", "tests"):
        (target / sub).mkdir(exist_ok=True)

    for src in sorted(tpl_dir.rglob("*")):
        if not src.is_file():
            continue
        rel = src.relative_to(tpl_dir)
        dst = target / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        txt = src.read_text(encoding="utf-8")
        txt = txt.replace("your-skill-id", name).replace("your-handle", author)
        dst.write_text(txt, encoding="utf-8")

    mf_path = target / "manifest.json"
    mf = json.loads(mf_path.read_text(encoding="utf-8-sig"))
    mf["name"] = name
    mf["author"] = author
    mf["homepage"] = f"https://github.com/{author}/{name}"
    mf_path.write_text(json.dumps(mf, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    (target / "LICENSE").write_text(MIT_TEXT.format(author=author), encoding="utf-8")
    return target


def main() -> int:
    ap = argparse.ArgumentParser(description="从 10 文件完整脚手架创建合规新 Skill 目录")
    ap.add_argument("name", help="Skill ID / 目录名（如 my-new-skill）")
    ap.add_argument("--author", default="your-github-handle", help="GitHub 用户名")
    ap.add_argument("--out-dir", default=".", help="生成父目录")
    args = ap.parse_args()
    p = scaffold(args.name, args.author, Path(args.out_dir))
    print(f"[new_skill] OK -> {p} (10+ template files ready)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
