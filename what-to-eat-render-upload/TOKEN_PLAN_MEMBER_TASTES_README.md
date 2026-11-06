# 2026-11-06 Token Plan 与成员喜好

## 改动
- 新千问 Token Plan Key 对应专属接口；模型继续为 qwen3.8-flash。
- qwen_client 自动识别 sk-sp- Key，使用 https://token-plan.maas.qianwenaiapi.com/compatible-mode/v1；旧项目 Key 沿用旧地址。
- 可用 QWEN_BASE_URL 显式指定兼容接口基础地址。
- 多人房间展示已提交成员的喜欢、不喜欢、辣度及本次想法。只展示提交时的口味快照，修改档案后需重新提交。
- 未加入及已退出者无权读取；不额外公开完整私人档案。
- 保留干炒牛河具体菜名修复与此前所有改动。

## 更新线上
1. GitHub 仓库根页上传整个 what-to-eat-render-upload 文件夹，覆盖同名目录，Commit changes。
2. Render → what-to-eat → Environment，更新 QWEN_API_KEY 为用户 api plan.txt 中的新 Key。
3. 如之前设置过 QWEN_BASE_URL，请改为 https://token-plan.maas.qianwenaiapi.com/compatible-mode/v1；未设置则代码自动选择。QWEN_MODEL 继续 qwen3.8-flash。
4. Save/redeploy 后确认 Live，再测试个人推荐和多人房间。

密钥不包含在包中；不要把 api plan.txt 或本地吃什么API key.txt 上传GitHub。
本地验证：221项后台测试、3项接口地址测试通过，Node语法和成员入口/转义检查通过；两个账号浏览器验证通过，新Key真实JSON调用通过。线上仍待更新。
