# WorkBuddy / SkillHub / ClawHub 上架安全自检清单

提交 `.zip` 或登记至公开注册表前，必须逐项通过（`scripts/validate_skill.py` 可自动扫描前 5 项）：

1. **零明文密钥与私人信息**：无 API Key、Token、Webhook URL、私有邮箱、飞书/Notion ID、本地用户名路径。
2. **零缓存与状态文件**：排除 `__pycache__/`、`*.pyc`、`state/`、`.env`、`watch_out/`、`out/`。
3. **协议清晰且零混编风险**：附标准 `LICENSE`（MIT / Apache-2.0）与 `ATTRIBUTION.md`，严禁混入 `PolyForm Noncommercial`、`AGPL-3.0`/`GPL-3.0`/`BSL 1.1` 源码或 `cinetic`。
4. **权限声明最小化**：`manifest.json` 的 `permissions` 如实申报 `filesystem` / `network` / `shell`。
5. **文档克制与渐进加载**：`SKILL.md < 500` 行，触发词清晰不泛滥，附脱敏示例与 `tests/`。
6. **无绕过风控逻辑**：不涉及自动破解验证码、刷量、代登账号或未授权爬虫。
