# B2-DSH-20261217 R2 只读复核交接（developer）

（未改文件、未运行测试/构建/数据库、未调用 runner；以下证据仅审阅，不冒称复跑）

## 1. 持久化异常修复 — 写入路径已关闭 400/泄漏路径
- 新增 `SimulationHistoryPersistenceException:7-14`：固定 ASCII 消息 `Simulation history storage failed`，保留 cause。`SimulationHistoryService.java:44-49` 捕获 DAO 的所有 RuntimeException（含 DataAccessException）并包装；参数/校验异常（`:26-43`）不包装。全部写入经 `SimulationController.java:241-250`，生产代码无其他 DAO 直调。
- `SconnectErrorResponseHandler.java:159-160` 仍把 DataAccessException/PersistenceException 交 `handleDatabaseException`，`:218-230` 仍对 Hibernate `ConstraintViolationException` 返回 400 并回显约束名；但包装后异常是普通 RuntimeException，走 `:161-165` 通用分支 → HTTP 500、code=GENERAL、固定消息，cause 不序列化。
- 原路径补充：历史 DAO 为 JdbcTemplate，`DaoUtil.java:276-283` 只识别 Hibernate 约束异常，原生 PG 约束通常不会触发 400 分支；R2 包装使结果不再依赖异常翻译类型。该 400 分支对其他 Hibernate 路径仍是平台既有行为（非阻断）。
- 父证据：`database-failure.txt:1-2` + `verify_db_failure.py:34-47`：真实 DB 写失败 → 500、固定消息、无约束/驱动信息泄漏、失败后计数不变、未返回成功。
- **缺失测试**：仅用 `IllegalStateException` 验证包装（`SimulationHistoryServiceTest.java:133-150`、`SimulationControllerTest.java:423-450`），无“约束类 DataAccessException”专项；未覆盖失败结果（非成功）保存失败；`verify_db_failure.py` 未断言下游仅调用一次（仅 controller 单测 `calls==1`）。

## 2. DDL 一致加强 — 通过，首轮两项风险关闭
- fresh `schema-entities.sql:1389-1406` 与升级 `upgrade/lts/4.4.2.0/schema_update.sql:9-26` 表 DDL 逐字一致（已读 diff）；`schema-entities-idx.sql:186-190` 与升级 `:28-32` 一致。
- 约束：PK `run_id`（:1390）；load_factor 0.5–1.5（:1399）；SUCCESS = result NOT NULL + `octet_length(result_json)<=8192` + error_code NULL（:1401）；失败 = 8 个枚举状态白名单 + result NULL + `error_code=status`（:1402-1404）。白名单与 `SimulationRunStatus` 失败枚举一一对应。
- 证据：`database-constraints.txt:1-8` 直写 DB 验证范围、成功/失败形态、error_code≠status、未知状态、>8192 UTF-8 字节（即使能放进 VARCHAR(8192)）、重复 run_id（23505）均被拒；`fresh-schema.txt` 与 `upgraded-schema.txt` 约束/index 相同。
- 与 service 无冲突：service 的 8192 UTF-8 字节、状态/error_code 规则、0.5–1.5 含端点与 DB 一致，合法记录不会被误拒；恰好 8192 字节 service 接受（`SimulationHistoryServiceTest.java:63-81`），DB 为 `<=`。
- 局限：`octet_length` 按数据库编码计字节（本项目 UTF-8 下与 service 一致）；DB 证据未测“恰好 8192 字节接受”（只测超限拒绝）；未测 SUCCESS 但 error_code 非空的拒绝（DDL 已含）。

## 3. 规范化 UUID — 实现正确
- `SimulationHistoryController.java:70-78`：`UUID.fromString` 后要求 `id.toString().equalsIgnoreCase(runId)`，否则 400。`1-1-1-1-1` 被拒（`SimulationHistoryControllerTest.java:152-154`）；标准 8-4-4-4-12 小写/大写/混合大小写经 `equalsIgnoreCase` 通过；其他非法串仍 400。校验在归属查询前，不查库。
- 合法详情不受影响：父证据 owner detail 200（`http-verification.txt:198`），隔离/404 同体保持（`:176-197`）。
- **缺失测试**：无大写合法 UUID 详情 200 用例；无 HTTP 层 `1-1-1-1-1`/大写用例（仅 controller 单测）。

## 4. SimulationHistorySchemaTest — 有效，有局限
- `SimulationHistorySchemaTest.java:48-64` 实际读取 fresh 表/索引与 4.4.2.0 升级 SQL，断言表 DDL 规范化后完全相等、两个索引两侧均在。
- `:67-87` 断言 octet_length、全部枚举状态、`error_code=status`、范围、成功/失败结果条件；断言 `V4_4_2_0Migration` 版本 4.4.2.0；断言 `4.4.1.0/schema_update.sql` 不含 `simulation_history`。模块测试 2 项通过（`module-tests.txt:269`，总计 32 通过 `:278-281`）。
- 非阻断局限：仅子串断言，发现不了约束放错分支/少 `AND error_code IS NULL` 等语义错位；不执行 SQL、不比对运行期 catalog；旧槽只做子串保护而非全文基线；不检查打包后的 sc-data；白名单额外状态不会被单测发现。（当前 DDL 与 DB 证据已补足正确性。）

## 5. 无新阻断问题；保留限制
- 其余高风险点无回归：SimulationController 的严格 JSON/倍率、固定字段、拒绝不落库、归属过滤未见改动；`module-tests.txt:258-281` 32 项通过，`http-verification.txt` 318 PASS 重跑隔离/拒绝/详情；`upgrade-before.txt:1-3`（4004001000、0 张表）+ `upgrade-migration.txt:1-5` 证明从真实 4.4.1.0 自动升级并应用新 DDL。
- 非阻断风险 a：若已有库由**旧版** 4.4.2.0 建表并已打版本，版本号未变且脚本为 `CREATE TABLE IF NOT EXISTS`，新 CHECK 不会自动补上；本次真实 4.4.1.0 升级与全新安装均验证到新约束，故不阻断，但复用旧 4.4.2.0 库需重建或新增迁移槽。
- 非阻断风险 b：保存失败仍无幂等键/补偿，下游已算完但结果丢失，客户端重试会重算并生成新 runId（服务端不重试；单请求 `calls==1` 有单测）。
- 非阻断风险 c：`SconnectErrorResponseHandler.java:161-165` 通用 500 仍回显 `exception.getMessage()`（本写入路径已是固定安全文本）；`handleDatabaseException` 的 400+约束名分支对其他 Hibernate 路径仍存在，属平台既有行为。
- 非阻断风险 d：DB 失败证据来自临时 trigger 的真实写失败，未专项验证约束类异常与失败结果的保存失败。

**真实缺陷**：无新增阻断；R1 的“历史写入约束异常→400+约束名”在当前写入路径已不可达，且原 JdbcTemplate 路径本就未必触发 Hibernate 分支；R2 结论以“真实 DB 写失败→500 固定消息”为准。
**非阻断风险**：旧 4.4.2.0 中间库不自动补约束；无幂等键/补偿；平台通用 500 回显与 Hibernate 400+约束名分支仍在；DB 编码 UTF-8 假设；schema 测试仅子串/未执行 DB。
**缺失测试**：大写合法 UUID 与 HTTP 层非规范 UUID；约束类 DataAccessException 经服务→HTTP 专项；失败结果保存失败；DB 恰好 8192 字节接受及 SUCCESS+error_code 非空拒绝；DB 级保存失败后下游次数/不重复落库；schema 语义错位与旧 4.4.1.0 全文保护。

**范围**：只读审查；未运行测试/构建/DB；证据均来自父记录，未复跑；未读取凭据、未扫描全仓。
