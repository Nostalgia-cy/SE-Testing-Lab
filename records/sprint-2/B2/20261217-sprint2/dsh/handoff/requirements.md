# B2 需求核对交接（requirements，只读）

核对依据：`docs/team-plan/03-backend.md:83-94,110-116`、`docs/architecture.md:59-65`、`docs/backend-sprint2.md:13-115`。未编辑、未运行测试或 runner。

路径缩写：`C=app/deliverable/core/src`；`R=records/sprint-2/B2/20261217-sprint2`；`T=C/application/src/test/java/com/sconnect/server`。

## 逐条结论（a–i）

- **a 倍率边界与转发：已覆盖。** 默认 1.0，闭区间 [0.5,1.5]；边界值、非数值、越界、NaN/溢出均 400；仅显式提交时转发数值，省略时内部正文只有 caseId；转发时只带 caseId 和规范化后的 loadFactor（`C/application/src/main/java/com/sconnect/server/controller/SimulationController.java:47-49,152-164`）。单测覆盖默认/边界转发（`T/controller/SimulationControllerTest.java:207-220`）；父 HTTP 用真实 S1 验证 0.5/0.75/1/1.25/1.5 及解析参考值（`R/http-verification.txt`，PASS 行 1–77 区间）。
- **b 受理/拒绝的历史保存：已覆盖。** 未受理请求（401/403/400/404/413/415、未知算例）在创建 runId 前返回、不写历史；受理后成功与失败都在 `finish` 落库（`SimulationController.java:130-159,166-183,238-251`）；失败枚举含下游受控 4xx/5xx（`C/common/data/src/main/java/com/sconnect/server/common/data/simulation/SimulationRunStatus.java:4-14`）；DB 二选一约束（`C/dao/src/main/resources/sql/schema-entities.sql:1400-1403`）。单测覆盖各下游状态入历史（`SimulationControllerTest.java:285-318`）；父 HTTP“rejected requests leave history empty”“unknown case rejected before history”、S1 断连 503 与恢复入历史（`R/http-verification.txt` 尾部 PASS 行；`R/stored-history.txt:1-13`）。
- **c 失败摘要：已覆盖。** 失败只存最终枚举与同名安全 `errorCode`，`result_json` 为空；列表/详情用 `NON_NULL` 省略 `result`，无栈、下游正文、地址（`SimulationController.java:234-250`；`C/application/src/main/java/com/sconnect/server/controller/SimulationHistoryController.java:32-40,82-92`）。父 HTTP 覆盖失败详情无假结果、503 摘要（`R/http-verification.txt` 末段）；其他受控失败由单测覆盖。
- **d 8192 字节上限：已覆盖（服务层）。** `MAX_RESULT_BYTES=8192`，成功结果按 UTF-8 字节数校验，失败必须无结果（`C/application/src/main/java/com/sconnect/server/service/simulation/SimulationHistoryService.java:18,36-44`）；单测覆盖 8192 接受、8193 拒绝、多字节字符按字节拒绝（`T/service/simulation/SimulationHistoryServiceTest.java:62-81`）；DB 列 `VARCHAR(8192)`（`schema-entities.sql:1397`、`C/application/src/main/data/upgrade/lts/4.4.2.0/schema_update.sql:17`）。
- **e runId/时间/结果：已覆盖。** 受理时、调用下游前生成随机 UUID 和 UTC 毫秒时间，同一 runId 贯穿日志、响应、记录；结果存完整公开响应 JSON；详情解析存储结果；时间由 UTC 毫秒生成 ISO `Z`（`SimulationController.java:166-168,230-231,241-248`；`SimulationHistoryController.java:95-97`；`C/dao/src/main/java/com/sconnect/server/dao/sql/simulation/JdbcSimulationHistoryDao.java:19-37,76-86`）。父 HTTP 核对真实运行的输入、UTC 时间、状态、结果逐一对应且详情 `result` 等于运行响应；单测核对可信身份与时间（`SimulationControllerTest.java:360-388`）。
- **f 分页排序与同时间戳稳定：已覆盖。** 校验 page≥0、pageSize 1–100，默认 0/20；SQL `ORDER BY created_at DESC, run_id DESC` + LIMIT/OFFSET，按相同归属条件计数；空页/末页后空但总数保留，totalPages 空为 0，hasNext 计算正确（`SimulationHistoryController.java:53-66`；`SimulationHistoryService.java:17,53-59`；`JdbcSimulationHistoryDao.java:31-41,64-74`）。父真实 PostgreSQL 证据覆盖 4 条同 createdAt 行在 pageSize 1/2/3/20/100 下稳定倒序且成功/失败混合反序列化（`R/stable-ties.txt:1-7`）；父 HTTP 覆盖 1/2/3/100 分页、越界页、非法范围与完整顺序（`R/http-verification.txt` 中段）。
- **g 两租户两人隔离：已覆盖。** 列表/计数/详情 SQL 一律 `tenant_id=? AND user_id=?`；service 拒绝空/NULL 身份；控制器只取认证 principal，忽略伪造查询参数；仅 `SIMULATION_ENGINEER` 且租户有效的用户可访问（`JdbcSimulationHistoryDao.java:25-41`；`SimulationHistoryService.java:47-66`；`SimulationHistoryController.java:29-30,53-80`）。父 HTTP 用 A1/A2/B1 真实令牌验证同租户他人不可见、跨租户不可见、伪造 owner 查询参数无效、管理员 403；单测覆盖同租户他人/其他租户/伪造字段与角色（`SimulationHistoryControllerTest.java:102-141,154+`）。
- **h 详情 404：已覆盖。** 不存在、同租户他人、其他租户统一 `404 HISTORY_NOT_FOUND`，响应不可区分；仅非法 UUID 为 400（`SimulationHistoryController.java:68-88`）。父 HTTP 验证不可见与不存在响应体不可区分（`R/http-verification.txt`）；单测覆盖同类 404 与 `not-a-uuid`→400（`SimulationHistoryControllerTest.java:102-153`）。
- **i 迁移 4.4.2.0：已由代码与父记录覆盖。** 版本槽 `4.4.2.0` 独立注册（`C/application/src/main/java/com/sconnect/server/service/install/lts/V4_4_2_0Migration.java:16-24`）；升级脚本幂等建表+两索引（`schema_update.sql:9-30`）；新装脚本同构（`schema-entities.sql:1389-1404`、`schema-entities-idx.sql:186-190`）。父记录：空库 `schema_version=4004002000` + 索引/约束（`R/fresh-schema.txt:1-17`）；旧库保留 Sprint 1 哨兵并升到 4.4.2.0（`R/upgraded-schema.txt:1-8`）；日志显示 4.4.1.0→4.4.2.0 并应用 SQL（`R/upgrade-migration.txt:1-7`）。

## 父记录声称与 DSH 独立复跑区分

- 父记录：`R/http-verification.txt` 317 项全 PASS（0 FAIL）；`R/module-tests.txt:258-279` 29/29 通过、BUILD SUCCESS；`R/stable-ties.txt` 7 PASS；两套 schema 与迁移日志如上。这些均由父任务产出，DSH 未独立重跑。
- DSH 独立复跑：模块测试 20/20 通过、退出码 0（`R/dsh/tester/result.txt:1-3`；`R/dsh/tester/stdout.txt:253-265`；命令见 `R/dsh/tester/command.txt:2`），覆盖 `SimulationControllerTest` 12、`SimulationHistoryControllerTest` 4、`SimulationHistoryServiceTest` 4。父记录其余 9 项（Client/角色/鉴权等）未被 DSH 选中复跑。
- DSH 未独立复跑：真实 HTTP 317 项、空库/升级真实 PostgreSQL schema、真实同时间戳稳定排序、启动迁移日志；目前仅为父记录声称。

## 未验证边界与风险（无 a–i 需求级缺项）

1. **非规范 UUID**：`UUID.fromString` 接受 `1-1-1-1-1`（本机 jshell 实测得 `00000001-0001-0001-0001-000000000001`），详情会走查询并返回 404，而非 `backend-sprint2.md:113` 所述“非法 UUID 400”；父证据仅测 `not-a-uuid`。属文档口径边界，不属 a–i 失败。
2. **真实 HTTP 失败矩阵不全**：父 HTTP 仅真实验证 S1 断连 503（及恢复成功）；真实 422/504 与受控下游 4xx 入历史仅有单测（`SimulationControllerTest.java:285-318,390-416`），未走真实 S1。
3. **8192 上限未走 HTTP/真实 DB**：仅 service 单测；超限在控制器异常路径及真实 DB 插入拒绝未验，DB `VARCHAR` 实际按字符计数，字节门禁仅靠 service。
4. **历史库不可用**：仅单测用抛异常 DAO 模拟（`SimulationControllerTest.java:418+`），无真实数据库故障验证；文档已声明该限制。
5. **迁移失败重试**：DDL 失败不提前记版本、可安全重试仅代码注释/文档声称，未做故障注入验证；81 个 POM 版本同步未核对。
6. **同时间戳证据来源**：`stable-ties` 为直接 SQL 夹具验证，不是经 HTTP 写入的真实请求；SQL 排序路径与 HTTP 相同。

**结论**：a–i 均有代码实现且至少一类父证据或 DSH 复跑测试覆盖，未发现需求级缺项。可独立确认的复跑仅模块测试 20 项；HTTP、真实数据库 schema/排序/迁移结论仍依赖父记录。
