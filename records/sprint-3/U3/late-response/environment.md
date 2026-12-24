# U3-70-LATE-RESPONSE 环境基线

- 记录时间：2026-12-23 23:45（Asia/Shanghai）
- 任务 ID：U3-70-LATE-RESPONSE（Issue #70）
- 工作区：`SE-Testing-Lab-u3-70`，分支 `test/70-history-late-response`
- 基线 SHA：`77d23d4bf939ea5a111ca667f55b61673a2d4786`（团队 main，工作区干净）
- 模型：`deepseek-flash`（provider `deepseek-official`，当前 DSH 会话记录）；项目经理主会话使用 DSH（DeepSeek Harness）
- 环境：macOS 27.2.1 arm64；系统 Node v24.23.0、Python 3.9.6；Chromium headless shell build 1259；Playwright core 1.58.0（临时工具目录，指定现有 Chromium 可执行文件）
- 被测页面：现有 `sconnect-u3-console` 容器 `http://127.0.0.1:28400`，真实 `sconnect-u3-core` 28480、PostgreSQL 与求解器容器保持运行；同租户测试账号由私有 `accounts.json` 提供，未复制凭据。
- 页面版本核对：容器挂载的 `history.vue` 与基线工作区 SHA-256 一致（`5a139166…a1051`）；未重建或重启页面。
- 已有覆盖：22 项请求测试（历史列表/详情超时与取消）、历史审查中受控超时和换号迟到响应；未覆盖同账号 A/B 的最终 DOM 身份与内容竞态。
- 环境注意：宿主注入的 Git `GIT_CONFIG_COUNT` 缺 `GIT_CONFIG_KEY_0` 导致裸 `git` 报错；只读 Git 命令用 `env -u GIT_CONFIG_COUNT` 绕过，未改全局配置。
