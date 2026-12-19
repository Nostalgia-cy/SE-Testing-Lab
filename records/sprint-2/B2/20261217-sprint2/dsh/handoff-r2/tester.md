# B2-DSH-20261217 R2 测试独立回归交接（tester）

## 任务 A：最终代码独立复跑
- 命令：`GIT_CONFIG_COUNT=0 mvn -o -B -ntp -nsu -f app/deliverable/core/src/application/pom.xml -Dtest=SimulationControllerTest,SimulationHistoryControllerTest,SimulationHistoryServiceTest,SimulationHistorySchemaTest -Dsurefire.failIfNoSpecifiedTests=false test`
- cwd：仓库根 `/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab`；退出码 **0**；耗时 **20.72 s**（Maven Total time 19.721 s）。
- 结果：**23 项，0 失败，0 错误，0 跳过**（stdout 与 4 份 surefire XML 一致）。分项：SimulationControllerTest 12、SimulationHistoryControllerTest 4、SimulationHistoryServiceTest 5、SimulationHistorySchemaTest 2。
- **32 项口径说明**：本命令只指定 4 类，故实际为 23 项；父证据 32 项是 8 类全套，差额 9 项为 SimulationClientTest 3、SimulationJwtTest 1、UserRoleAssignmentTest 2、SimulationEngineerValidatorTest 3，本轮未运行。未发现未运行/跳过或环境失败。
- 产物（`records/sprint-2/B2/20261217-sprint2/dsh/tester-r2/`）：`command.txt`、`stdout.txt`、`stderr.txt`（328B，仅 JDK Unsafe 弃用警告）、`result.txt`。surefire 报告位于 `app/deliverable/core/src/application/target/surefire-reports/`（被忽略）。
- 源码/测试未改：运行前后任务范围 git status 一致（既有 M/未跟踪项不变）；本轮仅新增被忽略的 target 输出和 tester-r2 记录。

## 任务 B：父证据审阅结论
- **module-tests 32 项**：`module-tests.txt` 确为 8 类 32 项、0/0/0（12+4+5+2+3+2+3+1），与 README 计数一致；我独立复跑其中 4 类 23 项。**不一致**：README“最终模块命令”仍只列 7 类、漏 `SimulationHistorySchemaTest`，按该命令只能跑 30 项，与其“8 类 32 项”及 module-tests.txt 不符（文档陈旧）。
- **HTTP 317 项及新 SHA**：一致。`http-verification.txt` 317 条 PASS；`http-evidence.json` checks=317，SHA-256 `8f1993b8…55f3a6` 与记录相符。证据与 `stored-history.txt` 13 行交叉核对：A1 8 条（含真实 503 `7d970a0f…` 倍率 1.2、恢复 `1169e5c7…`）、B1 1 条、A2 受控 4 条，均吻合。
- **数据库故障**：与 `database-failure.txt` 一致（2 条 PASS）。`verify_db_failure.py` 断言真实写入失败返回 500、固定消息 `Simulation history storage failed`、errorCode=2、无约束/驱动/哨兵信息；A1 仍 8 条且无 1.23456789 记录。**证据不足**：未保存原始 500 响应体、触发器 DDL/移除日志，“回滚”仅由计数不变和无新行推得。另 README“已知边界”仍称“本轮没有实机注入数据库故障”，与本节及 database-failure.txt 自相矛盾（陈旧）。
- **DB 约束**：一致。`database-constraints.txt` 8 条 PASS = 7 类 SQLState 23514（倍率上下界、成功无结果、失败带结果、错误码≠状态、未知状态、超 8192 字节）+ 重复 runId 23505；与 `VerifyHistoryConstraints.java` 用例、fresh/upgraded schema 的 `octet_length<=8192`、状态白名单、`error_code = status` 约束对应。
- **A1 看不到 A2 四条及详情 404**：首轮缺口已补齐。`stable-ties.txt` 第 8 行；`verify_stable_ties.py` 断言 A1 列表 totalElements=8、与 a001–a004 不相交、读取 A2 详情返回 404 `HISTORY_NOT_FOUND`。一致。
- **升级前 4004001000/表数 0/哨兵**：一致。`upgrade-before.txt`：`schema_version=4004001000`、`simulation_history_tables=0`、`updated_rows=1`；`upgrade-migration.txt` 显示 4.4.1.0→4.4.2.0 并执行 4.4.2.0 SQL；`upgraded-schema.txt` 版本 4004002000、哨兵 `…0042` 保留且约束与空库一致。升级前文件为 3 行摘要而非完整查询输出。
- **初始化数据问题**：`install-data-repair.json` 记录 target 暂存 `dashboards.json /resources/0` 无效 Base64 及原数据 SHA-256；`deploy/repair-widget-images.mjs` 存在；源码 `ser.../src/main/data/json` 无改动（git 干净），当前暂存文件已变。**证据不足**：无修复后哈希或命令输出，仅能核对记录与现状。
- **同时间戳分页**：一致；A2 四条受控 SQL 夹具 + 真实 HTTP 5 种页长稳定降序，成功/失败行反序列化正确；属直接 SQL 插入、仅一组 tie。
- 其他：README 写超时约 114ms/103ms，最终 `module-tests.txt` 实为 111ms/104ms（陈旧小数值）。

## 真实问题/限制
- 未发现功能失败；本轮真实问题为 README 三处陈旧/自相矛盾（模块命令漏 SchemaTest、无实机数据库故障表述、超时毫秒数），建议修正文档但不属于本轮允许修改范围。
- 父证据的外部行为（HTTP、真实 DB、S1、迁移）均为脚本 PASS 行/摘要，除 `http-evidence.json` 外未保留原始响应体；我仅审阅未复跑。
- 初始化修复记录不完整（缺 after 哈希）。

## 仍未独立验证范围
- HTTP 317 项、真实 pandapower/S1、PostgreSQL 约束注入、触发器数据库故障、迁移、同时间戳分页：仅审阅父证据，未独立复跑（未读账号/凭据）。
- 其余 4 个测试类 9 项未独立复跑；父 8 类 32 项中仅 23 项由我实测通过。
- 未审查实现代码，结论限于测试结果与父证据一致性核对。
