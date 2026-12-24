# B3-HQ-DSH-20261223 四角色会话

日期：2026-12-23。Issue [#69](https://github.com/k0mondor/SE-Testing-Lab/issues/69)，执行分支 `feat/69-history-quality`，起点 `77d23d4bf939ea5a111ca667f55b61673a2d4786`。DSH 0.2.2-rc.5，沿用本机已配置的 `deepseek-official` / `deepseek-flash`，推理等级 High。

项目经理主会话实际调用三次 `subagent` 工具，分别指定 `agent_preset=requirements-analyst`、`developer`、`test-engineer`；三个子会话的 `parentSession` 都指向主会话。会话 ID、模型、源会话 SHA-256 和可见事件数见 [sessions/index.json](sessions/index.json)。

| 角色 | Agent 预设 | 会话 ID | 可见事件 | 本任务实际工作 |
|---|---|---|---:|---|
| 项目经理 | `project-manager` | `session-d76b855f-0aeb-4fa7-83a5-01322ffb6559` | 94 | 初始化 runner；分派三阶段；在 red 后确认功能失败原因；调度独立复跑；收交付并 finalize |
| 需求分析师 | `requirements-analyst` | `75df448f-a551-4d6f-b449-bae57922abba` | 53 | 只读核对真实历史契约、旧校验和旧 PERF 记录，冻结样本、原因码、首页范围与末次响应字段 |
| 测试工程师 | `test-engineer` | `fbf823cb-4cff-4c82-81aa-5229a75af0be` | 36 | 在实现修改前编写并冻结离线断言；实现修改后独立复跑同一验收入口 |
| 开发工程师 | `developer` | `94cc706c-d363-4b93-b383-9e2b301c06ca` | 36 | 仅在 red 被确认后最小修改 `run_perf.py` 与判定说明，未改冻结测试 |

## 真实工作流

运行证据在 [../run/report.md](../run/report.md)，完整原始输出和 runner 状态以 [../run/state.json](../run/state.json)、[../run/events.jsonl](../run/events.jsonl) 为准。阶段顺序为 `init → requirements → red → confirm-red → green → deliver × 3 → finalize`：

1. 项目经理先初始化 runner；发现把 `tests/performance` 整体作为冻结目录会把待改实现 `run_perf.py` 算入测试指纹后，保留该次初始化为 [../attempt1-runner-scope/](../attempt1-runner-scope/state.json)。外层协调人只就目录范围回复了一条指导，没有提供测试或实现；最终把新测试放入独立包 `tests/performance/history_quality/`，以该目录作 `--tests`，验收入口仍是 `python3 -B -m unittest discover -s tests/performance -v`。
2. requirements 批准后，tester 先写测试。项目经理实际执行 red：24 项中 16 failures、6 errors、exit 1，均为目标行为缺失/旧签名不含 `page`，无导入、语法或环境错误；确认后才启动 developer。
3. developer 修改实现后，tester 独立复跑 24/24；项目经理用同一命令、同一冻结测试指纹执行 green，24/24、exit 0；再分别核对 requirements、developer、tester 产物并 finalize。`retries=0`。

外层人工复核及最终审批见 [../human-review.md](../human-review.md)。

## 会话导出范围

`sessions/*.md` 由 `export_sessions.py` 从本机 DSH `session.v4.jsonl.zstd` 导出：保留实际用户/父 Agent 输入、助手可见结论、工具调用参数及实际结果；排除模型内部 reasoning、系统提示、握手、轮询、用量和凭据。原始 `.runtime` 会话、模型密钥及本地访问令牌不入库，`index.json` 保存源压缩文件的 SHA-256 以便本机核对。导出中的 `offline-user`、`offline-pass`、`offline-token` 是离线单元测试中的假值，不是真实凭据。

runner 记录的是显式阶段操作、命令输出与角色交付文件，不等同于 DSH 硬隔离；四角色实际协作范围仍以本目录的真实会话导出为准。
