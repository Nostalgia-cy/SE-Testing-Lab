# Sprint 3 运行索引

截至 12 月 22 日，#58、#56、#53 已合并。[主分支复验](E3/20261221-main/report.md)使用 e8eed90。早期[候选复验](E3/20261220-integration/report.md)和[归档复核](E3/20261221-archive/report.md)保留原始版本。正式版本待冻结。

| 任务与作者 | 来源与材料 | 状态与缺项 |
|---|---|---|
| S3 仿真 · 同学 1 | [#50](https://github.com/k0mondor/SE-Testing-Lab/pull/50) · [实现与 13 项 HTTP 联调](S3/20261219/README.md) · [会话索引](S3/20261219/sessions/index.json) | 已合并。与 B3 联验的 5 份源文件一致，4 份会话中 2 份校验值待 [#55](https://github.com/k0mondor/SE-Testing-Lab/issues/55) 复核 |
| B3 多算例后端 · 同学 2 | [#42](https://github.com/k0mondor/SE-Testing-Lab/issues/42) · [#44](https://github.com/k0mondor/SE-Testing-Lab/pull/44) · [迁移与临时下游验收](B3/20261219-sprint3/README.md) · [正式 S1 联验](B3/20261220-official-s1/README.md) · [接口](../../docs/backend-sprint3.md) · [DSH](B3/20261219-sprint3/dsh/README.md) | 已合并。作者报告父回归 56 项、DSH 独立 34 项、临时下游 183 项及 PostgreSQL 空库、升级、重放通过。正式 S1 联验 198 项通过，归档 16/16 匹配。早期 B3 的 [#58](https://github.com/k0mondor/SE-Testing-Lab/pull/58) 已合并，主分支复验 43/43 |
| B3 历史质量收尾 · 同学 2 | [#69](https://github.com/k0mondor/SE-Testing-Lab/issues/69) · [DSH 端到端 TDD 记录](B3/history-quality/README.md) · [四角色会话](B3/history-quality/dsh/README.md) · [人工复核](B3/history-quality/human-review.md) | DSH 四角色真实完成需求冻结→red 24 项(16 failures/6 errors)→developer 实现→tester 独立复跑/runner green 24/24→deliver/finalize；retries=0。外层复核独立复跑 24/24，已批准提交 PR |
| U3 控制台 · 同学 3 | [#53](https://github.com/k0mondor/SE-Testing-Lab/pull/53) · [使用说明](U3/README.md) · [彩排](U3/demo.md) · [历史回归](U3/history-review/README.md) · [DSH](U3/dsh/README.md) | 已合并，5 号复跑主分支请求测试 22/22，DSH 清单 12/12。独立页面验收待执行。#48 保留契约修订，页面实现沿用 #53 |
| 独立回归 · 同学 4 | [分工和验收要求](../../docs/sprint-3-simulation.md) · [第二轮后续 #54](https://github.com/k0mondor/SE-Testing-Lab/issues/54) | 第二轮 [#57](https://github.com/k0mondor/SE-Testing-Lab/pull/57) 已合并，INT 保留 25 项阻塞和 1 项未执行。同一冻结版本上的 T11/T12 及最终回归待收，作者联调不计入本栏 |
| E3 部署与归档 · 同学 5 | [#51](https://github.com/k0mondor/SE-Testing-Lab/issues/51) · [#52 首轮预检](E3/20261220-preflight/report.md) · [后续复验](E3/20261220-integration/report.md) · [12 月 22 日全栈实测](E3/20261222-docker/report.md) · [组长复核](E3/20261222-docker/review.md) · [补证与干净部署](E3/20261222-followup/report.md) · [HA-01 实测](E3/20261223-ha01/report.md) · [执行索引](E3/README.md) | 离线 77 项通过；已在 `218fd6e` 补齐升级原始状态/迁移日志/重启乱序快照、独立空库完整安装启动与双模型实测（`allPassed=true`）及新版 `run_perf.py` 双模型与混合历史复测。HA-01 当时单副本登记 BLOCKED，已由 2026-12-23 双副本实测替代；#55 已在 `77d23d4` 独立复验 4/4 PASS（[复验记录](E3/20261224-audit55/report.md)），#54 仍由对应成员跟进 |

## 非功能实测版本与结论（E3-HA01-20261223 收尾）

按证据实际版本对账；PERF/SEC/REC 沿用既有证据与结论，不改写历史数据。20261222 各报告中的 HA-01 BLOCKED 为当时状态，以本表 HA 行为准。

| 项目 | 实际版本 | 证据 | 结论 |
|---|---|---|---|
| PERF | `218fd6e`（证据提交 `92d3fd6`） | [双模型性能](E3/20261222-followup/evidence/perf-two-bus.json) · [三节点与混合历史](E3/20261222-followup/evidence/perf-three-bus-and-history.json) | 新版 `run_perf.py` 复测双模型与混合历史，错误率 0%；结论沿用 `20261222-followup` 报告，不重写原数据 |
| SEC | `e8eed90`（证据提交 `b866936`） | [安全证据](E3/20261222-docker/evidence/security.json) | 25/25 双模型校验通过，响应无堆栈/SQL/内网地址/路径泄漏；沿用 `20261222-docker` 报告范围 |
| REC | `e8eed90`（证据提交 `b866936`） | [恢复证据](E3/20261222-docker/evidence/resilience.json) | 单副本停启与 Core 重启恢复（REC-01/02）通过；HA-01 当时为 BLOCKED，以 HA 行替代 |
| HA | `77d23d4` + 本次未提交工作区改动（`test/67-ha01-failover`） | [最终采集](E3/20261223-ha01/evidence/ha01-failover-final3.json) · [报告](E3/20261223-ha01/report.md) · [Git 字节清单](E3/20261223-ha01/SHA256SUMS.git.txt) | 两场景三窗口均通过：正常双副本服务、停任一副本另一副本接管、恢复后重新入流；历史一一对应无重复；仅仿真层，代理/Core/数据库/宿主机均为单点 |
