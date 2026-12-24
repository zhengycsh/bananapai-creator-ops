#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""validate_skill.py — Stage 14: 通用 Agent Skill 结构 / 协议 / 隐私泄露校验器（零依赖）"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import List, Tuple

SECRET_RE = re.compile(
    r"ghp_[A-Za-z0-9]{10,}|gho_[A-Za-z0-9]{10,}|sk-[A-Za-z0-9]{16,}|"
    r"open\.feishu\.cn/open-apis/bot/v2/hook/[A-Za-z0-9\-]{8,}|api_keys\.json",
    re.I,
)
HOME_PATH_RE = re.compile(r"C:\\Users\\[A-Za-z0-9_]+|/Users/[A-Za-z0-9_]+", re.I)
BANNED_RE = re.compile(r"polyform\s+noncommercial|sfx_xiaolin_uvr", re.I)


LINK_RE = re.compile(r"\[[^\]]*\]\(([^)#]+)(?:#[^)]*)?\)")


def validate_skill_dir(root: Path) -> Tuple[List[str], List[str]]:
    errors: List[str] = []
    warnings: List[str] = []

    sk_md = root / "SKILL.md"
    if not sk_md.exists():
        errors.append("缺少 SKILL.md")
    else:
        txt = sk_md.read_text(encoding="utf-8-sig")
        if not txt.startswith("---"):
            errors.append("SKILL.md 缺少 YAML frontmatter")
        else:
            fm = txt.split("---", 2)[1] if txt.count("---") >= 2 else ""
            if "name:" not in fm or "description:" not in fm:
                errors.append("SKILL.md frontmatter 缺少 name 或 description")
        lines = txt.splitlines()
        if len(lines) > 500:
            warnings.append(f"SKILL.md 共 {len(lines)} 行，建议精简至 < 500 行（渐进加载）")

    if not (root / "tests").exists():
        warnings.append("缺少 tests/ 自动化测试目录（建议补齐 TDD 验证）")

    mf = root / "manifest.json"
    if not mf.exists():
        errors.append("缺少 manifest.json（WorkBuddy / SkillHub 必备）")
    else:
        try:
            d = json.loads(mf.read_text(encoding="utf-8-sig"))
            for k in ("name", "version", "license", "description"):
                if not d.get(k):
                    errors.append(f"manifest.json 缺少字段：{k}")
        except Exception as exc:
            errors.append(f"manifest.json 解析失败：{exc}")

    if not (root / "LICENSE").exists():
        errors.append("缺少 LICENSE 文件")

    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(root).as_posix()
        if any(seg in rel for seg in ("__pycache__", ".git/", "state/", "watch_out/", "out/")):
            continue
        if p.suffix.lower() not in {".md", ".py", ".json", ".yaml", ".yml", ".txt", ".html", ".csv"}:
            continue
        txt = p.read_text(encoding="utf-8", errors="ignore")
        if SECRET_RE.search(txt):
            errors.append(f"[{rel}] 检测到疑似明文密钥或私有凭据路径")
        if p.name not in ("validate_skill.py", "security_audit_checklist.md") and HOME_PATH_RE.search(txt):
            warnings.append(f"[{rel}] 检测到本机用户名绝对路径，建议脱敏为相对路径")
        if p.suffix.lower() == ".md":
            for tgt in LINK_RE.findall(txt):
                tgt = tgt.strip()
                if tgt.startswith(("http://", "https://", "mailto:", "data:", "/")):
                    continue
                if not (p.parent / tgt).resolve().exists():
                    errors.append(f"[{rel}] 断链（目标不存在）：{tgt}")
        if p.name not in ("validate_skill.py", "gate_licenses.py", "ATTRIBUTION.md", "security_audit_checklist.md") and BANNED_RE.search(txt):
            warnings.append(f"[{rel}] 含受限协议/本地私有音频关键词，请复核")

    return errors, warnings


def main() -> int:
    ap = argparse.ArgumentParser(description="校验任意 Skill 目录的结构、协议与隐私安全")
    ap.add_argument("skill_dir", help="Skill 目录路径")
    args = ap.parse_args()
    errs, warns = validate_skill_dir(Path(args.skill_dir))
    status = "PASS" if not errs else "FAIL"
    print(f"[validate_skill] {status} | {args.skill_dir} | ERROR={len(errs)} | WARN={len(warns)}")
    for e in errs:
        print(f"  ERROR: {e}")
    for w in warns:
        print(f"  WARN:  {w}")
    return 0 if not errs else 1


if __name__ == "__main__":
    raise SystemExit(main())
