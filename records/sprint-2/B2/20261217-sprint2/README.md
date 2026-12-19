# Sprint 2 核心后端：倍率、历史、迁移与隔离

执行日期：2026-12-17。基线为已合并 Sprint 1 的 `main`（`7edd452`），任务分支 `feat/26-sprint2-history`，跟踪 [Issue #26](https://github.com/k0mondor/SE-Testing-Lab/issues/26)，已提交 [PR #27](https://github.com/k0mondor/SE-Testing-Lab/pull/27) 请求组长审查。本记录归档的是提交时的实现与验收结果，组长验收和外部依赖状态以 GitHub 为准。

## 结论

候选实现覆盖 Sprint 2 的 B2-a/B2-b：可选倍率、真实 S1 倍率调用与数值对照、历史模型与正式迁移、分页列表、详情、两租户两人隔离、失败留档和后端模块测试。真实账号、真实 PostgreSQL、真实 PR #18 pandapower 服务联调通过；同一份记录不代替同学 4 的独立系统验证、同学 5 的部署复验或组长验收。

| 验收重点 | 实际结果 | 证据 |
|---|---|---|
| 倍率 `[0.5, 1.5]`、默认 1.0、边界与非法值 | 通过；默认、显式 1、0.5/0.75/1/1.25/1.5 均得到真实结果；越界、布尔、字符串、空值、数组/对象、NaN、溢出、重复键和伪造字段均为 400，非法请求不增加历史 | `http-verification.txt`、`http-evidence.json`、`module-tests.txt` |
| 真实 pandapower 数值对照 | 通过；用独立 Decimal 解析公式逐倍率比较，电压和负载率均在约定容差内，并随倍率单调变化 | `http-verification.txt`、`http-evidence.json` |
| 历史内容与时间 | 通过；保存 `runId`、可信租户/用户、算例、倍率、UTC 毫秒、状态及结果或安全码；详情结果与当次响应一致 | `http-verification.txt`、`http-evidence.json`、`stored-history.txt` |
| 失败规则 | 通过；真实停止 S1 后受理请求返回 503 并写入 `SIMULATION_UNAVAILABLE`，无伪造结果；恢复后下一次运行成功；拒绝请求不写历史；模块另覆盖超时和坏响应留档 | `http-verification.txt`、`module-tests.txt`、`stored-history.txt` |
| 分页、排序、同时间戳 | 通过；1/2/3/100 页长与越界页结果一致；四条相同 `createdAt` 的记录按 `runId` 降序稳定翻页 | `http-verification.txt`、`stable-ties.txt` |
| 角色与租户隔离 | 通过；未登录/坏令牌 401，系统管理员、两租户管理员、普通客户 403；租户 A 两名工程师互不可见，租户 B 只看到自己；越权与不存在详情同为 404 | `provision.txt`、`http-verification.txt`、`stored-history.txt` |
| 正式迁移 | 通过；空库安装和真实 Sprint 1 旧库自动升级都得到表、强约束及两个归属查询索引（另有主键唯一索引）；旧租户哨兵记录保留 | `fresh-schema.txt`、`upgraded-schema.txt`、`upgrade-migration.txt` |
| 模块测试与可启动构建 | 通过；最终定向 8 类 32 项全部通过，0 失败/错误/跳过；`4.4.2-SNAPSHOT` application 构建成功 | `module-tests.txt`、`core-application-build.txt` |
| DSH 四角色真实会话 | 本次另启 `B2-DSH-20261217`，由项目经理创建 requirements/developer/tester 三个独立角色并独立复跑；真实会话导出、交接索引和核对结论见文末 | `dsh/` |

## 本轮实现

- 运行控制器在严格 JSON 基础上支持可选有限数值 `loadFactor`，默认 1.0，闭区间 `[0.5, 1.5]`；只向下游转发固定 `caseId` 和显式倍率，不转发身份、令牌、租户、`runId` 或客户端字段。成功响应安全增加生效倍率。
- 新增 `SimulationHistoryRecord`、`SimulationRunStatus`、`SimulationHistoryDao`、`JdbcSimulationHistoryDao`、`SimulationHistoryService` 和 `SimulationHistoryController`，通过原生 `JdbcTemplate` 读写，不引入 JPA 实体或生成文件。
- 受理后成功与失败均同步保存，拒绝请求不保存。失败仅保存安全状态码而非下游正文；结果 JSON 上限 8192 UTF-8 字节，并在服务层、数据库 `VARCHAR(8192)` 与 `octet_length` 检查约束处保持一致。数据库也限定状态白名单和失败 `error_code = status`。
- DAO 运行时写入异常在服务层统一包装为固定安全消息；平台返回 500 `GENERAL`，不把约束违规报成客户端 400，也不暴露内部约束名或数据库消息。
- 列表固定 `createdAt DESC, runId DESC`，提供 `data/totalElements/totalPages/hasNext`；详情和列表都使用认证上下文中的租户和用户联合过滤。归属不匹配与不存在统一 404。
- 新增表与两个归属索引同时进入空库 DDL 和 `4.4.2.0` 正式升级脚本。包版本由 `4.4.1-SNAPSHOT` 统一升到 `4.4.2-SNAPSHOT`，使已有 `4.4.1.0` 库能够走正常 `(旧, 新]` 迁移选择；未改写已落版本的旧 `4.4.1.0` 迁移脚本来冒充自动升级。
- 新增 [Sprint 2 后端说明](../../../../docs/backend-sprint2.md)，并在 Sprint 1 文档顶部注明历史契约已被扩展；模块测试注册到 `app/script/test/run.sh` 和测试索引。

完整接口、字段、错误码、失败保存规则、重复提交、大小、时间和限制见 [docs/backend-sprint2.md](../../../../docs/backend-sprint2.md)。

## 依赖、环境和执行

- 真实仿真服务取自同学 1 的草稿 PR #18 的 `refs/pull/18/head`，提交 `2ead691`，仅提取到临时隔离目录运行，没有修改仓库内同学的源码、测试或依赖。联调时 PR #18 仍未合并且与 main 有冲突，不能把本轮结果写成其已合并。
- 主机为 macOS arm64；Temurin JDK 25.0.2、Maven 3.9.14、CPython 3.13.2、pandapower 3.5.6、Waitress、PostgreSQL 16.16。真实登录与计算使用本机隔离进程，不是 Docker 中的最终部署；Docker、页面联调、同学 4/5 验收不在本轮结论内。
- 所有测试账号和密码随机生成于权限 `0600` 的临时本地文件，脚本只输出步骤和状态，公开记录不含邮箱、密码、令牌、数据库口令或 DSH 密钥。

### 先红后绿

`red/run-red.sh` 在实现前只编译旧控制器与客户端，运行 `validLoadFactorMustBeAcceptedAndForwarded`。旧 Sprint 1 控制器把合法 `loadFactor=1.5` 拒绝为 400；`red-red.txt` 和退出码 1 保留目标行为缺失的有效红灯。实现后同一契约由完整模块测试转绿。

`application-tests-attempt1.txt` 是早期测试编译失败（新增测试方法漏声明 `throws Exception`），修复测试签名后已重跑；`module-tests-first.txt` 是新增服务测试首次运行，测试误把 UUID 全零当作平台空 ID，实际平台空 ID 为既有 `EntityId.NULL_UUID`，修正测试数据后最终转绿。两者都不是产品行为成功证据，也没有删除。

最终模块命令（仓库根执行）：

```sh
GIT_CONFIG_COUNT=0 mvn -o -B -ntp -nsu \
  -f app/deliverable/core/src/application/pom.xml \
  -Dtest=SimulationControllerTest,SimulationHistoryControllerTest,SimulationHistoryServiceTest,SimulationHistorySchemaTest,SimulationClientTest,SimulationJwtTest,UserRoleAssignmentTest,SimulationEngineerValidatorTest \
  -Dsurefire.failIfNoSpecifiedTests=false test
```

`module-tests.txt`：32 项通过、0 失败、0 错误、0 跳过，退出码 0。其中控制器 12、历史控制器 4、历史服务 5、schema 迁移一致性 2、内部客户端 3、角色校验 3、角色分配 2、JWT 1。超时和延迟正文用本机模拟下游实测（最终输出约百毫秒返回 504，具体以原始日志为准）；服务测试覆盖 8192/8193 字节、多字节字符及持久化异常固定消息和原因保留；schema 测试比对空库/升级表与索引并保护旧 `4.4.1.0` 槽。`module-tests-before-dsh-fixes.txt` 保留 DSH 首轮审计时的 29 项基线。

最终可启动构建使用仓库 `deploy/build-backend.sh` 对应的本地 Maven 步骤，`core-application-build.txt` 记录 `BUILD SUCCESS`（约 14 秒）并生成 `sconnect-4.4.2-SNAPSHOT-boot.jar`。构建本身不执行测试，因此与上面的 32 项分开计数。

### 真实账号、S1、数据库

1. `provision_sprint2.py` 通过真实 HTTP 完成系统初始化、两租户、两租户管理员、普通客户、租户 A 两名工程师和租户 B 一名工程师的创建、激活、真实密码登录及令牌 authority 核对。`provision.txt` 为输出。
2. `verify_sprint2.py` 自启 PR #18 Waitress，执行 317 条断言/状态核对。`http-verification.txt` 保存全部 PASS 行，`http-evidence.json` 保存脱敏后的实际响应、UUID、UTC 时间和解析误差。默认与显式 1.0 的电压约 `0.999198996854 p.u.`、负载率约 `30.162729308%`；0.5 约 `0.999599749451 p.u.` / `15.075318336%`，1.25 约 `0.998998431842 p.u.` / `37.710981201%`，1.5 约 `0.998797740782 p.u.` / `45.262270282%`。
3. 先验证空历史及所有非法请求后 history 数仍为 0；随后 A1 六次成功、B1 一次成功。A2 看不到 A1，B1 看不到 A1，A1 亦看不到 B1；伪造 owner 查询参数不会改变归属。用真实查询验证不可见和不存在详情的状态/正文一致。
4. 在测试脚本内停止真实 S1，A1 提交合法倍率 1.2 得 503 `SIMULATION_UNAVAILABLE`；重新启动同一 S1 后提交 1.1 成功。最终 A1 共 8 条（6 初始成功 + 1 失败 + 1 恢复成功）；失败只有安全错误码，无 `result`，其余成功详情与原始响应完全对应。
5. `PrepareTieFixtures.java` 仅在临时验收库插入 A2 的四条受控记录，`created_at=1797494400456` 完全相同。`verify_stable_ties.py` 经真实 HTTP 用 pageSize 1/2/3/20/100 翻页，均得到 runId 降序 `a004,a003,a002,a001`；另以 A1 真实登录确认 A1 仍只见自己的 8 条，读取 A2 详情为 404，补齐双向隔离。`stable-ties.txt` 保存输出；受控记录与真实 S1 记录在 `stored-history.txt` 中按 owner 可区分。

### DSH 审计后的加固与真实验证

首轮 DSH 报告见 `dsh/REPORT-r1.md`。针对其中真实缺陷和证据缺口，主任务重新修改并生成最终证据，首轮报告保留作为发现问题记录，最终复核见 `dsh/REPORT-r2.md`。

- `database-constraints.txt` 直接向最终验收库尝试非法倍率上下界、缺失成功结果、成功却带错误码、失败携带结果、错误码不匹配、未知状态、字符数合规但 UTF-8 超过 8192 字节，均为 SQLState `23514`；恰好 8192 字节被接受，重复 runId 为 `23505`，共 10 条 PASS。
- `database-failure.txt` 与 `database-failure-response.json` 在临时验收库用 `database-failure-trigger.sql` 令一条真实 S1 计算写入失败，再通过真实 HTTP 调用：返回 500 `GENERAL` 和固定 `Simulation history storage failed`，无内部哨兵/约束/驱动信息；事务回滚后 A1 历史仍 8 条、无伪成功记录。触发器随后已移除。首次尝试发现平台通用异常写入器会把中文安全消息写成问号，最终消息改为 ASCII 后实测通过；未将乱码版本计作通过。
- `upgrade-before.txt` 为最终旧库升级前原始查询：版本 `4004001000`、历史表数量 0、哨兵插入 1 行；最终自动迁移后 `upgraded-schema.txt` 版本 `4004002000`、哨兵完整、检查约束与空库一致。
- 迁移/启动证据重建时，测试暂存数据首次再次遇到仓库已知的 `dashboards.json` 无效 Base64，使用既有 `deploy/repair-widget-images.mjs` 后修复；`install-data-repair.json` 保存结果，原始应用资料未修改。

脚本默认从 `CORE_URL`、`ACCOUNTS_FILE`、`S1_VENV`、`S1_REPO_ROOT`、`EVIDENCE_JSON` 读取测试环境；公开提交不包含这些临时凭据。运行结束后临时账号文件会删除。

### 迁移：空库与上一轮库

1. **空库**：在隔离 PostgreSQL 创建全新 core/events 库，用新 `4.4.2` Maven 依赖类路径运行项目原安装器。`fresh-schema.txt` 记录版本 `4004002000`、历史表 1 张、九个字段类型/可空性、主键、两个检查约束及三个索引。
2. **旧库**：在另一组全新库用已合并 `main` 的隔离构建运行 Sprint 1 安装器。升级前实际查询为 `schema_version=4004001000`、`simulation_history` 表数量 0；写入一条带已知 UUID 的租户哨兵记录。
3. **自动升级**：直接启动新 `sconnect-4.4.2-SNAPSHOT-boot.jar` 连接旧库，无需清库或手工 SQL。`upgrade-migration.txt` 记录发现 9 个迁移（新增 `4.4.2.0`）、日志“Version increased from 4.4.1.0 to 4.4.2.0”、执行 SQL、记录迁移版本并完成 patch。`upgraded-schema.txt` 记录版本 `4004002000`、哨兵租户内容完整、表约束和索引与空库一致。

## 已知边界与待验事项

- 倍率服务 PR #18 仍是草稿且冲突；合并顺序需组长协调。本分支的实际联调绑定它的具体提交，若其契约变更需重跑本记录。
- 历史写入同步执行。数据库写入故障时不会返回成功或自动重试求解，返回固定安全 500 `GENERAL`；本轮已用临时触发器真实注入写入失败并核对回滚，但没有模拟数据库服务器宕机、连接池耗尽或离线补偿。服务单元测试还覆盖不伪装成功与不二次调用下游。
- 没有幂等键或去重；同一逻辑输入被受理两次是两条记录。结果大小上限 8192 UTF-8 字节，正常公开结果远小于上限。管理员不能跨用户查历史，历史没有删除、导出或搜索。
- 超时与下游 422/坏响应主要在模块模拟服务验证；本轮真实故障只停止真实 S1 产生 503。真实 S1 固定算例无法自然产生超时或坏响应，未把这部分写成实机复跑。
- 资格、独立系统回归、页面接入、生产 Docker 部署、性能与安全测量由组长及同学 3/4/5 继续；本目录只声明同学 2 的模块候选和本地真实集成结果。

## DSH 归档

DSH 0.2.2-rc.5 真实四角色任务 `B2-DSH-20261217` 由项目经理会话创建 requirements/developer/tester 三个独立子会话，首轮发现的问题已修复并另做最终复核。会话 ID、模型、可见 Markdown 导出、最终独立复跑结果与人工核对见 [dsh/README.md](dsh/README.md)。

本目录的脚本、原始输出、报告和会话导出校验值见 `SHA256SUMS.txt`（不含清单自身）；临时账号、密码、令牌和环境文件已在验收结束后删除。
