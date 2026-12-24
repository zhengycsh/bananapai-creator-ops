#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""apply_delta.py — Stage 13: 严格幂等的爆款钩子语料回写器（SHA-256 delta_id 防重）"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import funnel_review  # noqa: E402


def apply_csv_idempotent(csv_path: Path, store_path: Path) -> Tuple[int, int]:
    rows = funnel_review.load_csv(csv_path)
    existing_ids = set()
    if store_path.exists():
        for ln in store_path.read_text(encoding="utf-8-sig").splitlines():
            ln = ln.strip()
            if not ln:
                continue
            try:
                existing_ids.add(json.loads(ln).get("delta_id", ""))
            except Exception:
                continue

    added = 0
    skipped = 0
    store_path.parent.mkdir(parents=True, exist_ok=True)
    with store_path.open("a", encoding="utf-8") as fh:
        for r in rows:
            if not r.get("winner"):
                continue
            key = f"{r['id']}|{r['platform']}|{r['title']}|{r['impressions']}|{r['clicks']}"
            did = hashlib.sha256(key.encode("utf-8")).hexdigest()[:16]
            if did in existing_ids:
                skipped += 1
                continue
            rec = {"delta_id": did, **{k: r[k] for k in ("id", "platform", "title", "hook_type", "ctr_pct", "eng_pct", "fol_pct", "zhuque_score")}}
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            existing_ids.add(did)
            added += 1
    return added, skipped


def main() -> int:
    ap = argparse.ArgumentParser(description="将复盘 CSV 中的可复刻爆款幂等写入 winning_hooks.jsonl")
    ap.add_argument("csv_path", help="作品数据 CSV 路径")
    ap.add_argument("--store", default="out/winning_hooks.jsonl", help="语料库 jsonl 路径")
    args = ap.parse_args()
    added, skipped = apply_csv_idempotent(Path(args.csv_path), Path(args.store))
    print(f"[apply_delta] OK -> {args.store} | added={added} | skipped_duplicate={skipped}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
