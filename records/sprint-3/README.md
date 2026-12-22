# Sprint 3 运行索引

截至 12 月 21 日，按 [E3 候选复验](E3/20261220-integration/report.md)和[归档复核](E3/20261221-archive/report.md) 区分主分支、组员分支和独立复验。主分支为 383de9c，#53 为前端候选。正式版本待冻结。

| 任务与作者 | 来源与材料 | 状态与缺项 |
|---|---|---|
| S3 仿真 · 同学 1 | [#50](https://github.com/k0mondor/SE-Testing-Lab/pull/50) · [实现与 13 项 HTTP 联调](S3/20261219/README.md) · [会话索引](S3/20261219/sessions/index.json) | 已合并。与 B3 联验的 5 份源文件一致，4 份会话中 2 份校验值待 [#55](https://github.com/k0mondor/SE-Testing-Lab/issues/55) 复核 |
| B3 多算例后端 · 同学 2 | [#42](https://github.com/k0mondor/SE-Testing-Lab/issues/42) · [#44](https://github.com/k0mondor/SE-Testing-Lab/pull/44) · [迁移与临时下游验收](B3/20261219-sprint3/README.md) · [正式 S1 联验](B3/20261220-official-s1/README.md) · [接口](../../docs/backend-sprint3.md) · [DSH](B3/20261219-sprint3/dsh/README.md) | 已合并。作者报告父回归 56 项、DSH 独立 34 项、临时下游 183 项及 PostgreSQL 空库、升级、重放通过。正式 S1 联验 198 项通过，归档 16/16 匹配。早期 B3 在 [#58](https://github.com/k0mondor/SE-Testing-Lab/pull/58) 候选上已核实 43/43，主分支尚待合入 |
| U3 控制台 · 同学 3 | [#53](https://github.com/k0mondor/SE-Testing-Lab/pull/53) · [候选说明](https://github.com/Nostalgia-cy/SE-Testing-Lab/blob/9810b3e01b516b83564dc1073c54cbe4b03b8f54/records/sprint-3/U3/README.md) · [历史回归](https://github.com/Nostalgia-cy/SE-Testing-Lab/blob/9810b3e01b516b83564dc1073c54cbe4b03b8f54/records/sprint-3/U3/history-review/README.md) · [DSH](https://github.com/Nostalgia-cy/SE-Testing-Lab/blob/9810b3e01b516b83564dc1073c54cbe4b03b8f54/records/sprint-3/U3/dsh/README.md) | 9810b3e 候选，5 号复跑请求测试 22/22。与 #48 有两处内容冲突，合并方案待确认 |
| 独立回归 · 同学 4 | [分工和验收要求](../../docs/sprint-3-simulation.md) · [第二轮后续 #54](https://github.com/k0mondor/SE-Testing-Lab/issues/54) | 第二轮 [#57](https://github.com/k0mondor/SE-Testing-Lab/pull/57) 的逐项结果为 4 项部分通过、4 项未执行。同一冻结版本上的 T11/T12 及最终回归待收，作者联调不计入本栏 |
| E3 部署与归档 · 同学 5 | [#51](https://github.com/k0mondor/SE-Testing-Lab/issues/51) · [#52 首轮预检](E3/20261220-preflight/report.md) · [后续复验](E3/20261220-integration/report.md) · [12 月 22 日全栈 Docker 实测](E3/20261222-docker/report.md) · [执行索引](E3/README.md) | 离线 77 项通过；已在 `e8eed90` 完成 4.4.2.0→4.4.3.0 保卷升级与空库同构核对、双模型 25 项安全检查、双模型与混合历史压测及 REC-01/02 恢复；HA-01 单副本登记 BLOCKED，#55 与 #57 仍待结项 |
