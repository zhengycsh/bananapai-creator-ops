---
name: creator-ops-hub
description: 创作者运营与 Skill 工程化底座。用于初始化或校验唯一人设 profile.json、校验跨仓库产物契约 pipeline.yaml、诊断平台导出 CSV 的六层内容漏斗并支持幂等回写与回滚、脚手架新建合规 Skill、校验结构/隐私/协议与 README 质量、以及批量打包上传 WorkBuddy/SkillHub 的纯净 .zip。不用于自动无人群发内容或绕过平台风控。
---

# creator-ops-hub

把写稿、做图卡、剪视频几个工具串成一条能反复跑、能复盘、能放心开源的流水线。全部核心脚本只用 Python 3.9+ 标准库。

## 先判断你现在要做什么

- **刚起步，还没统一人设**：读 `skills/creator-profile/SKILL.md`，用 3 问冷启动或历史旧稿反推生成 `profile.json`，再跑 `scripts/validate_profile.py`。
- **发完一批内容想找掉点**：读 `references/metrics.md`，把后台导出的 CSV 交给 `scripts/funnel_review.py`，再视需要用 `scripts/apply_delta.py` 幂等回写爆款钩子（录错可 `--rollback`）。
- **检查上下游文件格式有没有断**：对照 `pipeline.yaml` 运行 `scripts/validate_contract.py --stage <id> <file>`。
- **新建或审查一个 Skill**：用 `scripts/new_skill.py` 复制 10 文件标准脚手架，再用 `scripts/validate_skill.py --check-readme` 检查断链、密钥泄露、协议风险与 README 质量。
- **打包上架 WorkBuddy / SkillHub**：先读 `references/security_audit_checklist.md`，再跑 `scripts/pack_skillhub_zip.py` 或 `scripts/pack_all.py`。
- **涉及把成品发往内容平台**：先读 `references/draft_box_publish_contract.md`，默认只推草稿箱并保留 AI 生成标识声明。

## 常用命令

```bash
python scripts/validate_profile.py assets/profile.example.json
python scripts/validate_contract.py --stage profile assets/profile.example.json
python scripts/funnel_review.py assets/sample_metrics.csv --html-out out/funnel_report.html
python scripts/apply_delta.py assets/sample_metrics.csv --store out/winning_hooks.jsonl
python scripts/new_skill.py my-new-skill --author your-handle --out-dir out/
python scripts/validate_skill.py . --check-readme
python scripts/pack_skillhub_zip.py . -o out/creator-ops-hub.zip
```

## 边界

- 没导出的后台指标不会靠猜补齐。
- 默认不带浏览器 Cookie、不自动公开发文、不上传任何本地私密配置。
