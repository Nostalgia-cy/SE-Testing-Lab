# B2-DSH-20261217 R2 复核交接（requirements，只读）

核对对象：最终代码与 `records/sprint-2/B2/20261217-sprint2/`（下称 `R`）最终证据；依据 `docs/backend-sprint2.md:13-115`、`docs/architecture.md:59-65`、`docs/team-plan/03-backend.md:83-94,110-116`。未编辑、未运行测试/runner；未沿用首轮结论。
路径缩写：`C=app/deliverable/core/src`；`T=C/application/src/test/java/com/sconnect/server`。

## 首轮问题关闭情况（a–g）

- **a 非规范 UUID：已关闭（代码+单测）**。`id.toString().equalsIgnoreCase(runId)` 只接受规范 8-4-4-4-12、十六进制大小写均允许，`1-1-1-1-1` 返回 400（`C/application/src/main/java/com/sconnect/server/controller/SimulationHistoryController.java:70-79`；`T/controller/SimulationHistoryControllerTest.java:149-155`）。父 HTTP 仍只测 `not-a-uuid`，大写路径无直接用例（残余边界）。
- **b 反向隔离：已关闭**。`stable-ties` 改用 A2 夹具：A2 只见自己的 4 条；A1 总数 8、ID 与 A2 四条不相交、读 A2 详情 404（`R/stable-ties.txt:8`；`R/verify_stable_ties.py:29-59`）。为父记录实网验证，DSH 未复跑。
- **c 升级前原始查询：已补**。`R/upgrade-before.txt:1-3`：`schema_version=4004001000`、`simulation_history_tables=0`、哨兵 `updated_rows=1`；随后升级日志/升级后 schema 与之一致（`R/upgrade-migration.txt:1-7`、`R/upgraded-schema.txt:1-8`）。父记录。
- **d SchemaTest 与 32 项：已补**。`SimulationHistorySchemaTest` 2 项：空库/升级 DDL 归一化后相等、两索引存在、`octet_length<=8192`、状态白名单、`error_code=status`、4.4.1.0 槽不含历史表（`T/service/simulation/SimulationHistorySchemaTest.java:47-87`）。父 `R/module-tests.txt:258-281`：32 项、0 失败/错误/跳过、BUILD SUCCESS（历史控制器 4、控制器 12、服务 5、schema 2、客户端 3、校验 3、角色分配 2、JWT 1）。
- **e 持久化异常/DB 约束：已补（父记录）**。最终 DB 约束加入字节上限、状态白名单、错误码等于状态（`C/dao/src/main/resources/sql/schema-entities.sql:1389-1406`、`C/application/src/main/data/upgrade/lts/4.4.2.0/schema_update.sql:9-32`）；`R/database-constraints.txt:1-8` 直接对最终库验证 7 类 `23514` + 重复主键 `23505`；`R/database-failure.txt:1-2` 触发器令真实写入失败：500 `GENERAL`/固定 ASCII 消息、无泄漏、回滚后 A1 仍 8 条。服务把 DAO 异常包成固定消息并保留原因（`C/application/src/main/java/com/sconnect/server/service/simulation/SimulationHistoryService.java:44-49`、`.../SimulationHistoryPersistenceException.java:7-14`）。
- **f 已知初始化数据问题：已记录**。`R/install-data-repair.json:1-11` 记录 `target/sc-data` 下 `dashboards.json` 无效 Base64 及修复前 SHA；README 称用既有修复脚本，原始应用资料未改。仅修构建副本、无修复后哈希；“已修复”由后续启动/升级成功间接支持。属仓库既有初始化数据问题，不是 B2 功能缺陷。
- **g 317 检查 SHA：一致**。本机实算 `http-evidence.json` SHA-256 = `8f1993b8…f3a6`，与 `R/http-verification.txt:318` 声明一致；`http-evidence.json` 的 `checks` 长度 317，`http-verification.txt` 0 个 FAIL、317 个检查 PASS + 1 行完成摘要；`R/verify_sprint2.py:413-414` 对证据文件求哈希。一致。

## B2-a/B2-b 九项最终状态

- **a 倍率边界与转发：已覆盖**（代码未变；`SimulationController.java:47-49,152-164`；真实 S1 HTTP 0.5/0.75/1/1.25/1.5/默认及解析参考值；单测包含在 DSH 复跑）。
- **b 受理/拒绝落库：已覆盖**。预拒绝不写；受理后成功/失败均写（`SimulationController.java:130-159,166-183,238-251`）；父 HTTP 拒绝后历史为空、未知算例不写、S1 断连 503 入历史；真实 DB 写入失败不伪成功且不重算（`R/database-failure.txt`）。下游受控 4xx 入历史仍仅单测。
- **c 失败摘要：已覆盖**。只存状态与同名 `errorCode`，无结果/栈/下游正文（`SimulationController.java:234-250`；`SimulationHistoryController.java:32-40,82-90`）；真实 503 与 DB 失败安全响应已验证。
- **d 8192 字节上限：已覆盖（服务+DB 双闸）**。服务按 UTF-8 字节拒绝（`SimulationHistoryService.java:18,36-40`；单测 8192 收/8193 拒/多字节 8195 拒）；DB `VARCHAR(8192)` + `octet_length<=8192`，`database-constraints.txt:7` 验证字符合规但字节超限被拒。未以 8192 字节结果走真实 HTTP。
- **e runId/时间/结果：已覆盖**（`SimulationController.java:166-168,230-231,241-248`；`JdbcSimulationHistoryDao.java:19-37,76-86`；父 HTTP 运行/详情逐项对应，结果与当次响应完全相等）。
- **f 分页与同时间戳稳定：已覆盖**。SQL `ORDER BY created_at DESC, run_id DESC`、LIMIT/OFFSET、归属计数（`JdbcSimulationHistoryDao.java:31-41,64-74`）；父真实 HTTP 对 A2 四条同 `created_at` 行在 pageSize 1/2/3/20/100 下顺序稳定、总数/总页数/hasNext 正确（`R/stable-ties.txt:1-7`）。
- **g 两租户两人隔离：已覆盖（含反向补齐）**。SQL 恒 `tenant_id AND user_id`，service 拒绝空身份，控制器只取认证主体（`SimulationHistoryDao` 最终 SQL；`SimulationHistoryService.java:52-71`；`SimulationHistoryController.java:29-30,53-91`）；父 HTTP A1/A2/B1 + 伪造查询参数 + 管理员 403；`stable-ties` 增加 A1↔A2 双向隔离。
- **h 详情 404：已覆盖**。不可见与不存在统一 404 `HISTORY_NOT_FOUND`；非规范 UUID 400（最终 `SimulationHistoryController.java:70-83`；父 HTTP 不可区分；单测同租户他人/跨租户/不存在/非法在 DSH 复跑通过）。
- **i 4.4.2.0 迁移：已覆盖（父记录为主）**。`V4_4_2_0Migration:20-24`；新库/升级 DDL 由 SchemaTest 守护；`upgrade-before`→`upgrade-migration`→`upgraded-schema` 形成前后闭环；旧版本槽未改。真实库迁移未由 DSH 复跑。

## 父记录 vs DSH 独立复跑（截至 16:20 核对）

- **DSH tester-r2**：`R/dsh/tester-r2/command.txt` 选 4 类（Controller/HistoryController/HistoryService/Schema 测试）；`stdout.txt` 23 项通过、0 失败/错误/跳过、BUILD SUCCESS；`result.txt` exit_code 0（20.72s）。最终代码（含 16:18 的固定消息修改）下实跑。
- **父记录**：模块 32 项、HTTP 317 项、真实 DB 约束/故障、stable-ties、升级前后 schema/日志、`install-data-repair`；DSH 未复跑这些真实/父级证据。
- **时序注意**：父 `module-tests`（16:10）早于 `SimulationHistoryPersistenceException` 最终修改（16:18）；DSH 复跑 23 项在最终代码上覆盖受影响测试；父 32 项中其余 9 项（客户端 3、校验 3、角色分配 2、JWT 1）最终修改后未复跑（与持久化消息无直接关系）。父 HTTP 317（16:14）早于该修改，但 317 项不触发持久化异常；真实 DB 失败 HTTP 验证在 16:19 使用最终代码。

## 仍存边界/注意

1. 大写规范 UUID 被 `equalsIgnoreCase` 允许，但无直接单测/HTTP 用例；非规范 UUID 仅单测，未走父 HTTP。
2. 真实 HTTP 故障矩阵仍为 S1 503 + DB 写失败两种；真实 422/504、受控 4xx、坏 200 仅本机模拟下游单测（文档已声明）。
3. `database-failure.txt` 的触发器 DDL/安装与移除未随证据保存，记录内只有断言输出与 README 说明；可复现性弱，属父声称；DSH 未复跑。
4. 8192 上限无“8192 字节结果经 HTTP 提交”的端到端用例；由服务单测与 DB 约束分别覆盖。
5. 迁移中断重试幂等仍未做故障注入；仅正常空库/旧库路径有前后查询。
6. **README 内部不一致**：末尾“已知边界”仍写“本轮没有实机注入数据库故障”，与 R2 的 `database-failure.txt` 及 README 前文矛盾；交付前应改掉该残留句。

**结论**：首轮真实缺口已关闭（非规范 UUID、反向隔离、升级前查询、SchemaTest/32 项、DB 约束与持久化失败证据、SHA 一致）。九项要求均覆盖；DSH 在最终代码上独立复跑 23 项全过，其余真实 HTTP/DB/迁移结论仍为父记录声称；无需求级缺项。
