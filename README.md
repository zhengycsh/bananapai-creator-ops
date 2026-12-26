<p align="center">
  <img src="./docs/readme-cover.png" alt="创作者底座与复盘工作台" width="100%">
</p>

<p align="center">
  <a href="./CHANGELOG.md"><img alt="Release" src="https://img.shields.io/badge/release-v3.0.0-DC2626?style=flat-square"></a>
  <a href="./LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-111827?style=flat-square"></a>
  <a href="https://agentskills.io"><img alt="Agent Skills" src="https://img.shields.io/badge/Agent_Skills-standard-4B5563?style=flat-square"></a>
  <img alt="Python" src="https://img.shields.io/badge/python-3.9%2B-374151?style=flat-square">
</p>

<p align="center">
  <strong>中文</strong> · <a href="./README.en.md">English</a> ·
  <a href="#快速安装">快速安装</a> ·
  <a href="#直接这样用">使用示例</a> ·
  <a href="#仓库结构">目录结构</a> ·
  <a href="#常见问题与边界">常见问题</a>
</p>

> 做自媒体写到后面，工具越装越多，账号风格却越写越散：每个工具都要重填一遍人设，数据导出后只能瞎看阅读量，新做的小工具又怕把密钥打包发出去。这个仓库管的就是这些杂活。

它把散在各个工具里的账号定位、文件格式、复盘诊断、合规检查和上架打包收口到一起。所有核心脚本只依赖 Python 标准库，装完就能跑。

![6 秒工作流演示：统一 profile.json → pipeline.yaml 契约校验 → 六层漏斗看板 → 幂等回写与安全打包](./docs/workflow_ops.gif)

## 它解决什么问题

| 常见痛点 | 平时怎么做 | 装上它以后 |
| :--- | :--- | :--- |
| 每个工具都要重讲一遍人设 | 复制粘贴几百字提示词，换个窗口就忘 | 维护一份 `profile.json`，支持 3 问冷启动或从历史旧稿反推 |
| 几个工具之间文件格式总打架 | 手工改字段、删括号 | 用 `pipeline.yaml` 固定输入输出字段，`validate_contract.py` 自动核对 |
| 后台数据导出只看播放量 | 涨了不知道为啥，跌了不知道改哪 | 六层漏斗定位卡在点击、首屏、完播还是关注，并观察朱雀分与完播的关系 |
| 重跑表格导致爆款库重复加权 | 手工去重，录错数据不敢改 | SHA-256 幂等回写，重复跑十遍也不重复累加，录错直接 `--rollback` 撤回 |
| 开源或上传 SkillHub 总漏删隐私 | 发出去才发现带了绝对路径或密钥 | `validate_skill.py` 自动拦下密钥、断链、受限协议和劣质 README，过检才准打包 |

## 实测复盘看板效果

![六层内容漏斗复盘看板完整预览：曝光、点击率、可复刻爆款、朱雀分与卡点定位](./docs/funnel_preview.png)

示例数据见 [`assets/sample_metrics.csv`](./assets/sample_metrics.csv)，运行完直接生成可双击打开的纯白单文件 HTML 看板。

## 快速安装

最省事的方式，是把仓库链接发给你的 Agent：

```text
帮我安装这个 skill：https://github.com/zhengycsh/bananapai-creator-ops
```

也可以用 `skills` CLI 一行安装：

```bash
npx skills add zhengycsh/bananapai-creator-ops
```

<details>
<summary><strong>手动安装与各客户端目录对照</strong></summary>

下载仓库压缩包或克隆后，把整个文件夹放进对应工具的 Skills 目录（别只复制单个 `SKILL.md`）：

| 工具 | 全局路径 | 项目路径 |
| :--- | :--- | :--- |
| Claude Code | `~/.claude/skills/creator-ops-hub/` | `.claude/skills/creator-ops-hub/` |
| Codex / 通用 Agent | `~/.agents/skills/creator-ops-hub/` | `.agents/skills/creator-ops-hub/` |
| Cursor | `~/.cursor/skills/creator-ops-hub/` | `.cursor/skills/creator-ops-hub/` |
| WorkBuddy / SkillHub | 上传 `pack_skillhub_zip.py` 生成的 `.zip` 包 | — |

</details>

## 直接这样用

装好之后，不用记命令，直接用中文说话就行：

| 你说 | 会发生什么 |
| :--- | :--- |
| `帮我从这 3 篇旧文章反推一份创作者人设 profile.json。` | 按 `skills/creator-profile/SKILL.md` 归纳高频题材、语气和禁写词，跑校验后交给你核对 |
| `把这份导出的 metrics.csv 做一份六层漏斗复盘看板。` | 输出纯白 HTML 看板、朱雀分与完播相关性观察，并提示每篇真正的掉点环节 |
| `帮我校验这个 Skill 目录，没问题就打包成能上传 SkillHub 的 zip。` | 自动检查密钥、断链、协议和 README 质量，全过才产出 `.zip` 和 `.sha256` |

需要手动在终端跑脚本时：

```bash
# 检查任意仓库 upstream/ 目录的协议合规与 LICENSE 完整性
python scripts/check_upstream_licenses.py ../bananapai-video-factory ../bananapai-gzh-writer

# 校验人设配置与跨仓产物契约
python scripts/validate_profile.py assets/profile.example.json
python scripts/validate_contract.py --stage profile assets/profile.example.json

# 生成六层漏斗复盘看板 + 幂等回写爆款钩子（可按批次撤回）
python scripts/funnel_review.py assets/sample_metrics.csv --html-out out/funnel_report.html
python scripts/apply_delta.py assets/sample_metrics.csv --store out/winning_hooks.jsonl
python scripts/apply_delta.py --rollback <batch_id> --store out/winning_hooks.jsonl

# 新建一个合规的 10 文件 Skill 脚手架
python scripts/new_skill.py my-new-skill --author your-github-handle --out-dir out/

# 检查当前仓库并批量打包多个 Skill
python scripts/validate_skill.py . --check-readme
python scripts/pack_all.py ../bananapai-creator-ops ../bananapai-creator-rules --check-readme
```

## 创作者全套工具导航

你可以只装本仓，也可以按需搭配同系列其他 5 个独立仓库：

| 仓库 | 管哪一环 | 一句话说明 |
| :--- | :--- | :--- |
| [bananapai-radar](https://github.com/zhengycsh/bananapai-radar) | 找选题 | 权威信源 + 20 位科技大佬动态 + 3 小时主动巡检去重 + 飞书卡片 |
| [bananapai-creator-rules](https://github.com/zhengycsh/bananapai-creator-rules) | 立规矩 | 5 条写作规则、整段改前改后对照与共享禁词表 |
| [bananapai-gzh-writer](https://github.com/zhengycsh/bananapai-gzh-writer) | 写长文 | 公众号科技评测工作流、纯黑白灰极简排版与双端校验 |
| [bananapai-xhs-cards](https://github.com/zhengycsh/bananapai-xhs-cards) | 做图卡 | 小红书 3:4 图卡、真图混排、多尺寸封面与原速 GIF 压制 |
| [bananapai-video-factory](https://github.com/zhengycsh/bananapai-video-factory) | 做视频 | 9:16 竖屏 2K 分镜、50 张配方卡、词锁字幕、剪映规划与渲染 QA |
| **bananapai-creator-ops**（本仓） | 管全局 | 人设、契约、漏斗复盘、脚手架与安全打包 |

## 仓库结构

<details>
<summary><strong>展开查看完整目录</strong></summary>

```text
bananapai-creator-ops/
├── SKILL.md                          # 主路由与使用说明
├── VERSION / CHANGELOG.md / LICENSE
├── manifest.json                     # WorkBuddy / SkillHub 清单
├── pipeline.yaml                     # 六仓统一数据契约
├── .claude-plugin/marketplace.json   # 插件市场索引（6 个仓库）
├── agents/openai.yaml                # Codex / Agent 界面元信息
├── skills/creator-profile/SKILL.md   # 独立人设冷启动与反推子 Skill
├── templates/skill-template/         # 完整 10 文件可复制脚手架
├── assets/                           # 人设 Schema、示范 CSV、反推旧稿示例
├── references/                       # 指标字典、草稿箱发布契约、安全审核清单
├── docs/                             # 封面 SVG、工作流 GIF、完整看板预览
├── scripts/                          # 8 个零依赖确定性工具脚本
└── tests/                            # 覆盖全部工具的单元测试
```

</details>

## 常见问题与边界

**它不管什么？**
- 平台后台数据不自动抓取（先手动导出 CSV，避免强绑账号 Cookie 带来封号风险）。
- 公开发文不会无人值守执行；如需接平台投递，请按 [`references/draft_box_publish_contract.md`](./references/draft_box_publish_contract.md) 只推草稿箱并保留 AI 标识声明。
- CSV 里缺失的指标不会凭空补齐或脑补完播掉点。

**需要装第三方包吗？**
不需要。全部 8 个脚本仅使用 Python 3.9+ 标准库。

**如何跑测试确认本地正常？**
```bash
python -m unittest discover -s tests -v
python scripts/validate_skill.py . --check-readme
```

## 路线图

- 增加多账号人设配置切换示例（主号 + 垂直副号）。
- 支持把周报复盘 JSON 直接导出为 Notion / 飞书可读摘要。

## 许可与致谢

本项目采用 [MIT 协议](./LICENSE) 开源，版权归 zhengycsh 所有。设计思路借鉴了 `coreyhaines31/marketingskills`、`vercel-labs/skills`、`obra/superpowers` 与 `SpaceZephyr/creator-buddy` 等开源项目，完整溯源见 [ATTRIBUTION.md](./ATTRIBUTION.md)。
