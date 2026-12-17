# B2-DSH-20261217 实现后独立审计与模块回归结论

范围：仅对本地 Sprint 2 后端候选实现做只读审计与模块回归；未改源码/测试/docs/配置，未提交推送，未调用 evidence_runner 的 init/red/green/deliver（本任务为已有通过实现上的审计回归，不制造 red/green）。三角色独立工作，最终正文见 `handoff/`。

## 实际复跑结果
- 命令：`GIT_CONFIG_COUNT=0 mvn -o -B -ntp -nsu -f app/deliverable/core/src/application/pom.xml -Dtest=SimulationControllerTest,SimulationHistoryControllerTest,SimulationHistoryServiceTest -Dsurefire.failIfNoSpecifiedTests=false test`
- 退出码 0，耗时 20.52 s；20 项测试通过（SimulationControllerTest 12、SimulationHistoryControllerTest 4、SimulationHistoryServiceTest 4），0 失败/0 错误/0 跳过。
- 原始输出：`tester/command.txt`、`tester/stdout.txt`、`tester/stderr.txt`、`tester/result.txt`；surefire 报告在忽略的 `target/` 下。`stderr.txt` 仅 JDK Unsafe 弃用警告。

## 审计结论
- 需求：B2-a/B2-b 九项（倍率边界与转发、受理/拒绝落库、失败摘要、8192 字节上限、runId/时间/结果、分页与同时间戳稳定排序、两租户两人隔离、详情 404、4.4.2.0 迁移）均有代码与至少一类证据覆盖，未发现需求级缺项。
- 代码：五处高风险点通过；持久化异常主路径会传播回滚、不伪装成功、不重试、不重复落库。
- 真实缺陷（低概率）：约束类持久化异常经 `SconnectErrorResponseHandler` 映射为 400 并回显约束名，语义上把服务端故障报成客户端错误（正常路径服务预校验使其几乎不可达）。
- 非阻断风险：DB 列 `VARCHAR(8192)` 按字符计数，8192 字节门禁仅在服务层；保存失败时下游已算完的结果丢失且无幂等键；通用 500 回显异常消息；`docs/backend-sprint2.md` 的“非法 UUID 400”与 `UUID.fromString` 对非规范串的 404 行为有口径差异；父子任务 README 索引数量表述不一致。
- 父证据对照：倍率、失败留档/拒绝不落库、4.4.2.0 迁移、同时间戳分页的父结论与原始记录一致；隔离证据存在缺口——只测了 A2 看不到 A1，未测 A1 看不到 A2 的 4 条记录，不能声称反向“互不可见”。

## 仍未由本 DSH 独立验证
- 真实 HTTP 317 项、S1/pandapower、PostgreSQL 空库/升级 schema、启动迁移日志、同时间戳稳定排序均只审阅父记录，未独立复跑（所需外部进程/数据库/凭据不在本任务范围）；父模块测试其余 4 类 9 项未重跑。
- 真实下游 422/504/受控 4xx 入历史、8192 上限经 HTTP/DB、数据库故障注入、迁移失败重试、并发与多组同时间戳未验证；迁移/schema 一致性无自动化测试。

本报告为 DSH 内实现后自审与模块回归结论，不等同于组长或同学4的系统验收。
