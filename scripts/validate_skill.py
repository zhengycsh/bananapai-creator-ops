#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""validate_skill.py — v2.0 通用 Agent Skill 结构 / 协议 / 隐私 / README 质量门禁（零依赖）"""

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
BACKTICK_EMOJI_RE = re.compile(r"`[^`]*[❌✅🔥🚀🎯💥✨🎉][^`]*`")
INTERNAL_JARGON_RE = re.compile(r"全绿公开|零源码拷贝|Stage\s+\d+\s*[-–,，]|脱敏开源\s*MIT\s*版")


def check_readme_quality(root: Path) -> Tuple[List[str], List[str]]:
    errs: List[str] = []
    warns: List[str] = []
    rm = root / "README.md"
    if not rm.exists():
        return ["缺少 README.md"], []
    txt = rm.read_text(encoding="utf-8-sig")
    if len(txt) < 1200:
        warns.append(f"README.md 偏短（{len(txt)} 字符 < 1200），建议补齐安装、口令、目录、边界与样例")
    if not (root / "README.en.md").exists():
        warns.append("缺少英文门面 README.en.md")
    if "安装" not in txt and "Install" not in txt:
        errs.append("README.md 缺少安装说明章节")
    if "```" not in txt:
        warns.append("README.md 缺少可复制命令或对话示例")
    if BACKTICK_EMOJI_RE.search(txt):
        errs.append("README.md 反引号代码标签内禁止塞入表情符号（请改为纯文字）")
    if INTERNAL_JARGON_RE.search(txt):
        warns.append("README.md 疑似包含内部工单术语（如 全绿公开/零源码拷贝/Stage XX），建议改为面向用户的清晰描述")
    if not re.search(r"边界|不适合|局限|不管什么|限制|What it does not|Limitations", txt, re.I):
        warns.append("README.md 建议写明适用边界与不做什么")
    return errs, warns


def validate_skill_dir(root: Path, check_readme: bool = False) -> Tuple[List[str], List[str]]:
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
        if len(txt.splitlines()) > 500:
            warnings.append(f"SKILL.md 共 {len(txt.splitlines())} 行，建议精简至 < 500 行")

    if not (root / "tests").exists():
        warnings.append("缺少 tests/ 自动化测试目录")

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

    # Cross-check VERSION matches manifest.json version when both exist.
    vf = root / "VERSION"
    if vf.exists() and mf.exists():
        try:
            ver_txt = vf.read_text(encoding="utf-8-sig").strip().lstrip("vV")
            mv = str(json.loads(mf.read_text(encoding="utf-8-sig")).get("version", "")).strip().lstrip("vV")
            if ver_txt and mv and ver_txt != mv:
                errors.append(f"版本号不一致：VERSION={ver_txt} != manifest.json={mv}")
        except Exception:
            pass

    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(root).as_posix()
        if any(seg in rel for seg in ("__pycache__", ".git/", "state/", "watch_out/", "out/", "node_modules/")):
            continue
        if p.suffix.lower() not in {".md", ".py", ".json", ".yaml", ".yml", ".txt", ".html", ".csv"}:
            continue
        txt = p.read_text(encoding="utf-8", errors="ignore")
        if SECRET_RE.search(txt):
            errors.append(f"[{rel}] 检测到疑似明文密钥或私有凭据路径")
        in_upstream = rel.startswith("upstream/")
        if not in_upstream and p.name not in ("validate_skill.py", "security_audit_checklist.md") and HOME_PATH_RE.search(txt):
            warnings.append(f"[{rel}] 检测到本机用户名绝对路径，建议脱敏为相对路径")
        if not in_upstream and p.suffix.lower() == ".md":
            for tgt in LINK_RE.findall(txt):
                tgt = tgt.strip()
                if tgt.startswith(("http://", "https://", "mailto:", "data:", "/")):
                    continue
                if not (p.parent / tgt).resolve().exists():
                    errors.append(f"[{rel}] 断链（目标不存在）：{tgt}")
        is_allowlisted_doc = (
            p.name in ("validate_skill.py", "gate_licenses.py", "ATTRIBUTION.md", "security_audit_checklist.md", "audio_and_sfx_policy.md")
            or "license-banlist" in txt
            or '"banned_sources"' in txt
            or in_upstream
        )
        if not is_allowlisted_doc and BANNED_RE.search(txt):
            warnings.append(f"[{rel}] 含受限协议/本地私有音频关键词，请复核")

    if check_readme:
        re_errs, re_warns = check_readme_quality(root)
        errors.extend(re_errs)
        warnings.extend(re_warns)

    return errors, warnings


def main() -> int:
    ap = argparse.ArgumentParser(description="校验任意 Skill 目录的结构、协议、隐私与 README 质量")
    ap.add_argument("skill_dir", help="Skill 目录路径")
    ap.add_argument("--check-readme", action="store_true", help="启用 README 专业门面质量门禁")
    args = ap.parse_args()
    errs, warns = validate_skill_dir(Path(args.skill_dir), check_readme=args.check_readme)
    status = "PASS" if not errs else "FAIL"
    print(f"[validate_skill] {status} | {args.skill_dir} | ERROR={len(errs)} | WARN={len(warns)}")
    for e in errs:
        print(f"  ERROR: {e}")
    for w in warns:
        print(f"  WARN:  {w}")
    return 0 if not errs else 1


if __name__ == "__main__":
    raise SystemExit(main())
