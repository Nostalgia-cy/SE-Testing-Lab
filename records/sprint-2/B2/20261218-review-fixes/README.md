# 2026-12-18 联验反馈修复：Issue #31 与 #30

对应 [Issue #31](https://github.com/k0mondor/SE-Testing-Lab/issues/31)、[Issue #30](https://github.com/k0mondor/SE-Testing-Lab/issues/30) 和原任务 [PR #27](https://github.com/k0mondor/SE-Testing-Lab/pull/27)。组长反馈基线为最新 main c049f1f（4.4.2 RC）。本分支已合入 origin/main，core 在该基线上修复；新增 webconsole 改动不属于本记录。

## Issue #31 建号类型错误

### 有效红灯与原因

before-red.txt（退出码 1）为修复前真实客户登录后的 HTTP 响应：tenantId 传另一租户的 UUID 字符串，得到 HTTP 500；原始 message 含 TextNode cannot be cast to ObjectNode、Jackson 包名、类加载器和地址。数据库初始账号数为 7，红灯在错误类型首项即停止，没有创建账号。

失败发生在 @RequestBody User 反序列化阶段，早于权限/业务校验。BaseController.handleException 把未知异常归为 GENERAL，SconnectErrorResponseHandler 的平台请求体处理分支使用 parser 原文，因此必须两层同时分类并固定对外消息。

### 修复与真实回归

- BaseController 将 HttpMessageNotReadableException（含 cause）映射为 BAD_REQUEST_PARAMS，固定消息 Invalid request body。
- SconnectErrorResponseHandler 对平台异常分发和通用 runtime 入口都采用同一固定 400，不返回 Jackson 类名、解析位置或异常文本。
- green.txt 共 **66 条 PASS**，使用真实客户、租户 A/B 管理员及系统管理员密码登录：
  - 5 种错误体（UUID 字符串、数字、数组、非法 id 的对象、坏 JSON）×3 个调用身份均返回 400、errorCode=31、固定消息且不含内部类型；账号计数仍为 7。
  - 4 种类型的合法外来租户对象请求分别由客户、租户 A 管理员、租户 B 管理员、系统管理员提交；使用各自真正的外部租户对象，全部 403 errorCode=20；计数仍为 7。
  - 租户 A 管理员省略 tenantId 正常创建工程师，返回 200，归属租户 A；数据库 +1；通过激活链接设置随机密码后真实登录，/api/auth/user 返回 SIMULATION_ENGINEER。
  - 租户 A 管理员显式提交本租户 {id, entityType:"TENANT"} 对象也返回 200，归属规范化为调用者租户；数据库再 +1，最终 9。

最终真实复测版本是包含 Issue #31/#30 修复的 JAR，核心源码为合并后的 c049f1f + 本 PR 修复。账号/密码/令牌只在本地临时文件，输出不含上述凭证；验收后临时文件已删除。

## Issue #30 停服与超时分类

### 真实停服/恢复：回环端口关闭为拒绝连接

verify_issue30.py 自启真实同学 1 pandapower 服务（PR #18 2ead691），使用真实工程师登录和 core 默认 2s 连接/5s 总超时。issue30-loopback.txt 与 issue30-loopback-core-log.txt：

| 步骤 | 对外结果 | HTTP 耗时 | core 脱敏日志 |
|---|---|---:|---|
| 停服前 | 200，收敛 | 609.59 ms | accepted → completed 200 |
| 停止真实 S1 后第 1 次 | **503 SIMULATION_UNAVAILABLE** | 12.63 ms | failureType=CONNECTION_REFUSED, elapsedMs=1 |
| 仍停止，第 2 次 | **503 SIMULATION_UNAVAILABLE** | 6.53 ms | failureType=CONNECTION_REFUSED, elapsedMs=0 |
| 恢复同一 S1 后立即重试 | **200，收敛** | 67.31 ms | accepted → completed 200 |

本机同进程停 Waitress 后回环端口立即拒绝（RST），所以实际是503；两次请求各尝试下游一次，无自动重试。JDK 异步客户端保留的原因链为 ConnectException(null) → ClosedChannelException，按拒绝连接记录。

### 不回应的网络路径：约5秒总时限为504

为区分“连接被拒”与“连接/等待期间无响应”，另启隔离 core，把同一 S1 端点配置为不回应的地址 10.255.255.1:18080，2s connect/5s request 配置不变。issue30-unresponsive.txt 与 issue30-timeout-core-log.txt：

| 请求 | 对外结果 | HTTP 侧耗时 | core 日志 |
|---|---|---:|---|
| 第 1 次 | **504 SIMULATION_TIMEOUT** | 5509.7 ms | failureType=REQUEST_TIMEOUT, elapsedMs=5008 |
| 第 2 次 | **504 SIMULATION_TIMEOUT** | 5013.6 ms | failureType=REQUEST_TIMEOUT, elapsedMs=5001 |

这是实际客户端异常 java.net.http.HttpTimeoutException: request timed out，不是把503改写为504。与组长/同学5在 Docker 停 simulation 后两次约5秒收到504的现象相符：停止的容器网络路径没有立即返回 RST，core 在总超时到达时按 G0 返回504。

### 代码调整与 G0 判断

- SimulationClient.UnavailableException 保留非超时 I/O cause，便于安全分类，不改变调用方对外结果。
- SimulationController 以 System.nanoTime 计算请求耗时，只记录固定类型，不写端点、身份、下游正文或异常原文。类型包括 CONNECTION_REFUSED、CONNECTION_FAILED、DNS_RESOLUTION_FAILED、NO_ROUTE_TO_HOST、CONNECT_TIMEOUT、REQUEST_TIMEOUT、INTERRUPTED、RESPONSE_PROCESSING_ERROR、IO_FAILURE。
- G0 明确：连接被拒/一般连接失败→503，连接超时或请求总超时→504。本分支保持该映射；Issue #30 的 Docker 结果若实测为超时，应由组长修订 J8 判据，而不是让后端把真实超时谎报503。部署同学仍需在最终容器环境记录实际网络路径及恢复/原平台可用性；本机回环和不可达地址实验不能替代 Docker 复验。
- 本机环境有透明网络代理，.invalid 主机名被代理返回502，未获得真实 DNS 失败 HTTP 样本；DNS/连接超时子类的分类由模块单测覆盖。

## 自动化回归

命令（仓库根）：

~~~~sh
GIT_CONFIG_COUNT=0 mvn -o -B -ntp -nsu \
  -f app/deliverable/core/src/application/pom.xml \
  -Dtest=SimulationControllerTest,SimulationHistoryControllerTest,SimulationHistoryServiceTest,SimulationHistorySchemaTest,SimulationClientTest,SimulationJwtTest,UserRoleAssignmentTest,SimulationEngineerValidatorTest,UnreadableRequestBodyHandlerTest,BaseControllerExceptionMappingTest \
  -Dsurefire.failIfNoSpecifiedTests=false test
~~~~

module-tests.txt：**37/37 通过**，0 失败/错误/跳过，BUILD SUCCESS。新增/增强覆盖：请求体错误类型固定安全400；有效对象仍进入 controller；BaseController 与通用 advice 的深层 cause 分类；拒绝连接原因保留及拒绝连接/超时/一般 I/O 等关键分类；原仿真/历史/角色/JWT 全部回归。module-tests-attempt1.txt 保留新增测试缺少 import 的一次编译失败，修正后最终转绿。app/script/test/run.sh java 已注册并执行新测试，见 registered-java-suite.txt。core-application-build.txt 记录 4.4.2-SNAPSHOT boot JAR 构建成功。

## 材料说明与边界

- 接口与排查说明见 [docs/backend-feedback-20261218.md](../../../../docs/backend-feedback-20261218.md)。
- DSH 四角色后续复核、独立复跑及审计后加固另见本目录 [dsh/README.md](dsh/README.md)。
- 未在本机执行最终 Docker/Windows 部署、浏览器人工复测或同学4独立系统回归；Issue #30 的容器结果由同学5补充，Issue #31 的 PR 验证主体是真实 core HTTP、数据库计数、模块测试及 DSH 复核。
