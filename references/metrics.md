# 六层内容漏斗指标口径与归因字典

本文件定义 `scripts/funnel_review.py` 与 `scripts/apply_delta.py` 使用的全部指标口径。**没有导出的字段一律留空或显示 0，严禁脑补完播掉点或假装知道未采集数据。**

## 一、六层漏斗公式

| 层级 | 字段 | 计算公式 | 健康参考线（经验值，因赛道而异） | 偏弱时的第一排查方向 |
| :--- | :--- | :--- | :--- | :--- |
| 1. 曝光 | `impressions` | 平台后台原生展现/曝光数 | 基线分母 | 检查发布时间段与选题是否大众关心 |
| 2. 点击 | `ctr_pct` | `clicks / impressions × 100%` | ≥ 6%（≥ 8% 为强钩子） | 标题是否含黑话/无反差，封面是否清晰 |
| 3. 首屏留存 | `stay_3s_pct` | 前 3 秒播放留存 / 首屏停留率 | ≥ 60% | 砍掉铺垫寒暄，首帧/首行直接扔真图或冲突 |
| 4. 完播/读完 | `comp_pct` | 完播率 / 读完率 | ≥ 40% | 单段过长（手机屏超 4 行）或画面停超过 4 秒 |
| 5. 互动价值 | `eng_pct` | `(saves + shares) / clicks × 100%` | ≥ 12%（≥ 20% 易二次推荐） | 缺可直接对照的表、步骤清单或截图金句 |
| 6. 关注转化 | `fol_pct` | `follows / clicks × 100%` | ≥ 3% | 账号辨识度模糊，文末缺系列记忆点 |

## 二、跨体裁与去 AI 味扩展字段

| 字段 | 中文别名 | 用途 |
| :--- | :--- | :--- |
| `zhuque_score` | `朱雀分` / `ai分` | 配合阅读量与读完率做相关性观察，区分「低分仍扑街（选题问题）」和「高分掉完播（文字塑料感）」 |
| `video_comp_rate` | `转视频完播` / `跨体裁完播` | 衡量同一份选题从图文「一鱼多吃」改成 9:16 竖屏视频后的留存衰减 |
| `source_article_id` | `源文章id` | 关联图文与衍生小红书/视频，便于横向对比哪个体裁最吃该题材 |

## 三、幂等回写与安全回滚规则

- `delta_id` 由 `id | platform | title | impressions | clicks` 的 SHA-256 前 16 位确定性生成。
- 同一份 CSV 重复执行 `apply_delta.py`，所有已存在 `delta_id` 自动跳过（`skipped_duplicate` 计数），绝不重复加权。
- 每次追加同时向同目录 `delta_history.jsonl` 记录批次时间与新增条数；发现某批 CSV 录错数据时，直接执行：

```bash
python scripts/apply_delta.py --rollback <delta_id> --store out/winning_hooks.jsonl
```
