# 多平台安全分发与草稿箱契约

当配合 [`dreammis/social-auto-upload`](https://github.com/dreammis/social-auto-upload)（MIT）等开源工具进行分发时，必须遵守以下三条底线：

1. **默认只推草稿箱（`publish_mode: "draft_only"`）**：严禁无人值守全自动群发公开内容；必须经创作者人工扫一眼标题、封面与引用来源后再点发布。
2. **AI 标识合规**：凡含 AI 辅助生成或合成的图片/音频/视频素材，必须在平台发布字段中勾选并显式标注 AI 生成标识。
3. **账号 Cookie 零入库**：登录态文件仅保留在本地 `.gitignore` 私有目录，绝不进入仓库或 `.zip` 分发包。
