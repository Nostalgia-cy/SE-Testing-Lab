# Sprint 2 DSH 过程材料索引

更新时间：2026-12-20。本文只索引仓库中已经实际导出的 Sprint 2 DSH 记录，不生成或改写 DSH 会话 ID。X/Y/INT 是本阶段功能验收的归档分类；各分类对应的原始 DSH 任务 ID 见下表。

| 分类 | 验收侧重点 | 实际 DSH 任务 ID | 原始归档 | 独立测试结果 |
|---|---|---|---|---|
| X | 原版/前端页面与历史分页、详情交互 | `U2-DSH-20261218-CANDIDATE-REVIEW` | [DSH README](../U2/20261218-local-integration/dsh/README.md)、[会话索引](../U2/20261218-local-integration/dsh/session-index.json)、[测试输出](../U2/20261218-local-integration/dsh/tester-stdout.txt) | 请求套件 10/10 通过；类型检查、生产构建和真实浏览器复测结果均有联调记录 |
| Y | 仿真倍率、边界、数值转发与独立性 | S2 四角色会话（2026-12-15） | [会话索引](../S2/20261215-factor/sessions/index.json)、[运行记录](../S2/20261215-factor/README.md)、[真实传输](../S2/20261215-factor/integration.txt) | 倍率边界与因子单元/集成检查已归档；不把本记录冒充 T2 三账号系统实测 |
| INT | 后端历史、分页、隔离、迁移及反馈修复 | `B2-DSH-20261217`；反馈复核 `B2-DSH-20261218-FEEDBACK` | [B2 首轮/R2 DSH](../B2/20261217-sprint2/dsh/README.md)、[反馈复核 DSH](../B2/20261218-review-fixes/dsh/README.md) | R2 模块复跑 23/23 通过；反馈复核 24/24 通过；真实 HTTP/DB 父证据与 DSH 独立复跑边界已在原报告中区分 |

## 过程材料完整性

- 每个归档都保留项目经理主会话、requirements、developer、tester 角色的可见导出或会话索引。
- B2 还保留首轮/复核交接、测试命令、stdout/stderr、退出码和报告；U2 保留四角色会话、复测输出与源码快照校验；S2 保留四角色会话索引和测试工程师记录。
- 原始 DSH runtime、令牌、密码和密钥不进入仓库；材料中的测试结论按“DSH 独立复跑”与“父任务证据审阅”分别标注。
- 本索引不把第三阶段 T11/T12/FINAL 纳入本次收尾。

## T2 同学 4 独立执行

三账号 Core 实测的原始记录在 [t2-20261220-actual.txt](t2-20261220-actual.txt)，结果清单在 [results.json](results.json)。该执行覆盖默认/显式倍率、边界与非法输入、历史详情、分页排序、重复/并发 runId，以及同租户和跨租户隔离。
