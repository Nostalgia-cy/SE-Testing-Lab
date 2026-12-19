# B2-DSH-20261217 修复后复核（R2）最终结论

范围：仅对本地 Sprint 2 后端候选实现做只读复核与模块回归；未改源码/测试/docs/配置，未提交推送，未调用 evidence_runner 的 init/red/green/deliver。三角色独立完成 R2 复核，最终正文见 `handoff-r2/`；首轮交接、原始输出与报告保留在 `handoff/`、`tester/`、本文件前版记录中。本报告为 DSH 内自审与回归结论，不等同于组长或同学4的系统验收。

## 实际复跑结果（最终代码）
- 命令：`GIT_CONFIG_COUNT=0 mvn -o -B -ntp -nsu -f app/deliverable/core/src/application/pom.xml -Dtest=SimulationControllerTest,SimulationHistoryControllerTest,SimulationHistoryServiceTest,SimulationHistorySchemaTest -Dsurefire.failIfNoSpecifiedTests=false test`
- 退出码 0，耗时 20.72 s；**23 项通过**（SimulationControllerTest 12、SimulationHistoryControllerTest 4、SimulationHistoryServiceTest 5、SimulationHistorySchemaTest 2），0 失败/0 错误/0 跳过。未发现未运行/跳过或环境失败。
- 口径说明：本命令指定 4 类共 23 项；父记录 32 项为 8 类全套，差额 9 项（SimulationClientTest 3、SimulationJwtTest 1、UserRoleAssignmentTest 2、SimulationEngineerValidatorTest 3）本轮未运行。
- 原始输出：`tester-r2/command.txt`、`tester-r2/stdout.txt`、`tester-r2/stderr.txt`、`tester-r2/result.txt`；surefire 报告在忽略的 `target/` 下，`stderr` 仅 JDK Unsafe 弃用警告。

## 复核结论
- 首轮真实缺陷已关闭：`SimulationHistoryPersistenceException` 固定 ASCII 安全消息 + 服务层包装 DAO RuntimeException，写入失败经通用分支返回 500 GENERAL、固定消息、不泄露约束/驱动信息；父证据 `database-failure.txt`/`verify_db_failure.py` 显示真实 DB 写失败后计数不变、无成功返回（仅审阅）。`SconnectErrorResponseHandler` 对其他 Hibernate 路径的 400+约束名分支仍为平台既有行为，不影响本写入路径。
- DDL 加强已关闭首轮两项风险：fresh 与 4.4.2.0 升级脚本表/索引 DDL 一致，含 `octet_length(result_json)<=8192`、成功/失败形态、失败状态白名单且 `error_code=status`；`database-constraints.txt` 父证据 7 类 23514 + 重复主键 23505 与 DDL 对应。旧 4.4.2.0 中间库不会自动补新 CHECK（版本号未变且 `CREATE TABLE IF NOT EXISTS`），属非阻断限制。
- 规范化 UUID 已修复：仅接受规范 8-4-4-4-12（大小写十六进制允许），`1-1-1-1-1` 返回 400；大写合法 UUID 与 HTTP 层非规范串无直接用例（残余边界）。
- 反向隔离缺口已补：`stable-ties.txt` 新增 A1 看不到 A2 四条及详情 404，父证据已双向验证（DSH 未复跑）。
- 升级前原始查询已补：`upgrade-before.txt`（4004001000、表数 0、哨兵）→ `upgrade-migration.txt` → `upgraded-schema.txt` 形成闭环。
- 需求九项（倍率边界与转发、受理/拒绝落库、失败摘要、8192 字节上限、runId/时间/结果、分页与同时间戳稳定、两租户两人隔离、详情 404、4.4.2.0 迁移）均有代码与至少一类证据覆盖，无需求级缺项；修复未引入新阻断问题。
- 父证据与原始记录一致：module-tests 32 项、HTTP 317 项（`http-evidence.json` SHA 与记录一致，317 PASS）、DB 故障 2 条 PASS、DB 约束 8 条 PASS、stable-ties 反向隔离、迁移前后闭环、`install-data-repair.json` 初始化数据问题记录。
- 已知文档陈旧（不在本轮允许修改范围）：父记录 README 的“最终模块命令”漏 `SimulationHistorySchemaTest`（按该命令仅 30 项）、“已知边界”仍写无实机数据库故障、超时毫秒数与最终 module-tests 不一致。（**已由主任务收尾修复，见文末“收尾补记”**）

## 仍未由本 DSH 独立验证
- 真实 HTTP 317 项、S1/pandapower、PostgreSQL 约束注入与触发器数据库故障、真实 4.4.1.0 升级、真实同时间戳排序、初始化数据修复后哈希：仅审阅父记录/脚本摘要，未独立复跑（需要外部进程/数据库/凭据）；`database-failure.txt` 未保存原始 500 响应体与触发器 DDL/移除日志，“回滚”由计数不变推得。
- 父 8 类 32 项中其余 4 类 9 项未独立复跑。
- 真实下游 422/504/受控 4xx 入历史、8192 字节结果经 HTTP 端到端、DB 恰好 8192 字节接受、失败结果保存失败、约束类 DataAccessException 专项、保存失败幂等/补偿、迁移中断重试、并发与多组同时间戳、旧 4.4.2.0 中间库补约束、SchemaTest 语义错位与旧槽全文基线均未验证。

## 收尾补记（主任务收尾后，仅归档说明，未再次调子Agent或重跑测试）

R2 指出的文档陈旧与证据不足项已由主任务修复/补齐：
- README 的 8 类模块命令已补 `SimulationHistorySchemaTest`；超时耗时以原始日志为准；已知边界已改为已真实注入数据库写入失败并列出未模拟范围。上述“已知文档陈旧”不再成立。
- 控制器单测新增规范大写 UUID 详情返回 200 的用例；“大写合法 UUID 无直接用例”边界关闭。
- 最终 `VerifyHistoryConstraints`/`database-constraints.txt` 为 10 条 PASS：新增“SUCCESS + error_code 非空拒绝”与“恰好 8192 字节接受”两项；“DB 恰好 8192 字节接受、SUCCESS+error_code 非空拒绝未测”边界关闭（父证据，DSH 未复跑）。
- 已归档 `database-failure-trigger.sql`（临时触发器 DDL 及移除语句）与 `database-failure-response.json`（脱敏真实响应：500、固定 ASCII 消息、errorCode=2）；“触发器 DDL/移除未保存、无原始响应体”证据不足项已补齐。
- `install-data-repair-after.json` 保存修复后哈希；“初始化修复缺 after 哈希”证据不足项已补齐。

边界不变：DSH 独立复跑的仅为 R2 四类 23 项模块测试；其余父证据（真实 HTTP 317 项、真实 DB 故障/约束/迁移/稳定排序、父 8 类 32 项中其余 9 项等）仍未由 DSH 独立复跑，上述补齐项均为对父任务证据的归档确认。本结论不等同于组长或同学4的系统验收。
