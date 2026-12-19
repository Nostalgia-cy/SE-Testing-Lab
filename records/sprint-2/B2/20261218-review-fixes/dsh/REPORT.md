# DSH 独立复核与模块回归报告（B2-DSH-20261218-FEEDBACK）

日期：2026-12-18  
范围：Issue #31（建号 `tenantId` 类型错误）、Issue #30（停服后 503/504 分类）。  
性质：实现后独立复核与模块回归；不复现 red/green，不调用 runner。

## 结论

- **Issue #31：通过。** 两层入口均将 malformed/unreadable 请求体固定为 HTTP 400、`BAD_REQUEST_PARAMS`（errorCode=31）、固定消息 `Invalid request body`，不返回 Jackson 类名/解析位置/异常原文；类型正确的对象仍进入 403 越权或正常建号路径。父证据的 403/200 与账号计数符合两条验收。未发现阻断缺陷。
- **Issue #30：符合 G0，无真实缺陷。** 保持“连接被拒/一般 I/O→503 `SIMULATION_UNAVAILABLE`，连接或请求总超时→504 `SIMULATION_TIMEOUT`”，未把真实超时统一改成 503。`UnavailableException` 保留非超时 I/O cause；下游失败日志仅含 `runId`、固定 `failureType`、`elapsedMs`，不含端点或异常原文。
- **本机 DSH 独立证据仅限 6 类模块测试 24/24 通过。** 真实 HTTP、数据库、真实建号、停服/恢复、网络超时与 Docker 结果均只来自父记录审阅，不是本机复跑。

## 独立复跑与父证据划分

| 验证项 | 本机 DSH 独立复跑 | 父证据（仅审阅，未独立复跑） |
|---|---|---|
| 模块测试 | 6 类 24/24 PASS，Failures/Errors/Skipped 均 0，exit 0；shell 耗时 24.47s（Maven Total 23.394s） | 10 类 36/36 PASS（`module-tests.txt`）；`registered-java-suite.txt` 为 all suites passed |
| Issue #31 真实 HTTP/DB | 未复跑 | `before-red.txt`（exit 1，修复前 500 泄漏）；`green.txt`（exit 0，66 条 PASS，账号 7→9） |
| Issue #30 真实停服/超时 | 未复跑 | `issue30-loopback*.txt`：停服两次 503、恢复 200；`issue30-unresponsive.txt`、`issue30-timeout-core-log.txt`：不回应该地址两次 504 |
| Docker/Windows/浏览器 | 未复验 | 仅说明/反馈材料；本目录无 Docker 原始日志，Docker 约 5s 504 为同学 5 反馈 |

- 独立复跑实际命令、cwd、起止时间、退出码、耗时：`dsh/tester/run-meta.txt`；完整 stdout/stderr 原始输出：`dsh/tester/test-output.log`。未另存原始输出副本。
- 独立复跑命令覆盖 6 类：`SimulationControllerTest` 13、`SimulationClientTest` 3、`SimulationEngineerValidatorTest` 3、`UserRoleAssignmentTest` 2、`UnreadableRequestBodyHandlerTest` 2、`BaseControllerExceptionMappingTest` 1，共 24 项。
- 父记录 `module-tests.txt` 的 36/36 还包含 4 类历史/JWT 测试（10 类合计）；本机未复跑这 4 类，也未复跑真实 HTTP/DB/停服脚本。

## Issue #31 复核

- **安全 400 的两层实现**：`BaseController.java:611-618` 将直接或一层 cause 为 `HttpMessageNotReadableException` 的异常固定映射为 `BAD_REQUEST_PARAMS` / `Invalid request body`；`SconnectErrorResponseHandler.java:136-142` 的通用异常入口与 `:193-199` 的 `handleHttpMessageNotReadable` 同样固定 400/31/固定消息，只以 debug 级别记录异常简单类名。
- **类型错误不泄露**（父证据）：`green.txt:6-50` 为 5 种错误体 × 客户/租户 A 管理员/系统管理员 3 个身份，共 15 个请求、45 条 PASS 断言，均为安全 400/31/固定消息且无 parser 内部信息；`:51` 确认拒绝后账号仍为 7。`before-red.txt:7-8` 证明修复前真实返回 500 且含 `TextNode`、Jackson 类名、类加载器与地址。
- **合法对象与越权回归**（父证据）：`green.txt:52-56` 四个身份（含租户 B 管理员）提交各自真实外部租户的合法对象均 403/errorCode=20，账号仍为 7；`:57-67` 本租户管理员省略 `tenantId` 或显式提交本租户对象均 200、归属调用者租户，激活后真实登录为 `SIMULATION_ENGINEER`，计数 7→8→9。
- **代码/单测**：`UnreadableRequestBodyHandlerTest` 验证 5 类错误体固定安全 400，并验证类型正确对象仍到达 controller（MockMvc/advice，不是真实 HTTP）；模块回归 24/24 通过。
- **非阻断缺项**：malformed 矩阵未包含 `tenant_admin_b`（同角色 B 管理员已由越权用例覆盖）；“拒绝不新增账号”仅由父真实 HTTP 计数覆盖，无单测直接断言。另：`docs/backend-feedback-20261218.md:22` 将“45 条 PASS 断言”表述为“45 个不同角色/错误类型请求”，按 `verify_issue31.py:96-107` 实为 15 个错误请求（5 类×3 身份，每请求 3 条断言）；不影响修复结论，但文档计数建议更正。

## Issue #30 复核

- **G0 映射保持**：`docs/architecture.md:54-55` 与 `docs/backend-sprint1.md:95-96` 规定拒绝连接/不可用→503、连接或请求超时→504。`SimulationClient.java:50-62` 总时限到达时抛 `HttpTimeoutException`，非超时 `ExecutionException` 以原 cause 构造 `UnavailableException`；`SimulationController.java:178-191` 将 `HttpTimeoutException`→504、`IOException`/中断→503，未将真实超时改写为 503。
- **日志脱敏**：`SimulationController.java:360-373` 仅记录 `runId`、固定 `failureType`、`elapsedMs`；`failureType`（`:375-402`）输出 `CONNECT_TIMEOUT`、`REQUEST_TIMEOUT`、`CONNECTION_REFUSED`、`CONNECTION_FAILED`、`DNS_RESOLUTION_FAILED`、`NO_ROUTE_TO_HOST`、`IO_FAILURE` 等固定值，不写端点、身份、下游正文或异常原文。父日志样本与代码一致。
- **父证据**：回环端口关闭场景两次 503（12.63/6.53ms，`CONNECTION_REFUSED`，`:4-8`），恢复后 200；不回应地址两次 504（5509.7/5013.6ms，`REQUEST_TIMEOUT`，内部 5008/5001ms）。Docker 停服后约 5s 的 504 只来自反馈/说明，本目录无原始记录；若最终容器实测确为超时，应由组长按 G0 修订 J8 判据并由部署补网络路径证据，不应让后端谎报 503。

## 非阻断风险与缺失测试

1. **超时类型判定**：控制器只把 `HttpTimeoutException` 归入 504；若平台/网络栈以 `ConnectException("Connection timed out")` 或更外层包装上报，可能落入 503 且分类为 `CONNECTION_FAILED`（`SimulationClient.java:58-62`、`SimulationController.java:178-187,375-402`）。当前 JDK 异步客户端正常路径为 `HttpConnectTimeoutException`/`HttpTimeoutException`；真实连接超时未取得 HTTP 样本。
2. **异常包装残余**：`BaseController.java:611-618` 只检查直接异常与一层 cause；`SconnectErrorResponseHandler.java:136` 的通用 `handle` 只识别顶层 `HttpMessageNotReadableException`，`/error`（`:104-112`）及通用兜底（`:169-172`）仍可能回显异常原文。当前已验 malformed 路径不经过这些残余分支，故不阻断本次验收。
3. **服务端日志**：`BaseController.java:601-609` 在开启控制器堆栈日志时、`SconnectErrorResponseHandler.java:131` 在 DEBUG 级别仍可能记录原始异常文本；对外响应保持安全。`SimulationController` 下游失败日志已脱敏且无此问题。
4. **测试覆盖**：`BaseControllerExceptionMappingTest` 只构造直接 `HttpMessageNotReadableException`，未测 cause 包装；`UnreadableRequestBodyHandlerTest` 只走 advice，未覆盖经 BaseController 的 MVC 端到端；`SimulationControllerTest` 的 `failureType` 用例未覆盖 `IO_FAILURE`、`INTERRUPTED`、`RESPONSE_PROCESSING_ERROR`，也没有日志字段断言（与 README“覆盖 BaseController cause 与全部安全日志类型”的表述有偏差）；缺连接超时→504 的端到端测试。
5. **实网/DNS 缺样本**：真实 DNS 失败因本机透明代理返回 502 未取得样本；`CONNECT_TIMEOUT`、`DNS_RESOLUTION_FAILED`、`NO_ROUTE_TO_HOST` 的分类主要依赖单测/静态审查。

## 验证边界

- 本机未执行最终 Docker/Windows 部署、浏览器人工复测、真实账号登录/建号、真实停服恢复、真实网络超时/DNS 复验；以上均只来自父记录，不能以本机回环/不可达地址实验替代最终容器复验。
- 本次 DSH 写入仅限 `records/sprint-2/B2/20261218-review-fixes/dsh/`；Maven 仅更新被忽略的 `target`。未修改源码、测试、docs、配置或旧记录，未提交/推送；未读取或输出凭证，未访问 `/private/tmp` 账号文件；未调用 runner。

## 角色交接

- requirements：`dsh/handoff/requirements.md`
- developer：`dsh/handoff/developer.md`
- tester：`dsh/handoff/tester.md`
