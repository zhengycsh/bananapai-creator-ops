#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""validate_profile.py — Stage 1: 唯一创作者人设源 Schema 与隐私脱敏校验器（零依赖）"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import List, Tuple

HEX_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
SECRET_RE = re.compile(r"ghp_|gho_|sk-[A-Za-z0-9]{16,}|open\.feishu\.cn/open-apis/bot/v2/hook/[A-Za-z0-9\-]{8,}", re.I)


def validate_profile(profile: dict) -> Tuple[List[str], List[str]]:
    errors: List[str] = []
    warnings: List[str] = []
    req = ["account_name", "positioning", "audience", "tracks", "default_video_aspect", "visual_palette", "voice_rules", "banned_words"]
    for k in req:
        if k not in profile or not profile[k]:
            if k != "banned_words" or k not in profile:
                errors.append(f"缺少必填字段：{k}")
    if profile.get("default_video_aspect") != "9:16":
        errors.append("default_video_aspect 建议锁定为 '9:16'")
    pal = profile.get("visual_palette") or {}
    for pk in ("background", "ink", "accent"):
        v = str(pal.get(pk) or "")
        if not HEX_RE.match(v):
            errors.append(f"visual_palette.{pk} 必须是 6 位 HEX 色值（当前：{v!r}）")
    raw = json.dumps(profile, ensure_ascii=False)
    if SECRET_RE.search(raw):
        errors.append("检测到疑似 API Key / Token / Webhook 密钥（严禁写入人设模板）")
    if EMAIL_RE.search(raw):
        warnings.append("检测到邮箱地址；若计划开源，请改为占位符避免泄露隐私")
    if len(str(profile.get("bio_short") or "")) > 80:
        warnings.append("bio_short 超过 80 字，建议精简以便各平台简介通用")
    return errors, warnings


def main() -> int:
    ap = argparse.ArgumentParser(description="校验创作者 profile.json")
    ap.add_argument("profile", help="profile.json 路径")
    args = ap.parse_args()
    data = json.loads(Path(args.profile).read_text(encoding="utf-8-sig"))
    errs, warns = validate_profile(data)
    status = "PASS" if not errs else "FAIL"
    print(f"[validate_profile] {status} | ERROR={len(errs)} | WARN={len(warns)}")
    for e in errs:
        print(f"  ERROR: {e}")
    for w in warns:
        print(f"  WARN:  {w}")
    return 0 if not errs else 1


if __name__ == "__main__":
    raise SystemExit(main())
