#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""validate_contract.py — 零依赖校验跨仓库产物是否符合 pipeline.yaml 数据契约"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, List, Tuple

CONTRACT_SPECS: Dict[str, List[Tuple[str, str, List[str], int]]] = {
    "profile": [("profile.json", "json", ["account_name", "positioning", "audience", "tracks", "default_video_aspect", "visual_palette", "voice_rules", "banned_words"], 20)],
    "radar": [("topics.json", "json", ["items"], 20)],
    "gzh_article": [("draft.md", "md", [], 300), ("preview.html", "html", [], 800)],
    "xhs_cards": [("cards.json", "json", ["deck_title", "xhs_title", "cards"], 20)],
    "video_factory": [("topic_spec.json", "json", ["project_id", "title", "aspect", "width", "height", "segments"], 20), ("timeline.json", "json", ["shots"], 20)],
    "funnel_review": [("funnel_report.html", "html", [], 800), ("winning_hooks.jsonl", "jsonl", [], 0)],
}


def validate_artifact(stage_id: str, path: Path) -> List[str]:
    errs: List[str] = []
    specs = CONTRACT_SPECS.get(stage_id)
    if not specs:
        return [f"未知阶段 ID：{stage_id}（可选：{', '.join(CONTRACT_SPECS)}）"]
    if not path.exists():
        return [f"产物文件不存在：{path}"]
    raw = path.read_bytes()
    matched = None
    for fname, kind, keys, min_bytes in specs:
        if path.name == fname or (kind == path.suffix.lstrip(".").lower()) or (kind == "md" and path.suffix.lower() in {".md", ".txt"}):
            matched = (fname, kind, keys, min_bytes)
            break
    if not matched:
        matched = specs[0]
    _, kind, keys, min_bytes = matched
    if len(raw) < min_bytes:
        errs.append(f"文件体积过小：{len(raw)}B < {min_bytes}B")
    text = raw.decode("utf-8-sig", errors="replace")
    if kind == "json":
        try:
            obj = json.loads(text)
            if not isinstance(obj, dict):
                errs.append("JSON 顶层必须为对象 {}")
            else:
                missing = [k for k in keys if k not in obj]
                if missing:
                    errs.append(f"缺少契约必填字段：{', '.join(missing)}")
        except Exception as exc:
            errs.append(f"JSON 解析失败：{exc}")
    elif kind == "jsonl":
        for idx, ln in enumerate(text.splitlines(), 1):
            ln = ln.strip()
            if not ln:
                continue
            try:
                json.loads(ln)
            except Exception as exc:
                errs.append(f"JSONL 第 {idx} 行解析失败：{exc}")
                break
    elif kind == "html":
        if "<html" not in text.lower() and "<section" not in text.lower():
            errs.append("HTML 缺少基础结构标签（<html> 或 <section>）")
    return errs


def main() -> int:
    ap = argparse.ArgumentParser(description="校验单个产物文件或目录是否符合 pipeline.yaml 契约")
    ap.add_argument("--stage", required=True, choices=list(CONTRACT_SPECS.keys()), help="契约阶段 ID")
    ap.add_argument("artifact", help="产物文件路径")
    args = ap.parse_args()
    errs = validate_artifact(args.stage, Path(args.artifact))
    if errs:
        print(f"[validate_contract] FAIL | stage={args.stage} | {args.artifact}")
        for e in errs:
            print(f"  ERROR: {e}")
        return 1
    print(f"[validate_contract] PASS | stage={args.stage} | {args.artifact}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
