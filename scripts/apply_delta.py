#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""apply_delta.py — v2.0 严格幂等爆款钩子回写器（SHA-256 防重 + 版本历史 + --rollback）"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import sys
from pathlib import Path
from typing import Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import funnel_review  # noqa: E402


def apply_csv_idempotent(csv_path: Path, store_path: Path) -> Tuple[int, int, str]:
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

    batch_id = hashlib.sha256(
        f"{csv_path.name}|{datetime.datetime.now(datetime.timezone.utc).isoformat()}".encode("utf-8")
    ).hexdigest()[:10]
    added_ids = []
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
            rec = {
                "delta_id": did,
                "batch_id": batch_id,
                **{k: r[k] for k in ("id", "platform", "title", "hook_type", "ctr_pct", "eng_pct", "fol_pct", "zhuque_score")},
            }
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            existing_ids.add(did)
            added_ids.append(did)

    if added_ids:
        hist_path = store_path.with_name("delta_history.jsonl")
        hist_rec = {
            "batch_id": batch_id,
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "source_csv": csv_path.name,
            "added_count": len(added_ids),
            "delta_ids": added_ids,
        }
        with hist_path.open("a", encoding="utf-8") as hf:
            hf.write(json.dumps(hist_rec, ensure_ascii=False) + "\n")
    return len(added_ids), skipped, batch_id


def rollback_delta(target_id: str, store_path: Path) -> int:
    if not store_path.exists():
        return 0
    kept = []
    removed = 0
    for ln in store_path.read_text(encoding="utf-8-sig").splitlines():
        s = ln.strip()
        if not s:
            continue
        try:
            obj = json.loads(s)
        except Exception:
            kept.append(s)
            continue
        if obj.get("delta_id") == target_id or obj.get("batch_id") == target_id:
            removed += 1
        else:
            kept.append(s)
    store_path.write_text("\n".join(kept) + ("\n" if kept else ""), encoding="utf-8")
    return removed


def main() -> int:
    ap = argparse.ArgumentParser(description="将复盘 CSV 可复刻爆款幂等写入 winning_hooks.jsonl（支持按 delta_id/batch_id 回滚）")
    ap.add_argument("csv_path", nargs="?", default="", help="作品数据 CSV 路径")
    ap.add_argument("--store", default="out/winning_hooks.jsonl", help="语料库 jsonl 路径")
    ap.add_argument("--rollback", default="", help="撤回指定的 delta_id 或 batch_id")
    args = ap.parse_args()

    store = Path(args.store)
    if args.rollback:
        removed = rollback_delta(args.rollback.strip(), store)
        print(f"[apply_delta] ROLLBACK -> {store} | target={args.rollback} | removed={removed}")
        return 0
    if not args.csv_path:
        ap.error("请提供 csv_path 或使用 --rollback <id>")
    added, skipped, batch_id = apply_csv_idempotent(Path(args.csv_path), store)
    print(f"[apply_delta] OK -> {store} | batch={batch_id} | added={added} | skipped_duplicate={skipped}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
