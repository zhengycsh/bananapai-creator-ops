# Changelog

## 2.5.0 (2026-12-25)

- 重绘瑞士网格漏斗 SVG 封面与动态漏斗瓶颈 GIF；`funnel_review.py` 新增「好内容被标题埋没 / 开头未兑现标题承诺 / 有共鸣缺收藏锚点」三类交叉归因，看板升级为 `#FAF9F6` 棉白底 + 衬线大字 KPI。
- 同步 `.claude-plugin/marketplace.json` 全部 6 个仓库的最新版本号。

## 2.0.0 (2026-12-24)

- 重写 `README.md` 并新增 `README.en.md`、`docs/readme-cover.svg`、`docs/workflow_ops.gif` 与完整未截断 `docs/funnel_preview.png`。
- 新增 `pipeline.yaml` 与 `scripts/validate_contract.py`，统一 6 个仓库之间的产物字段契约。
- 新增独立子 Skill `skills/creator-profile/SKILL.md`（3 问冷启动 + 历史文章反推人设 + 平台字数硬约束）。
- 新增 `references/metrics.md` 指标口径字典，升级 `funnel_review.py`（支持「转视频完播」与朱雀分相关性观察）与 `apply_delta.py`（支持 `delta_history.jsonl` 与 `--rollback` 撤回）。
- 升级 `templates/skill-template/` 为完整 10 文件脚手架，并补齐完整 MIT 协议文本与 `agents/openai.yaml`。
- 升级 `validate_skill.py` 支持 `--check-readme` 门面检查与 `# license-banlist` 白名单；新增 `scripts/pack_all.py` 一键批量校验打包。
- 同步 `.claude-plugin/marketplace.json` 全部 6 个仓库的新版本号。

## 1.5.0 (2026-12-24)

- 初始公开版本：基础人设 Schema、中英文 CSV 漏斗诊断、幂等回写、结构校验与单仓 `.zip` 打包。
