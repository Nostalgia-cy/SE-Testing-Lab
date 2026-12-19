# B2-DSH-20261217 开发只读审计交接

（未修改任何文件、未运行测试/未调用 evidence_runner；父证据仅交叉参照，不冒称复跑）

## 1. 严格 JSON 与有限倍率 — 通过
- 严格解析：`SimulationController.java:336-344` 开启重复键检测且拒绝尾随内容；`:138-143` 只接受两种对象形状；`:293-303` 精确字段；下游 200 同样走该解析器（`:217-232`）。
- 有限数/范围：`:316-322` 拒绝 NaN/Infinity/非数字；`:152-159` 范围为 0.5–1.5，上下界含端点；服务层再校验（`SimulationHistoryService.java:33-35`）。
- 测试：`SimulationControllerTest.java:207-219`（0.5/1.5 接收并原样转发）、`:221-254`（1e400、重复键、多余/伪造字段、尾随垃圾、非数字等均 400/404）；`SimulationHistoryServiceTest.java:92-118`。
- **缺失测试**：无字面量 `NaN`/`Infinity` 令牌用例（仅 `1e400`）；下游 200 重复键、下游 `NaN`/`Infinity` 未测。低风险。

## 2. 只转发固定字段 — 通过
- `SimulationController.java:161-164` 仅用常量 `caseId` + 已校验 `loadFactor` 新建对象，不复制原请求；`SimulationClient.java:36-41` 仅固定 Content-Type/Accept，不转发 Authorization、tenantId/userId 或任意字段。
- 多余/宿主字段直接 400：`SimulationControllerTest.java:228-231`；错误响应只含固定 code/message（`:346-349`），下游诊断不回传（`:198-214`）。

## 3. 成功/失败落库、拒绝不落库 — 通过
- 拒绝路径 `SimulationController.java:124-126`、`:131-157` 均在派发和保存前返回；受理后只有 `:166-183` 进入 `finish`，成功与失败各保存一次（`:238-251`）。
- 测试：`SimulationControllerTest.java:221-254` 末尾断言未调用下游且历史为空；`:360-386` 验证成功与失败均落库、字段正确。校验层 404（未受理）不落库、下游 404（已派发失败）落库，符合要求。

## 4. 归属隔离 — 通过
- 仅取认证上下文：`SimulationController.java:118-130`；列表/详情同源（`SimulationHistoryController.java:53-77`），PreAuthorize 限定工程师+非空租户（`:29-30`）。
- 列表、计数、详情均 `tenant_id AND user_id`：`JdbcSimulationHistoryDao.java:25-41`；服务层再校验归属（`SimulationHistoryService.java:47-67`）；不存在与他人记录同为 404/同响应体（`SimulationHistoryController.java:78-80`）。
- 测试：`SimulationHistoryControllerTest.java:81-146`（同租户他人、异租户同人、不存在均 404 且不进列表）。HTTP 跨用户/跨租户与“不可见与不存在不可区分”由父证据 `http-verification.txt:176-197` 覆盖（仅交叉参照）。

## 5. 迁移与 schema 一致性 — 通过，有非阻断风险
- 自动升级：`V4_4_2_0Migration.java:16-23` 注册 4.4.2.0；`MigrationService.java:173-208` 选 `(from,to]`、`:202-225` 执行脚本；`upgrade/lts/4.4.2.0/schema_update.sql:9-30`。父证据 `upgrade-migration.txt:1-5` 显示真实从 4.4.1.0 自动升级并应用。
- 一致性：`schema-entities.sql:1389-1404` + `schema-entities-idx.sql:186-190` 与升级脚本 9-30 的表 DDL、两个索引逐字一致；父证据 `upgraded-schema.txt` 与 `fresh-schema.txt` 列/index/check 相同。
- **非阻断风险**：`result_json` 为 `VARCHAR(8192)`（8192 字符，非字节），8192 字节上限仅在服务层（`SimulationHistoryService.java:18,36-40`）；DB 层最多可存 8192 字符（可能 >8192 字节），直接写库可绕过。`outcome` CHECK 只保证成败形态（`:1397-1403`），`error_code=status` 由服务（`:41-42`）保证；新建与升级一致，故不违反“一致”，但与“8192 字节上限”表述有差距。
- **缺失测试**：core/src 下未见迁移/schema 一致性自动化测试，`module-tests.txt` 也无迁移用例；8192 字节只有服务单测，无 DB 层长度测试。

## 6. 持久化异常 — 主路径通过；真实缺陷（低概率）1 项
- 传播/事务：`SimulationController.java:240-250` 直接调用 `save` 不捕获；`JdbcSimulationHistoryDao.java:49-56` 单条 INSERT `@Transactional`，异常传播即回滚；应用模块未发现重试注解；runId 每请求随机（`SimulationController.java:166`），唯一键见 `schema-entities.sql:1390`，无重复落库路径。下游只调用一次由 `SimulationControllerTest.java:418-442` 断言（`calls==1` 且异常上抛）。
- 不伪装成功：成功结果在历史保存成功后才返回（`:240-244`），保存失败不会 2xx。
- **真实缺陷（低概率返回码）**：约束类持久化异常（PK/CHECK 等）经 `SconnectErrorResponseHandler.java:159-160` → `:218-236` 映射为 HTTP 400 `BAD_REQUEST_PARAMS` 并回显约束名（`:226`），把服务端持久化故障报成客户端输入错误；非约束 DB 异常为 500 DATABASE（`:232-233`），其他 RuntimeException 为 500（`:161-165`）。正常路径服务预校验使该分支几乎不可达，但语义错误且泄露内部约束名；宜按 5xx 处理且不回显约束名（只读审计，未改）。
- **非阻断风险**：保存失败时下游已算完但结果丢失，客户端重试会生成新 runId 并重新计算（服务端不重试，但无幂等键/补偿）；通用 500 回显 `exception.getMessage()`（`SconnectErrorResponseHandler.java:161-165`）。
- **缺失测试**：`:418-442` 仅直接调用断言抛异常，未验证 Spring MVC 实际 HTTP 状态/响应体；仅覆盖成功路径保存失败，未覆盖失败路径；未用真实 `JdbcSimulationHistoryDao` 覆盖 DataAccessException/唯一键/CHECK 冲突及“不重复落库”。

## 总清单
- 真实缺陷：约束类持久化异常返回 400 且回显约束名（低概率；`SconnectErrorResponseHandler.java:159-160,218-236`）。
- 非阻断风险：DB 8192 字符 vs 服务 8192 字节；DB outcome CHECK 弱于服务；保存失败丢失已算结果且无幂等键；通用 500 回显异常消息。
- 缺失测试：字面量 NaN/Infinity 与下游重复键；HTTP 层持久化失败（含失败路径、真实 DAO、唯一键）；迁移/schema 一致性自动化测试及 DB 层长度约束。

**未验证范围**：未运行任何测试或构建、未启动服务、未连数据库；迁移自动升级与 HTTP/存储证据来自父证据（`upgrade-migration.txt:1-5`、`http-verification.txt:176-197`、`stored-history.txt`），模块测试通过记录见 `module-tests.txt:263-279`。
