---
name: creator-ops-hub
description: 补齐自媒体创作者 16 阶段工程化底座（Stage 1 唯一人设 Schema + Stage 13 六层漏斗纯白复盘看板与幂等语料回写 + Stage 14 新 Skill 模板与隐私/协议 CI 校验 + Stage 16 WorkBuddy/SkillHub 安全打包与草稿箱分发契约）。当用户提到"配置创作者人设"、"做内容数据复盘"、"六层漏斗诊断"、"检查新 Skill 是否合规"或"打包上传 SkillHub"时触发。
---

# creator-ops-hub · 创作者工程化底座与增长中枢

> 把个人散落经验变成**可复用、可审计、零泄露、可四端上架**的创作者操作系统。覆盖 V6.1 蓝图中最后 4 个底座阶段（Stages 1 / 13 / 14 / 16）。

## 四个核心工具（全部零第三方依赖）

1. **Stage 1 · 唯一人设源（`validate_profile.py`）**
   ```bash
   python scripts/validate_profile.py assets/profile.example.json
   ```
   校验账号定位、默认画幅、禁用词表与配色偏好，严禁在开源模板中混入真实邮箱、私有 ID 或 API Key。

2. **Stage 13 · 六层漏斗复盘与幂等回写（`funnel_review.py` + `apply_delta.py`）**
   ```bash
   python scripts/funnel_review.py assets/sample_metrics.csv --html-out out/funnel_report.html
   python scripts/apply_delta.py assets/sample_metrics.csv --store out/winning_hooks.jsonl
   ```
   定位「曝光 → 点击率 → 首屏留存 → 完播/读完 → 互动收藏 → 关注转化」真正掉点；**同一份 CSV 重跑十遍也绝不重复累加（SHA-256 幂等保护）**。

3. **Stage 14 · Skill 合规校验闸门（`validate_skill.py`）**
   ```bash
   python scripts/validate_skill.py /path/to/any-skill
   ```
   检查 frontmatter、`SKILL.md < 500` 行、`manifest.json`、`LICENSE`、**明文密钥/私人路径泄露**、以及 `cinetic` / `PolyForm` / `AGPL` 风险引用。

4. **Stage 16 · WorkBuddy / SkillHub 安全打包（`pack_skillhub_zip.py`）**
   ```bash
   python scripts/pack_skillhub_zip.py /path/to/any-skill -o out/my-skill.zip
   ```
   自动先跑 `validate_skill.py`（未通过拒绝打包），排除 `__pycache__`、`state/`、`.env`、`.git` 后生成干净 `.zip`。
   发布成品到各内容平台时，严格遵守 [references/draft_box_publish_contract.md](references/draft_box_publish_contract.md)（**默认仅推草稿箱 + 强制保留 AI 标识声明**）。
