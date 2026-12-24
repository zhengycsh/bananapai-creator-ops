# bananapai-creator-ops

> **创作者底座与增长闭环中枢（Skill ID: `creator-ops-hub` · v1.5.0 · MIT）**
>
> **统一 `bananapai-` 开源 16 阶段全家桶的最后 4 环：Stage 1 唯一人设源 · Stage 13 六层漏斗纯白复盘与幂等回写 · Stage 14 新 Skill 模板与安全 CI 校验 · Stage 16 `.claude-plugin/marketplace.json` + WorkBuddy/SkillHub 安全 `.zip` 打包。**

![六层漏斗纯白极简复盘看板实测预览](docs/funnel_preview.png)

## 16 阶段全家桶总览（6/6 仓库全绿公开）

| 仓库 | 覆盖阶段 | 核心定位 |
| :--- | :--- | :--- |
| **[bananapai-radar](https://github.com/zhengycsh/bananapai-radar)** | Stage 2 | 17 权威源 + 20 科技大佬 + X 原帖 ≥40% + 3h 巡检 + 飞书 Schema 2.0 纯白卡片 |
| **[bananapai-creator-rules](https://github.com/zhengycsh/bananapai-creator-rules)** | Stage 15 | 5 条 AI 博主写作铁律（10 组 `❌/✅` + `Humanizer-zh` 原则 + 自检脚本） |
| **[bananapai-gzh-writer](https://github.com/zhengycsh/bananapai-gzh-writer)** | Stages 3–6 | 公众号评测长文（真图门禁 + 去 AI 味 ≤10 + 一键 Markdown→纯白 HTML） |
| **[bananapai-xhs-cards](https://github.com/zhengycsh/bananapai-xhs-cards)** | Stages 7, 12 | 小红书纯白 3:4 图卡工厂（零生图 API + 3 套主题 + 同步 `900×383` 封面） |
| **[bananapai-video-factory](https://github.com/zhengycsh/bananapai-video-factory)** | Stages 8–11 | 9:16 2K 短视频工厂（28 卡图鉴 + 词锁对齐 + 剪映草稿规划 + 纯数学 SFX） |
| **`bananapai-creator-ops`**（本仓） | **Stages 1, 13, 14, 16** | **人设 Schema + 六层漏斗纯白复盘 + 幂等回写 + SkillHub 安全打包** |

## 快速开始（全部零第三方依赖）

```bash
# Stage 1: 校验创作者人设配置
python scripts/validate_profile.py assets/profile.example.json

# Stage 13: 生成六层漏斗诊断纯白 HTML 看板 + 幂等回写爆款库
python scripts/funnel_review.py assets/sample_metrics.csv --html-out out/funnel_report.html
python scripts/apply_delta.py assets/sample_metrics.csv --store out/winning_hooks.jsonl

# Stage 14: 校验任意 Skill 目录（结构/协议/隐私/禁用库）
python scripts/validate_skill.py ../bananapai-xhs-cards

# Stage 16: 安全打包为可上传 WorkBuddy / SkillHub / ClawHub 的纯净 .zip
python scripts/pack_skillhub_zip.py ../bananapai-xhs-cards -o out/bananapai-xhs-cards.zip
```

## 上游灵感与协议

灵感借鉴自 `coreyhaines31/marketingskills`、`vercel-labs/skills`、`obra/superpowers` 与 `dreammis/social-auto-upload`（零源码拷贝，详见 [ATTRIBUTION.md](ATTRIBUTION.md)）。
**MIT License** · Copyright (c) 2026 zhengycsh。
