# DSH 会话导出 · 核对 Issue #31/#30 验收

- 任务 ID：`B2-DSH-20261218-FEEDBACK`
- 主会话/子会话 ID：`81ce36ea-fa10-46ef-b216-2d5d08a31baa`
- Agent 预设：`requirements-analyst`
- 父会话：`session-0225647e-d43d-4285-9d09-24f1551360ab`
- 子角色标签：核对 Issue #31/#30 验收
- 模型：`deepseek-flash`；推理等级：`high`
- 工作目录：`/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab`
- 来源：DSH `session.v4.jsonl.zstd`。
- 导出范围：实际用户/父 Agent 消息、助手可见正文、工具调用参数和工具实际结果。
- 已排除：模型内部 reasoning/思考、传输握手、轮询/用量事件、系统提示和凭证。

## 用户 / 父 Agent 输入

你是独立角色 requirements（requirements-analyst）。任务 B2-DSH-20261218-FEEDBACK：对已实现候选做实现后只读需求复核，不编辑、不测试、不运行 Maven/runner、不提交推送。仅可读取任务相关文件，不扫描全仓，不读取/输出任何密钥、密码、令牌或 /private/tmp 账号文件。

范围：最新联验反馈 Issue #31（建号 tenantId 类型错误）和 Issue #30（停服后 503/504 分类）。这是审计/基线回归，不制造 red/green，不调用 runner init/red/green/deliver。

请阅读并核对必要材料：
- docs/backend-feedback-20261218.md、docs/architecture.md 的错误映射、docs/backend-sprint1.md
- 实现：app/deliverable/core/src/application/src/main/java/com/sconnect/server/controller/BaseController.java、com/sconnect/server/exception/SconnectErrorResponseHandler.java、com/sconnect/server/service/simulation/SimulationClient.java、com/sconnect/server/controller/SimulationController.java（按需）
- 父证据 records/sprint-2/B2/20261218-review-fixes/：README.md、before-red.txt、green.txt、issue30-loopback.txt、issue30-loopback-core-log.txt、issue30-unresponsive.txt、issue30-timeout-core-log.txt、module-tests.txt、registered-java-suite.txt（必要时看 verify_issue31.py/verify_issue30.py 了解验收覆盖，但不要执行）
- 测试可按需只读：BaseControllerExceptionMappingTest、UnreadableRequestBodyHandlerTest、SimulationClientTest、SimulationControllerTest、UserRoleAssignmentTest、SimulationEngineerValidatorTest（路径在 core/src/application/src/test/java 下）

必须核对：
1. Issue #31 两条验收：(a) tenantId 类型错误返回安全 4xx 且不暴露内部类型/异常原文；(b) 错误类型、合法对象越权、同租户正常建号回归，以及被拒绝请求无新增账号。区分父证据覆盖与本机未复跑。
2. Issue #30 是否按 G0 保留真实超时（连接/请求超时→504），不要为迎合反馈统一改成 503；核对映射代码和父证据，指出真实缺陷、非阻断风险、缺失验证/缺项。
3. 明确哪些结论有父证据支持、哪些仅单测/未验证（如 Docker/Windows 未复验、DNS 真实失败缺样本）。

最终答复尽量精简：给出 Issue #31/#30 结论、证据（文件与行号/键值）、缺项；末尾单列「最终交接」正文（≤100字，中文，将原样保存到 dsh/handoff/requirements.md）。不要输出任何凭证。

Your final answer is delivered automatically if your parent is still online. Include the result and relevant evidence in that answer; the parent does not receive your full transcript, tool output, or reasoning. If your last action is a message to your parent, the completion notice omits your final answer; include the result and relevant evidence in that message.

## 用户 / 父 Agent 输入

<system-reminder>
The following information describes your current session:

Current working directory: "/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab".

Current DSH file policy: workspace-write. Any available operation enforced by the DSH file sandbox may modify files under the session workspace: "/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab". Some platform temporary areas may also be writable.

Approval prompts are disabled in this session: actions that require approval are rejected automatically — do not request sandbox escalation (do not set `sandbox_permissions`).

You are a subagent delegated by agent "lead".
Your name is "requirements".
The root agent of your collaboration tree is "lead".

To message other agents, use send_message({ agent: "<agent-name>", message: "..." }).
Use list_agents({}) to find your collaborator agents and their names.

You are a delegated subagent: your permission scope was fixed when you were started and cannot be widened from inside this session — operations that require approval are rejected automatically. When the task needs access beyond that scope, do not retry the denied operation; state the limitation in your reply so the delegating agent can handle it.

Current DeepSeek Harness implementation checkout: "/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab/agent-team/.runtime/".

Current DeepSeek Harness Web GUI URL: "http://127.0.0.1:3080".
</system-reminder>

## 用户 / 父 Agent 输入

Time sampled while preparing turn 1, step 1: 2026-12-18T10:12:54+08:00[Asia/Shanghai]
Browser time zone for this request: unavailable. Ask the user to clarify otherwise-unqualified dates and times.
Elapsed since the preceding model-visible message: unavailable.

## 工具调用 · `bash`

调用 ID：`call_00_vqV29AIrPSM4sQVFvkc22869`

```text
{
  "description": "Check required docs and evidence files exist",
  "command": "ls -la docs/backend-feedback-20261218.md docs/architecture.md docs/backend-sprint1.md records/sprint-2/B2/20261218-review-fixes/ 2>&1 | head -40"
}
```

### 实际结果 · `bash` · `call_00_vqV29AIrPSM4sQVFvkc22869`

```text
-rw-r--r--@ 1 chellyma  staff  6958 Dec 17 15:42 docs/architecture.md
-rw-r--r--@ 1 chellyma  staff  5681 Dec 18 10:10 docs/backend-feedback-20261218.md
-rw-r--r--@ 1 chellyma  staff  9067 Dec 18 10:10 docs/backend-sprint1.md

records/sprint-2/B2/20261218-review-fixes/:
total 360
drwxr-xr-x@ 21 chellyma  staff    672 Dec 18 10:12 .
drwxr-xr-x@  4 chellyma  staff    128 Dec 18 10:01 ..
-rw-r--r--@  1 chellyma  staff   6994 Dec 18 10:11 README.md
-rw-r--r--@  1 chellyma  staff      2 Dec 18 10:11 before-red.exit
-rw-r--r--@  1 chellyma  staff   1396 Dec 18 10:01 before-red.txt
-rw-r--r--@  1 chellyma  staff  44582 Dec 18 10:11 core-application-build.txt
drwxr-xr-x@  4 chellyma  staff    128 Dec 18 10:12 dsh
-rw-r--r--@  1 chellyma  staff      2 Dec 18 10:11 green.exit
-rw-r--r--@  1 chellyma  staff   4149 Dec 18 10:04 green.txt
-rw-r--r--@  1 chellyma  staff   1348 Dec 18 10:09 issue30-loopback-core-log.txt
-rw-r--r--@  1 chellyma  staff      2 Dec 18 10:11 issue30-loopback.exit
-rw-r--r--@  1 chellyma  staff    516 Dec 18 10:09 issue30-loopback.txt
-rw-r--r--@  1 chellyma  staff    852 Dec 18 10:10 issue30-timeout-core-log.txt
-rw-r--r--@  1 chellyma  staff      2 Dec 18 10:11 issue30-unresponsive.exit
-rw-r--r--@  1 chellyma  staff    412 Dec 18 10:10 issue30-unresponsive.txt
-rw-r--r--@  1 chellyma  staff      2 Dec 18 10:11 module-tests.exit
-rw-r--r--@  1 chellyma  staff  57913 Dec 18 10:10 module-tests.txt
-rw-r--r--@  1 chellyma  staff      2 Dec 18 10:11 registered-java-suite.exit
-rw-r--r--@  1 chellyma  staff    659 Dec 18 10:11 registered-java-suite.txt
-rw-r--r--@  1 chellyma  staff   4056 Dec 18 10:06 verify_issue30.py
-rw-r--r--@  1 chellyma  staff   7843 Dec 18 10:04 verify_issue31.py
```

## 工具调用 · `bash`

调用 ID：`call_01_fP2SucXunV4cVTekXmhb8663`

```text
{
  "description": "Check implementation source paths exist",
  "command": "ls app/deliverable/core/src/application/src/main/java/com/sconnect/server/controller/BaseController.java app/deliverable/core/src/application/src/main/java/com/sconnect/server/exception/SconnectErrorResponseHandler.java app/deliverable/core/src/application/src/main/java/com/sconnect/server/service/simulation/SimulationClient.java app/deliverable/core/src/application/src/main/java/com/sconnect/server/controller/SimulationController.java 2>&1"
}
```

### 实际结果 · `bash` · `call_01_fP2SucXunV4cVTekXmhb8663`

```text
app/deliverable/core/src/application/src/main/java/com/sconnect/server/controller/BaseController.java
app/deliverable/core/src/application/src/main/java/com/sconnect/server/controller/SimulationController.java
app/deliverable/core/src/application/src/main/java/com/sconnect/server/exception/SconnectErrorResponseHandler.java
app/deliverable/core/src/application/src/main/java/com/sconnect/server/service/simulation/SimulationClient.java
```

## 工具调用 · `read`

调用 ID：`call_00_dvjNwSCDdpDIITvvki793691`

```text
{
  "file_path": "docs/backend-feedback-20261218.md"
}
```

## 工具调用 · `read`

调用 ID：`call_01_T9xVNnTliNAl6C4cG36i5207`

```text
{
  "file_path": "records/sprint-2/B2/20261218-review-fixes/README.md"
}
```

### 实际结果 · `read` · `call_00_dvjNwSCDdpDIITvvki793691`

````text
<path>/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab/docs/backend-feedback-20261218.md</path>
<type>file</type>
<content>
1: # 2026-12-18 联验反馈：建号反序列化与停服超时分类
2: 
3: 本文记录组长在最新 `main`（`c049f1f`）验收后建立的两个后端相关 Issue 及排查结果。验证使用隔离 PostgreSQL、真实 core HTTP 和真实账号；完整原始输出见 [反馈修复验收记录](../records/sprint-2/B2/20261218-review-fixes/README.md)。
4: 
5: ## Issue #31：建号 `tenantId` 类型错误
6: 
7: ### 复现与原因
8: 
9: 客户用户真实登录后调用 `POST /api/user?sendActivationMail=false`，把 `tenantId` 误传为另一租户的 UUID **字符串**。修复前实际得到 HTTP 500，响应 `message` 直接包含 `TextNode cannot be cast to ObjectNode`、Jackson 包名、类加载器和加载器地址，`errorCode=2`。这是消息转换/反序列化错误，发生在进入 `UserController.saveUser` 的权限与业务校验之前。
10: 
11: 两条异常处理路径都需要分类：控制器继承的 `BaseController.handleException` 把未知异常折叠为 `GENERAL`；全局 `SconnectErrorResponseHandler` 的通用错误路径也会使用原始异常文本。只改控制器业务判断无法覆盖反序列化阶段。
12: 
13: ### 修复后的分层契约
14: 
15: | 阶段 | 样例 | 结果 |
16: |---|---|---|
17: | 请求解析/类型转换 | `tenantId` 为 UUID 字符串、数字、数组、缺少/非法 `id` 的对象，或 JSON 语法错误 | **400**，平台错误体 `errorCode=31 BAD_REQUEST_PARAMS`，固定消息 `Invalid request body`；不含类名、解析位置或异常文本 |
18: | 已认证但无建号权限 | 客户或系统管理员提交类型正确的工程师对象 | **403**，`errorCode=20 PERMISSION_DENIED` |
19: | 类型正确但跨租户 | 租户 A 管理员把类型正确的 `tenantId` 对象指向租户 B | **403**，无新增账号 |
20: | 同租户合法建号 | 本租户管理员省略 `tenantId`，或显式提交本租户合法对象 | **200**；账号归属调用者租户，可激活并真实登录为 `SIMULATION_ENGINEER` |
21: 
22: 物理数据库 `sc_user` 在测试库中的计数为：初始 7；45 个不同角色/错误类型请求后仍 7；四类类型正确的越权请求后仍 7；一次合法建号后 8；再提交显式本租户对象后 9。拒绝请求不会产生影子账号。
23: 
24: 实现涉及 `BaseController` 和 `SconnectErrorResponseHandler` 两层固定映射，并由 `BaseControllerExceptionMappingTest`、`UnreadableRequestBodyHandlerTest` 与真实 HTTP 回归覆盖。该规则适用于 malformed/unreadable 请求体；业务字段校验仍由原控制器和 validator 返回各自的 400/403，不把所有客户端错误混成同一分支。
25: 
26: ## Issue #30：停服后返回 504 还是 503
27: 
28: ### 实测差异
29: 
30: | 场景 | 首次/两次结果 | 耗时 | 脱敏日志分类 | 与 G0 |
31: |---|---:|---:|---|---|
32: | 真实 S1 在回环端口正常运行 | 200 收敛 | 约 610 ms（含首次调用） | 正常完成 | 符合 |
33: | 仅停止真实 S1，端口关闭（TCP RST/拒绝连接） | 连续两次 **503 `SIMULATION_UNAVAILABLE`** | 12.63 ms、6.53 ms | `CONNECTION_REFUSED`，内部约 1 ms、0 ms | 符合“连接被拒/不可用→503” |
34: | 恢复真实 S1，同 core 立即重试 | **200** 收敛 | 67.31 ms | 正常完成 | 符合恢复重试 |
35: | 隔离 core 指向不回应的网络地址（连接期间无响应，模拟停服后丢包） | 连续两次 **504 `SIMULATION_TIMEOUT`** | HTTP 侧 5509.7 ms、5013.6 ms；core 内部 5008 ms、5001 ms | `REQUEST_TIMEOUT` | 符合“连接或请求超时→504” |
36: 
37: 组长/同学 5 在 Docker 停 `simulation` 后收到两次约 5 秒的 504，与上表“关闭端口立即拒绝→503”不同，却与“地址不再响应、总时限到达→504”的实测一致。容器停止后网络路径可能丢弃 SYN 或挂起连接，不能预先断言一定收到 RST；应以实际失败类型为准。
38: 
39: ### 保留 G0 映射并增强内部诊断
40: 
41: - 拒绝连接（`ConnectException`，JDK 异步客户端在回环关闭时可能为无 message 且 cause 为 `ClosedChannelException`）→ 503 `SIMULATION_UNAVAILABLE`。
42: - 无法解析主机（`UnknownHostException` / `UnresolvedAddressException`）→ 503 `SIMULATION_UNAVAILABLE`。
43: - 无路由（`NoRouteToHostException`）或其他一般 I/O → 503 `SIMULATION_UNAVAILABLE`。
44: - 连接超时（`HttpConnectTimeoutException`）或整体请求超时（`HttpTimeoutException` / 5 秒总时限）→ 504 `SIMULATION_TIMEOUT`。本轮不把真实 504 改写成 503。
45: 
46: `SimulationClient` 现在保留非超时 I/O 的原因链；`SimulationController` 只向服务日志写固定的失败分类，不输出端点、用户/租户、凭证或原始异常正文，例如：
47: 
48: ```text
49: Simulation run downstream failure: runId=<uuid>, failureType=CONNECTION_REFUSED, elapsedMs=1
50: Simulation run downstream failure: runId=<uuid>, failureType=REQUEST_TIMEOUT, elapsedMs=5008
51: ```
52: 
53: 这样部署和系统测试可按 runId 区分拒绝连接、解析失败、连接/请求超时和普通 I/O，同时对外错误码不变。Issue #30 无需为迎合停服预期将 504 改成 503；若 Docker 实测确为超时，应由组长更新 J8 判据并由部署同学补充实际网络路径证据。本机没有复跑最终 Docker 环境，不能用回环实验替代同学 5 的容器级复验。
54: 
55: ## 验证范围
56: 
57: 最终后端模块测试在本分支 36 项中覆盖请求体安全 400、角色/租户拒绝、失败分类及既有仿真/历史回归；真实 HTTP 证据包括 Issue #31 的错误类型、403、正常建号/激活/登录和数据库计数，以及 Issue #30 的真实停服/恢复与不回应地址超时。暂未完成最终 Docker/Windows 部署复验与页面人工复测，相关结论仍标为待同学 5 和组长确认。

(End of file - total 57 lines)
</content>
````

### 实际结果 · `read` · `call_01_T9xVNnTliNAl6C4cG36i5207`

```text
<path>/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab/records/sprint-2/B2/20261218-review-fixes/README.md</path>
<type>file</type>
<content>
1: # 2026-12-18 联验反馈修复：Issue #31 与 #30
2: 
3: 对应 [Issue #31](https://github.com/k0mondor/SE-Testing-Lab/issues/31)、[Issue #30](https://github.com/k0mondor/SE-Testing-Lab/issues/30) 和原任务 [PR #27](https://github.com/k0mondor/SE-Testing-Lab/pull/27)。组长反馈基线为最新 main c049f1f（4.4.2 RC）。本分支已合入 origin/main，core 在该基线上修复；新增 webconsole 改动不属于本记录。
4: 
5: ## Issue #31 建号类型错误
6: 
7: ### 有效红灯与原因
8: 
9: before-red.txt（退出码 1）为修复前真实客户登录后的 HTTP 响应：tenantId 传另一租户的 UUID 字符串，得到 HTTP 500；原始 message 含 TextNode cannot be cast to ObjectNode、Jackson 包名、类加载器和地址。数据库初始账号数为 7，红灯在错误类型首项即停止，没有创建账号。
10: 
11: 失败发生在 @RequestBody User 反序列化阶段，早于权限/业务校验。BaseController.handleException 把未知异常归为 GENERAL，SconnectErrorResponseHandler 的平台请求体处理分支使用 parser 原文，因此必须两层同时分类并固定对外消息。
12: 
13: ### 修复与真实回归
14: 
15: - BaseController 将 HttpMessageNotReadableException（含 cause）映射为 BAD_REQUEST_PARAMS，固定消息 Invalid request body。
16: - SconnectErrorResponseHandler 对平台异常分发和通用 runtime 入口都采用同一固定 400，不返回 Jackson 类名、解析位置或异常文本。
17: - green.txt 共 **66 条 PASS**，使用真实客户、租户 A/B 管理员及系统管理员密码登录：
18:   - 5 种错误体（UUID 字符串、数字、数组、非法 id 的对象、坏 JSON）×3 个调用身份均返回 400、errorCode=31、固定消息且不含内部类型；账号计数仍为 7。
19:   - 4 种类型的合法外来租户对象请求分别由客户、租户 A 管理员、租户 B 管理员、系统管理员提交；使用各自真正的外部租户对象，全部 403 errorCode=20；计数仍为 7。
20:   - 租户 A 管理员省略 tenantId 正常创建工程师，返回 200，归属租户 A；数据库 +1；通过激活链接设置随机密码后真实登录，/api/auth/user 返回 SIMULATION_ENGINEER。
21:   - 租户 A 管理员显式提交本租户 {id, entityType:"TENANT"} 对象也返回 200，归属规范化为调用者租户；数据库再 +1，最终 9。
22: 
23: 最终真实复测版本是包含 Issue #31/#30 修复的 JAR，核心源码为合并后的 c049f1f + 本 PR 修复。账号/密码/令牌只在本地临时文件，输出不含上述凭证；验收后临时文件已删除。
24: 
25: ## Issue #30 停服与超时分类
26: 
27: ### 真实停服/恢复：回环端口关闭为拒绝连接
28: 
29: verify_issue30.py 自启真实同学 1 pandapower 服务（PR #18 2ead691），使用真实工程师登录和 core 默认 2s 连接/5s 总超时。issue30-loopback.txt 与 issue30-loopback-core-log.txt：
30: 
31: | 步骤 | 对外结果 | HTTP 耗时 | core 脱敏日志 |
32: |---|---|---:|---|
33: | 停服前 | 200，收敛 | 609.59 ms | accepted → completed 200 |
34: | 停止真实 S1 后第 1 次 | **503 SIMULATION_UNAVAILABLE** | 12.63 ms | failureType=CONNECTION_REFUSED, elapsedMs=1 |
35: | 仍停止，第 2 次 | **503 SIMULATION_UNAVAILABLE** | 6.53 ms | failureType=CONNECTION_REFUSED, elapsedMs=0 |
36: | 恢复同一 S1 后立即重试 | **200，收敛** | 67.31 ms | accepted → completed 200 |
37: 
38: 本机同进程停 Waitress 后回环端口立即拒绝（RST），所以实际是503；两次请求各尝试下游一次，无自动重试。JDK 异步客户端保留的原因链为 ConnectException(null) → ClosedChannelException，按拒绝连接记录。
39: 
40: ### 不回应的网络路径：约5秒总时限为504
41: 
42: 为区分“连接被拒”与“连接/等待期间无响应”，另启隔离 core，把同一 S1 端点配置为不回应的地址 10.255.255.1:18080，2s connect/5s request 配置不变。issue30-unresponsive.txt 与 issue30-timeout-core-log.txt：
43: 
44: | 请求 | 对外结果 | HTTP 侧耗时 | core 日志 |
45: |---|---|---:|---|
46: | 第 1 次 | **504 SIMULATION_TIMEOUT** | 5509.7 ms | failureType=REQUEST_TIMEOUT, elapsedMs=5008 |
47: | 第 2 次 | **504 SIMULATION_TIMEOUT** | 5013.6 ms | failureType=REQUEST_TIMEOUT, elapsedMs=5001 |
48: 
49: 这是实际客户端异常 java.net.http.HttpTimeoutException: request timed out，不是把503改写为504。与组长/同学5在 Docker 停 simulation 后两次约5秒收到504的现象相符：停止的容器网络路径没有立即返回 RST，core 在总超时到达时按 G0 返回504。
50: 
51: ### 代码调整与 G0 判断
52: 
53: - SimulationClient.UnavailableException 保留非超时 I/O cause，便于安全分类，不改变调用方对外结果。
54: - SimulationController 以 System.nanoTime 计算请求耗时，只记录固定类型，不写端点、身份、下游正文或异常原文。类型包括 CONNECTION_REFUSED、CONNECTION_FAILED、DNS_RESOLUTION_FAILED、NO_ROUTE_TO_HOST、CONNECT_TIMEOUT、REQUEST_TIMEOUT、INTERRUPTED、RESPONSE_PROCESSING_ERROR、IO_FAILURE。
55: - G0 明确：连接被拒/一般连接失败→503，连接超时或请求总超时→504。本分支保持该映射；Issue #30 的 Docker 结果若实测为超时，应由组长修订 J8 判据，而不是让后端把真实超时谎报503。部署同学仍需在最终容器环境记录实际网络路径及恢复/原平台可用性；本机回环和不可达地址实验不能替代 Docker 复验。
56: - 本机环境有透明网络代理，.invalid 主机名被代理返回502，未获得真实 DNS 失败 HTTP 样本；DNS/连接超时子类的分类由模块单测覆盖。
57: 
58: ## 自动化回归
59: 
60: 命令（仓库根）：
61: 
62: ~~~~sh
63: GIT_CONFIG_COUNT=0 mvn -o -B -ntp -nsu \
64:   -f app/deliverable/core/src/application/pom.xml \
65:   -Dtest=SimulationControllerTest,SimulationHistoryControllerTest,SimulationHistoryServiceTest,SimulationHistorySchemaTest,SimulationClientTest,SimulationJwtTest,UserRoleAssignmentTest,SimulationEngineerValidatorTest,UnreadableRequestBodyHandlerTest,BaseControllerExceptionMappingTest \
66:   -Dsurefire.failIfNoSpecifiedTests=false test
67: ~~~~
68: 
69: module-tests.txt：**36/36 通过**，0 失败/错误/跳过，BUILD SUCCESS。新增/增强覆盖：请求体错误类型固定安全400；有效对象仍进入 controller；BaseController cause 分类；拒绝连接原因保留及所有安全日志类型；原仿真/历史/角色/JWT 全部回归。app/script/test/run.sh java 已注册并执行新测试，见 registered-java-suite.txt。core-application-build.txt 记录 4.4.2-SNAPSHOT boot JAR 构建成功（14.546s）。
70: 
71: ## 材料说明与边界
72: 
73: - 接口与排查说明见 [docs/backend-feedback-20261218.md](../../../../docs/backend-feedback-20261218.md)。
74: - DSH 四角色后续复核及独立复跑另见本目录 dsh/（完成后写入）。
75: - 未在本机执行最终 Docker/Windows 部署、浏览器人工复测或同学4独立系统回归；Issue #30 的容器结果由同学5补充，Issue #31 的 PR 验证主体是真实 core HTTP、数据库计数、模块测试及 DSH 复核。

(End of file - total 75 lines)
</content>
```

## 工具调用 · `read`

调用 ID：`call_00_BOLOKlABtg5UPcKJlH7A8504`

```text
{
  "file_path": "app/deliverable/core/src/application/src/main/java/com/sconnect/server/controller/BaseController.java"
}
```

## 工具调用 · `read`

调用 ID：`call_01_DJXZWOMrM5z3Se0SrJeS5760`

```text
{
  "file_path": "app/deliverable/core/src/application/src/main/java/com/sconnect/server/exception/SconnectErrorResponseHandler.java"
}
```

### 实际结果 · `read` · `call_00_BOLOKlABtg5UPcKJlH7A8504`

```text
<path>/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab/app/deliverable/core/src/application/src/main/java/com/sconnect/server/controller/BaseController.java</path>
<type>file</type>
<content>
1: // SPDX-FileCopyrightText: Copyright The ThingsBoard Authors
2: // SPDX-FileCopyrightText: Modifications Copyright ThingsBoard, Inc.
3: // SPDX-License-Identifier: Apache-2.0 AND BUSL-1.1
4: package com.sconnect.server.controller;
5: 
6: import com.fasterxml.jackson.databind.JsonNode;
7: import com.fasterxml.jackson.databind.node.ObjectNode;
8: import com.google.common.util.concurrent.ListenableFuture;
9: import jakarta.mail.MessagingException;
10: import jakarta.servlet.ServletOutputStream;
11: import jakarta.servlet.http.HttpServletResponse;
12: import jakarta.validation.ConstraintViolation;
13: import lombok.Getter;
14: import org.slf4j.Logger;
15: import org.springframework.beans.factory.annotation.Autowired;
16: import org.springframework.beans.factory.annotation.Value;
17: import org.springframework.dao.DataAccessException;
18: import org.springframework.http.HttpHeaders;
19: import org.springframework.http.HttpStatus;
20: import org.springframework.http.MediaType;
21: import org.springframework.http.ResponseEntity;
22: import org.springframework.http.converter.HttpMessageNotReadableException;
23: import org.springframework.security.authentication.BadCredentialsException;
24: import org.springframework.security.core.Authentication;
25: import org.springframework.security.core.context.SecurityContextHolder;
26: import org.springframework.web.bind.MethodArgumentNotValidException;
27: import org.springframework.web.bind.annotation.ExceptionHandler;
28: import org.springframework.web.context.request.async.AsyncRequestTimeoutException;
29: import org.springframework.web.context.request.async.DeferredResult;
30: import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;
31: import org.thingsboard.ai.common.data.usage.ApiUsageInfo;
32: import com.sconnect.common.util.DonAsynchron;
33: import com.sconnect.common.util.JacksonUtil;
34: import com.sconnect.common.util.ScBiFunction;
35: import com.sconnect.server.cluster.ScClusterService;
36: import com.sconnect.server.common.data.ContactBased;
37: import com.sconnect.server.common.data.Customer;
38: import com.sconnect.server.common.data.CustomerInfo;
39: import com.sconnect.server.common.data.Dashboard;
40: import com.sconnect.server.common.data.DashboardInfo;
41: import com.sconnect.server.common.data.Device;
42: import com.sconnect.server.common.data.DeviceInfo;
43: import com.sconnect.server.common.data.DeviceProfile;
44: import com.sconnect.server.common.data.EntityType;
45: import com.sconnect.server.common.data.EntityView;
46: import com.sconnect.server.common.data.EntityViewInfo;
47: import com.sconnect.server.common.data.GroupEntity;
48: import com.sconnect.server.common.data.HasName;
49: import com.sconnect.server.common.data.HomeDashboardInfo;
50: import com.sconnect.server.common.data.OtaPackage;
51: import com.sconnect.server.common.data.OtaPackageInfo;
52: import com.sconnect.server.common.data.StringUtils;
53: import com.sconnect.server.common.data.ScResource;
54: import com.sconnect.server.common.data.ScResourceInfo;
55: import com.sconnect.server.common.data.Tenant;
56: import com.sconnect.server.common.data.TenantEntity;
57: import com.sconnect.server.common.data.TenantInfo;
58: import com.sconnect.server.common.data.TenantProfile;
59: import com.sconnect.server.common.data.User;
60: import com.sconnect.server.common.data.UserInfo;
61: import com.sconnect.server.common.data.agent.Agent;
62: import com.sconnect.server.common.data.agent.AgentAppEvent;
63: import com.sconnect.server.common.data.agent.AgentAppProfile;
64: import com.sconnect.server.common.data.agent.AgentAppProfileInfo;
65: import com.sconnect.server.common.data.agent.AgentAppUnit;
66: import com.sconnect.server.common.data.agent.AgentBulkAction;
67: import com.sconnect.server.common.data.agent.AgentProfile;
68: import com.sconnect.server.common.data.agent.AgentProfileInfo;
69: import com.sconnect.server.common.data.agent.AgentApplication;
70: import com.sconnect.server.common.data.ai.AiModel;
71: import com.sconnect.server.common.data.alarm.Alarm;
72: import com.sconnect.server.common.data.alarm.AlarmComment;
73: import com.sconnect.server.common.data.alarm.AlarmInfo;
74: import com.sconnect.server.common.data.asset.Asset;
75: import com.sconnect.server.common.data.asset.AssetInfo;
76: import com.sconnect.server.common.data.asset.AssetProfile;
77: import com.sconnect.server.common.data.audit.ActionType;
78: import com.sconnect.server.common.data.blob.BlobEntity;
79: import com.sconnect.server.common.data.blob.BlobEntityWithCustomerInfo;
80: import com.sconnect.server.common.data.cf.CalculatedField;
81: import com.sconnect.server.common.data.cf.configuration.CalculatedFieldConfiguration;
82: import com.sconnect.server.common.data.converter.Converter;
83: import com.sconnect.server.common.data.domain.Domain;
84: import com.sconnect.server.common.data.edge.Edge;
85: import com.sconnect.server.common.data.edge.EdgeInfo;
86: import com.sconnect.server.common.data.exception.EntityVersionMismatchException;
87: import com.sconnect.server.common.data.exception.SconnectErrorCode;
88: import com.sconnect.server.common.data.exception.SconnectException;
89: import com.sconnect.server.common.data.group.EntityGroup;
90: import com.sconnect.server.common.data.group.EntityGroupInfo;
91: import com.sconnect.server.common.data.id.AgentApplicationId;
92: import com.sconnect.server.common.data.id.AgentAppEventId;
93: import com.sconnect.server.common.data.id.AgentAppProfileId;
94: import com.sconnect.server.common.data.id.AgentAppUnitId;
95: import com.sconnect.server.common.data.id.AgentBulkActionId;
96: import com.sconnect.server.common.data.id.AgentProfileId;
97: import com.sconnect.server.common.data.id.AgentId;
98: import com.sconnect.server.common.data.id.AiModelId;
99: import com.sconnect.server.common.data.id.AlarmCommentId;
100: import com.sconnect.server.common.data.id.AlarmId;
101: import com.sconnect.server.common.data.id.ApiKeyId;
102: import com.sconnect.server.common.data.id.AssetId;
103: import com.sconnect.server.common.data.id.AssetProfileId;
104: import com.sconnect.server.common.data.id.BlobEntityId;
105: import com.sconnect.server.common.data.id.CalculatedFieldId;
106: import com.sconnect.server.common.data.id.ConverterId;
107: import com.sconnect.server.common.data.id.CustomMenuId;
108: import com.sconnect.server.common.data.id.CustomerId;
109: import com.sconnect.server.common.data.id.DashboardId;
110: import com.sconnect.server.common.data.id.DeviceId;
111: import com.sconnect.server.common.data.id.DeviceProfileId;
112: import com.sconnect.server.common.data.id.DomainId;
113: import com.sconnect.server.common.data.id.EdgeId;
114: import com.sconnect.server.common.data.id.EntityGroupId;
115: import com.sconnect.server.common.data.id.EntityId;
116: import com.sconnect.server.common.data.id.EntityIdFactory;
117: import com.sconnect.server.common.data.id.EntityViewId;
118: import com.sconnect.server.common.data.id.GroupPermissionId;
119: import com.sconnect.server.common.data.id.HasId;
120: import com.sconnect.server.common.data.id.IntegrationId;
121: import com.sconnect.server.common.data.id.JobId;
122: import com.sconnect.server.common.data.id.MobileAppBundleId;
123: import com.sconnect.server.common.data.id.MobileAppId;
124: import com.sconnect.server.common.data.id.NotificationTargetId;
125: import com.sconnect.server.common.data.id.OAuth2ClientId;
126: import com.sconnect.server.common.data.id.OtaPackageId;
127: import com.sconnect.server.common.data.id.QueueId;
128: import com.sconnect.server.common.data.id.ReportId;
129: import com.sconnect.server.common.data.id.ReportTemplateId;
130: import com.sconnect.server.common.data.id.RoleId;
131: import com.sconnect.server.common.data.id.RpcId;
132: import com.sconnect.server.common.data.id.RuleChainId;
133: import com.sconnect.server.common.data.id.RuleNodeId;
134: import com.sconnect.server.common.data.id.SchedulerEventId;
135: import com.sconnect.server.common.data.id.SecretId;
136: import com.sconnect.server.common.data.id.ScResourceId;
137: import com.sconnect.server.common.data.id.TenantId;
138: import com.sconnect.server.common.data.id.TenantProfileId;
139: import com.sconnect.server.common.data.id.UUIDBased;
140: import com.sconnect.server.common.data.id.UserId;
141: import com.sconnect.server.common.data.id.WidgetTypeId;
142: import com.sconnect.server.common.data.id.WidgetsBundleId;
143: import com.sconnect.server.common.data.integration.Integration;
144: import com.sconnect.server.common.data.job.Job;
145: import com.sconnect.server.common.data.menu.CustomMenu;
146: import com.sconnect.server.common.data.menu.CustomMenuInfo;
147: import com.sconnect.server.common.data.mobile.app.MobileApp;
148: import com.sconnect.server.common.data.mobile.bundle.MobileAppBundle;
149: import com.sconnect.server.common.data.notification.targets.NotificationTarget;
150: import com.sconnect.server.common.data.oauth2.OAuth2Client;
151: import com.sconnect.server.common.data.page.PageData;
152: import com.sconnect.server.common.data.page.PageLink;
153: import com.sconnect.server.common.data.page.SortOrder;
154: import com.sconnect.server.common.data.page.TimePageLink;
155: import com.sconnect.server.common.data.pat.ApiKey;
156: import com.sconnect.server.common.data.permission.GroupPermission;
157: import com.sconnect.server.common.data.permission.GroupPermissionInfo;
158: import com.sconnect.server.common.data.permission.MergedUserPermissions;
159: import com.sconnect.server.common.data.permission.Operation;
160: import com.sconnect.server.common.data.permission.Resource;
161: import com.sconnect.server.common.data.plugin.ComponentDescriptor;
162: import com.sconnect.server.common.data.plugin.ComponentType;
163: import com.sconnect.server.common.data.query.EntityDataSortOrder;
164: import com.sconnect.server.common.data.query.EntityKey;
165: import com.sconnect.server.common.data.queue.Queue;
166: import com.sconnect.server.common.data.report.Report;
167: import com.sconnect.server.common.data.report.ReportTemplate;
168: import com.sconnect.server.common.data.report.ReportTemplateInfo;
169: import com.sconnect.server.common.data.role.Role;
170: import com.sconnect.server.common.data.role.RoleType;
171: import com.sconnect.server.common.data.rpc.Rpc;
172: import com.sconnect.server.common.data.rule.RuleChain;
173: import com.sconnect.server.common.data.rule.RuleChainType;
174: import com.sconnect.server.common.data.rule.RuleNode;
175: import com.sconnect.server.common.data.scheduler.SchedulerEvent;
176: import com.sconnect.server.common.data.scheduler.SchedulerEventWithCustomerInfo;
177: import com.sconnect.server.common.data.secret.SecretInfo;
178: import com.sconnect.server.common.data.security.Authority;
179: import com.sconnect.server.common.data.security.UserCredentials;
180: import com.sconnect.server.common.data.util.ThrowingBiFunction;
181: import com.sconnect.server.common.data.widget.WidgetTypeDetails;
182: import com.sconnect.server.common.data.widget.WidgetTypeInfo;
183: import com.sconnect.server.common.data.widget.WidgetsBundle;
184: import com.sconnect.server.dao.agent.AgentAppEventService;
185: import com.sconnect.server.dao.agent.AgentAppProfileService;
186: import com.sconnect.server.dao.agent.AgentAppUnitService;
187: import com.sconnect.server.dao.agent.AgentApplicationService;
188: import com.sconnect.server.dao.agent.AgentBulkActionService;
189: import com.sconnect.server.dao.agent.AgentProfileService;
190: import com.sconnect.server.dao.agent.AgentService;
191: import com.sconnect.server.dao.ai.AiModelService;
192: import com.sconnect.server.dao.alarm.AlarmCommentService;
193: import com.sconnect.server.dao.asset.AssetProfileService;
194: import com.sconnect.server.dao.asset.AssetService;
195: import com.sconnect.server.dao.attributes.AttributesService;
196: import com.sconnect.server.dao.audit.AuditLogService;
197: import com.sconnect.server.dao.blob.BlobEntityService;
198: import com.sconnect.server.dao.cf.CalculatedFieldService;
199: import com.sconnect.server.dao.converter.ConverterService;
200: import com.sconnect.server.dao.customer.CustomerService;
201: import com.sconnect.server.dao.dashboard.DashboardService;
202: import com.sconnect.server.dao.device.ClaimDevicesService;
203: import com.sconnect.server.dao.device.DeviceCredentialsService;
204: import com.sconnect.server.dao.device.DeviceProfileService;
205: import com.sconnect.server.dao.device.DeviceService;
206: import com.sconnect.server.dao.domain.DomainService;
207: import com.sconnect.server.dao.edge.EdgeService;
208: import com.sconnect.server.dao.entity.EntityService;
209: import com.sconnect.server.dao.entityview.EntityViewService;
210: import com.sconnect.server.dao.exception.IncorrectParameterException;
211: import com.sconnect.server.dao.group.EntityGroupService;
212: import com.sconnect.server.dao.grouppermission.GroupPermissionService;
213: import com.sconnect.server.dao.integration.IntegrationService;
214: import com.sconnect.server.dao.job.JobService;
215: import com.sconnect.server.dao.menu.CustomMenuService;
216: import com.sconnect.server.dao.mobile.MobileAppBundleService;
217: import com.sconnect.server.dao.mobile.MobileAppService;
218: import com.sconnect.server.dao.model.ModelConstants;
219: import com.sconnect.server.dao.notification.NotificationTargetService;
220: import com.sconnect.server.dao.oauth2.OAuth2ClientService;
221: import com.sconnect.server.dao.oauth2.OAuth2ConfigTemplateService;
222: import com.sconnect.server.dao.ota.DeviceGroupOtaPackageService;
223: import com.sconnect.server.dao.ota.OtaPackageService;
224: import com.sconnect.server.dao.ota.OtaPackageStateService;
225: import com.sconnect.server.dao.pat.ApiKeyService;
226: import com.sconnect.server.dao.queue.QueueService;
227: import com.sconnect.server.dao.relation.RelationService;
228: import com.sconnect.server.dao.report.ReportService;
229: import com.sconnect.server.dao.report.ReportTemplateService;
230: import com.sconnect.server.dao.resource.ResourceService;
231: import com.sconnect.server.dao.role.RoleService;
232: import com.sconnect.server.dao.rpc.RpcService;
233: import com.sconnect.server.dao.rule.RuleChainService;
234: import com.sconnect.server.dao.scheduler.SchedulerEventService;
235: import com.sconnect.server.dao.secret.SecretService;
236: import com.sconnect.server.dao.service.ConstraintValidator;
237: import com.sconnect.server.dao.service.Validator;
238: import com.sconnect.server.dao.tenant.ScTenantProfileCache;
239: import com.sconnect.server.dao.tenant.TenantProfileService;
240: import com.sconnect.server.dao.tenant.TenantService;
241: import com.sconnect.server.dao.user.UserService;
242: import com.sconnect.server.dao.widget.WidgetTypeService;
243: import com.sconnect.server.dao.widget.WidgetsBundleService;
244: import com.sconnect.server.dao.wl.WhiteLabelingService;
245: import com.sconnect.server.exception.DataValidationException;
246: import com.sconnect.server.exception.EntitiesLimitExceededException;
247: import com.sconnect.server.exception.SconnectErrorResponseHandler;
248: import com.sconnect.server.queue.discovery.PartitionService;
249: import com.sconnect.server.queue.discovery.ScServiceInfoProvider;
250: import com.sconnect.server.queue.provider.ScQueueProducerProvider;
251: import com.sconnect.server.queue.util.ScCoreComponent;
252: import com.sconnect.server.service.action.EntityActionService;
253: import com.sconnect.server.service.entitiy.ScLogEntityActionService;
254: import com.sconnect.server.service.agent.bulk.AgentBulkActionProcessingService;
255: import com.sconnect.server.service.entitiy.ai.ScAiModelService;
256: import com.sconnect.server.service.entitiy.ota.group.ScDeviceGroupOtaPackageService;
257: import com.sconnect.server.service.entitiy.user.ScUserSettingsService;
258: import com.sconnect.server.service.profile.ScAssetProfileCache;
259: import com.sconnect.server.service.profile.ScDeviceProfileCache;
260: import com.sconnect.server.service.query.EntityQueryService;
261: import com.sconnect.server.service.scheduler.SchedulerService;
262: import com.sconnect.server.service.ai.ScAiService;
263: import com.sconnect.server.service.component.ComponentDiscoveryService;
264: import com.sconnect.server.service.security.model.SecurityUser;
265: import com.sconnect.server.service.security.permission.AccessControlService;
266: import com.sconnect.server.service.security.permission.OwnersCacheService;
267: import com.sconnect.server.service.security.permission.UserPermissionsService;
268: import com.sconnect.server.service.state.DeviceStateService;
269: import com.sconnect.server.service.sync.ie.exporting.ExportableEntitiesService;
270: import com.sconnect.server.service.sync.versioncontrol.EntitiesVersionControlService;
271: import com.sconnect.server.service.telemetry.AlarmSubscriptionService;
272: import com.sconnect.server.service.telemetry.TelemetrySubscriptionService;
273: 
274: import java.io.IOException;
275: import java.net.URI;
276: import java.nio.charset.StandardCharsets;
277: import java.util.ArrayList;
278: import java.util.Arrays;
279: import java.util.Collections;
280: import java.util.Comparator;
281: import java.util.List;
282: import java.util.Objects;
283: import java.util.Optional;
284: import java.util.Set;
285: import java.util.UUID;
286: import java.util.concurrent.ExecutionException;
287: import java.util.function.BiConsumer;
288: import java.util.function.BiFunction;
289: import java.util.function.Function;
290: import java.util.function.Predicate;
291: import java.util.stream.Collectors;
292: import java.util.zip.GZIPOutputStream;
293: 
294: import static org.thingsboard.ai.common.data.usage.Resource.AI_CREDITS;
295: import static com.sconnect.server.common.data.StringUtils.isNotEmpty;
296: import static com.sconnect.server.common.data.query.EntityKeyType.ENTITY_FIELD;
297: import static com.sconnect.server.controller.ControllerConstants.DEFAULT_DASHBOARD;
298: import static com.sconnect.server.controller.ControllerConstants.HOME_DASHBOARD;
299: import static com.sconnect.server.controller.UserController.YOU_DON_T_HAVE_PERMISSION_TO_PERFORM_THIS_OPERATION;
300: import static com.sconnect.server.dao.service.Validator.validateId;
301: 
302: @ScCoreComponent
303: public abstract class BaseController {
304: 
305:     protected static final String HOME_DASHBOARD_ID = "homeDashboardId";
306:     protected static final String HOME_DASHBOARD_HIDE_TOOLBAR = "homeDashboardHideToolbar";
307: 
308:     protected final Logger log = org.slf4j.LoggerFactory.getLogger(getClass());
309: 
310:     /*Swagger UI description*/
311: 
312:     @Autowired
313:     private SconnectErrorResponseHandler errorResponseHandler;
314: 
315:     @Autowired
316:     protected AccessControlService accessControlService;
317: 
318:     @Autowired
319:     protected TenantService tenantService;
320: 
321:     @Autowired
322:     protected TenantProfileService tenantProfileService;
323: 
324:     @Autowired
325:     protected CustomerService customerService;
326: 
327:     @Autowired
328:     protected UserService userService;
329: 
330:     @Autowired
331:     protected WhiteLabelingService whiteLabelingService;
332: 
333:     @Autowired
334:     protected ScUserSettingsService userSettingsService;
335: 
336:     @Autowired
337:     protected DeviceService deviceService;
338: 
339:     @Autowired
340:     protected DeviceProfileService deviceProfileService;
341: 
342:     @Autowired
343:     protected AssetService assetService;
344: 
345:     @Autowired
346:     protected AssetProfileService assetProfileService;
347: 
348:     @Autowired
349:     protected IntegrationService integrationService;
350: 
351:     @Autowired
352:     protected ConverterService converterService;
353: 
354:     @Autowired
355:     protected AlarmSubscriptionService alarmService;
356: 
357:     @Autowired
358:     protected AlarmCommentService alarmCommentService;
359: 
360:     @Autowired
361:     protected DeviceCredentialsService deviceCredentialsService;
362: 
363:     @Autowired
364:     protected WidgetsBundleService widgetsBundleService;
365: 
366:     @Autowired
367:     protected WidgetTypeService widgetTypeService;
368: 
369:     @Autowired
370:     protected DashboardService dashboardService;
371: 
372:     @Autowired
373:     protected OAuth2ClientService oAuth2ClientService;
374: 
375:     @Autowired
376:     protected DomainService domainService;
377: 
378:     @Autowired
379:     protected MobileAppService mobileAppService;
380: 
381:     @Autowired
382:     protected MobileAppBundleService mobileAppBundleService;
383: 
384:     @Autowired
385:     protected OAuth2ConfigTemplateService oAuth2ConfigTemplateService;
386: 
387:     @Autowired
388:     protected ComponentDiscoveryService componentDescriptorService;
389: 
390:     @Autowired
391:     protected RuleChainService ruleChainService;
392: 
393:     @Autowired
394:     protected ScClusterService scClusterService;
395: 
396:     @Autowired
397:     protected ScAiService aiService;
398: 
399:     @Autowired
400:     protected RelationService relationService;
401: 
402:     @Autowired
403:     protected EntityGroupService entityGroupService;
404: 
405:     @Autowired
406:     protected OwnersCacheService ownersCacheService;
407: 
408:     @Autowired
409:     protected SchedulerEventService schedulerEventService;
410: 
411:     @Autowired
412:     protected BlobEntityService blobEntityService;
413: 
414:     @Autowired
415:     protected ReportTemplateService reportTemplateService;
416: 
417:     @Autowired
418:     protected ReportService reportService;
419: 
420:     @Autowired
421:     protected AuditLogService auditLogService;
422: 
423:     @Autowired
424:     protected DeviceStateService deviceStateService;
425: 
426:     @Autowired
427:     protected SchedulerService schedulerService;
428: 
429:     @Autowired
430:     protected EntityViewService entityViewService;
431: 
432:     @Autowired
433:     protected RoleService roleService;
434: 
435:     @Autowired
436:     protected GroupPermissionService groupPermissionService;
437: 
438:     @Autowired
439:     protected TelemetrySubscriptionService tsSubService;
440: 
441:     @Autowired
442:     protected AttributesService attributesService;
443: 
444:     @Autowired
445:     protected UserPermissionsService userPermissionsService;
446: 
447:     @Autowired
448:     protected ClaimDevicesService claimDevicesService;
449: 
450:     @Autowired
451:     protected PartitionService partitionService;
452: 
453:     @Autowired
454:     protected ScServiceInfoProvider serviceInfoProvider;
455: 
456:     @Autowired
457:     protected ResourceService resourceService;
458: 
459:     @Autowired
460:     protected OtaPackageService otaPackageService;
461: 
462:     @Autowired
463:     protected OtaPackageStateService otaPackageStateService;
464: 
465:     @Autowired
466:     protected DeviceGroupOtaPackageService deviceGroupOtaPackageService;
467: 
468:     @Autowired
469:     protected ScDeviceGroupOtaPackageService scDeviceGroupOtaPackageService;
470: 
471:     @Autowired
472:     protected RpcService rpcService;
473: 
474:     @Autowired
475:     protected ScQueueProducerProvider producerProvider;
476: 
477:     @Autowired
478:     protected EntityQueryService entityQueryService;
479: 
480:     @Autowired
481:     protected EntityService entityService;
482: 
483:     @Autowired
484:     protected ScTenantProfileCache tenantProfileCache;
485: 
486:     @Autowired
487:     protected ScDeviceProfileCache deviceProfileCache;
488: 
489:     @Autowired
490:     protected ScAssetProfileCache assetProfileCache;
491: 
492:     @Autowired(required = false)
493:     protected EdgeService edgeService;
494: 
495:     @Autowired
496:     protected ScLogEntityActionService logEntityActionService;
497: 
498:     @Autowired
499:     protected EntityActionService entityActionService;
500: 
501:     @Autowired
502:     protected QueueService queueService;
503: 
504:     @Autowired
505:     protected EntitiesVersionControlService vcService;
506: 
507:     @Autowired
508:     protected ExportableEntitiesService entitiesService;
509: 
510:     @Autowired
511:     protected CustomMenuService customMenuService;
512: 
513:     @Autowired
514:     protected NotificationTargetService notificationTargetService;
515: 
516:     @Autowired
517:     protected JobService jobService;
518: 
519:     @Autowired
520:     protected CalculatedFieldService calculatedFieldService;
521: 
522:     @Autowired
523:     protected SecretService secretService;
524: 
525:     @Autowired
526:     protected AiModelService aiModelService;
527: 
528:     @Autowired
529:     protected ScAiModelService scAiModelService;
530: 
531:     @Autowired
532:     protected ApiKeyService apiKeyService;
533: 
534:     @Autowired
535:     protected AgentService agentService;
536: 
537:     @Autowired
538:     protected AgentApplicationService agentAppService;
539: 
540:     @Autowired
541:     protected AgentAppProfileService agentAppProfileService;
542: 
543:     @Autowired
544:     protected AgentProfileService agentProfileService;
545: 
546:     @Autowired
547:     protected AgentBulkActionProcessingService agentBulkActionProcessingService;
548: 
549:     @Autowired
550:     protected AgentAppUnitService agentAppUnitService;
551: 
552:     @Autowired
553:     protected AgentAppEventService agentAppEventService;
554: 
555:     @Autowired
556:     protected AgentBulkActionService agentBulkActionService;
557: 
558:     @Value("${server.log_controller_error_stack_trace}")
559:     @Getter
560:     private boolean logControllerErrorStackTrace;
561: 
562:     @Value("${edges.enabled}")
563:     @Getter
564:     protected boolean edgesEnabled;
565: 
566:     @ExceptionHandler(Exception.class)
567:     public void handleControllerException(Exception e, HttpServletResponse response) {
568:         SconnectException sconnectException = handleException(e);
569:         if (sconnectException.getErrorCode() == SconnectErrorCode.GENERAL && sconnectException.getCause() instanceof Exception
570:             && StringUtils.equals(sconnectException.getCause().getMessage(), sconnectException.getMessage())) {
571:             e = (Exception) sconnectException.getCause();
572:         } else {
573:             e = sconnectException;
574:         }
575:         errorResponseHandler.handle(e, response);
576:     }
577: 
578:     @ExceptionHandler(SconnectException.class)
579:     public void handleSconnectException(SconnectException ex, HttpServletResponse response) {
580:         errorResponseHandler.handle(ex, response);
581:     }
582: 
583:     /**
584:      * @deprecated Exceptions that are not of {@link SconnectException} type
585:      * are now caught and mapped to {@link SconnectException} by
586:      * {@link ExceptionHandler} {@link BaseController#handleControllerException(Exception, HttpServletResponse)}
587:      * which basically acts like the following boilerplate:
588:      * {@code
589:      *  try {
590:      *      someExceptionThrowingMethod();
591:      *  } catch (Exception e) {
592:      *      throw handleException(e);
593:      *  }
594:      * }
595:      * */
596:     @Deprecated
597:     SconnectException handleException(Exception exception) {
598:         return handleException(exception, true);
599:     }
600: 
601:     private SconnectException handleException(Throwable exception, boolean logException) {
602:         if (logException && logControllerErrorStackTrace) {
603:             try {
604:                 SecurityUser user = getCurrentUser();
605:                 log.error("[{}][{}] Error", user.getTenantId(), user.getId(), exception);
606:             } catch (Exception e) {
607:                 log.error("Error", exception);
608:             }
609:         }
610: 
611:         Throwable cause = exception.getCause();
612:         if (exception instanceof ExecutionException) {
613:             exception = cause;
614:         }
615:         if (exception instanceof SconnectException) {
616:             return (SconnectException) exception;
617:         } else if (exception instanceof HttpMessageNotReadableException || cause instanceof HttpMessageNotReadableException) {
618:             return new SconnectException("Invalid request body", SconnectErrorCode.BAD_REQUEST_PARAMS);
619:         } else if (exception instanceof EntitiesLimitExceededException) {
620:             return new SconnectException(exception, SconnectErrorCode.ENTITIES_LIMIT_EXCEEDED);
621:         } else if (exception instanceof IllegalArgumentException || exception instanceof IncorrectParameterException
622:                    || exception instanceof DataValidationException || cause instanceof IncorrectParameterException) {
623:             return new SconnectException(exception.getMessage(), SconnectErrorCode.BAD_REQUEST_PARAMS);
624:         } else if (exception instanceof MessagingException) {
625:             return new SconnectException("Unable to send mail", SconnectErrorCode.GENERAL);
626:         } else if (exception instanceof AsyncRequestTimeoutException) {
627:             return new SconnectException("Request timeout", SconnectErrorCode.GENERAL);
628:         } else if (exception instanceof DataAccessException) {
629:             return new SconnectException(exception, SconnectErrorCode.DATABASE);
630:         } else if (exception instanceof EntityVersionMismatchException) {
631:             return new SconnectException(exception.getMessage(), exception, SconnectErrorCode.VERSION_CONFLICT);
632:         } else if (exception instanceof MethodArgumentTypeMismatchException) {
633:             return new SconnectException(exception.getMessage(), exception, SconnectErrorCode.BAD_REQUEST_PARAMS);
634:         }
635:         return new SconnectException(exception.getMessage(), exception, SconnectErrorCode.GENERAL);
636:     }
637: 
638:     /**
639:      * Handles validation error for controller method arguments annotated with @{@link jakarta.validation.Valid}
640:      * */
641:     @ExceptionHandler(MethodArgumentNotValidException.class)
642:     public void handleValidationError(MethodArgumentNotValidException validationError, HttpServletResponse response) {
643:         List<ConstraintViolation<Object>> constraintsViolations = validationError.getFieldErrors().stream()
644:                 .map(fieldError -> {
645:                     try {
646:                         return (ConstraintViolation<Object>) fieldError.unwrap(ConstraintViolation.class);
647:                     } catch (Exception e) {
648:                         log.warn("FieldError source is not of type ConstraintViolation");
649:                         return null; // should not happen
650:                     }
651:                 })
652:                 .filter(Objects::nonNull)
653:                 .collect(Collectors.toList());
654:         String errorMessage = "Validation error: " + ConstraintValidator.getErrorMessage(constraintsViolations);
655:         SconnectException sconnectException = new SconnectException(errorMessage, SconnectErrorCode.BAD_REQUEST_PARAMS);
656:         handleControllerException(sconnectException, response);
657:     }
658: 
659:     <T> T checkNotNull(T reference) throws SconnectException {
660:         return checkNotNull(reference, "Requested item wasn't found!");
661:     }
662: 
663:     <T> T checkNotNull(T reference, String notFoundMessage) throws SconnectException {
664:         if (reference == null) {
665:             throw new SconnectException(notFoundMessage, SconnectErrorCode.ITEM_NOT_FOUND);
666:         }
667:         return reference;
668:     }
669: 
670:     <T> T checkNotNull(Optional<T> reference) throws SconnectException {
671:         return checkNotNull(reference, "Requested item wasn't found!");
672:     }
673: 
674:     <T> T checkNotNull(Optional<T> reference, String notFoundMessage) throws SconnectException {
675:         if (reference.isPresent()) {
676:             return reference.get();
677:         } else {
678:             throw new SconnectException(notFoundMessage, SconnectErrorCode.ITEM_NOT_FOUND);
679:         }
680:     }
681: 
682:     static void checkParameter(String name, String param) throws SconnectException {
683:         if (StringUtils.isBlank(param)) {
684:             throw new SconnectException("Parameter '" + name + "' can't be empty!", SconnectErrorCode.BAD_REQUEST_PARAMS);
685:         }
686:     }
687: 
688:     void checkArrayParameter(String name, String[] params) throws SconnectException {
689:         if (params == null || params.length == 0) {
690:             throw new SconnectException("Parameter '" + name + "' can't be empty!", SconnectErrorCode.BAD_REQUEST_PARAMS);
691:         } else {
692:             for (String param : params) {
693:                 checkParameter(name, param);
694:             }
695:         }
696:     }
697: 
698:     protected <T> T checkEnumParameter(String name, String param, Function<String, T> valueOf) throws SconnectException {
699:         try {
700:             return valueOf.apply(param.toUpperCase());
701:         } catch (IllegalArgumentException e) {
702:             throw new SconnectException(name + " \"" + param + "\" is not supported!", SconnectErrorCode.BAD_REQUEST_PARAMS);
703:         }
704:     }
705: 
706:     RoleType checkStrRoleType(String name, String strGroupType) throws SconnectException {
707:         checkParameter(name, strGroupType);
708:         RoleType groupType;
709:         try {
710:             groupType = RoleType.valueOf(strGroupType);
711:         } catch (IllegalArgumentException e) {
712:             throw new SconnectException("Unsupported role type '" + strGroupType + "'! Only 'GENERIC' or 'GROUP' types are allowed.", SconnectErrorCode.BAD_REQUEST_PARAMS);
713:         }
714:         return groupType;
715:     }
716: 
717:     EntityType checkStrEntityGroupType(String name, String strGroupType) throws SconnectException {
718:         checkParameter(name, strGroupType);
719:         EntityType groupType;
720:         try {
721:             groupType = EntityType.valueOf(strGroupType);
722:         } catch (IllegalArgumentException e) {
723:             throw new SconnectException("Unsupported entityGroup type '" + strGroupType + "'! Only 'CUSTOMER', 'ASSET', 'DEVICE', 'USER', 'ENTITY_VIEW', 'DASHBOARD', 'EDGE' or 'AGENT' types are allowed.", SconnectErrorCode.BAD_REQUEST_PARAMS);
724:         }
725:         return checkEntityGroupType(groupType);
726:     }
727: 
728:     void checkEntityGroupType(EntityType expected, EntityType actual) throws SconnectException {
729:         if (expected == null) {
730:             throw new RuntimeException("Expected Entitytype is not specified!");
731:         }
732:         if (actual == null) {
733:             throw new SconnectException("EntityGroup type is required!", SconnectErrorCode.BAD_REQUEST_PARAMS);
734:         }
735:         if (!expected.equals(actual)) {
736:             throw new SconnectException("Expected entity group with type '" + expected + "' but received '" + actual + "'!", SconnectErrorCode.BAD_REQUEST_PARAMS);
737:         }
738:     }
739: 
740: 
741:     EntityType checkEntityGroupType(EntityType groupType) throws SconnectException {
742:         if (groupType == null) {
743:             throw new SconnectException("EntityGroup type is required!", SconnectErrorCode.BAD_REQUEST_PARAMS);
744:         }
745:         if (groupType != EntityType.CUSTOMER && groupType != EntityType.ASSET
746:             && groupType != EntityType.DEVICE && groupType != EntityType.USER
747:             && groupType != EntityType.ENTITY_VIEW && groupType != EntityType.EDGE
748:             && groupType != EntityType.DASHBOARD
749:             && groupType != EntityType.AGENT) {
750:             throw new SconnectException("Unsupported entityGroup type '" + groupType + "'! Only 'CUSTOMER', 'ASSET', 'DEVICE', 'USER', 'ENTITY_VIEW', 'DASHBOARD', 'EDGE' or 'AGENT' types are allowed.", SconnectErrorCode.BAD_REQUEST_PARAMS);
751:         }
752:         return groupType;
753:     }
754: 
755:     EntityType checkSharableEntityGroupType(EntityType groupType) throws SconnectException {
756:         if (groupType == null) {
757:             throw new SconnectException("EntityGroup type is required!", SconnectErrorCode.BAD_REQUEST_PARAMS);
758:         }
759:         if (!Arrays.stream(EntityGroup.sharableGroupTypes).anyMatch(type -> type.equals(groupType))) {
760:             throw new SconnectException("Invalid entityGroup type '" + groupType + "'! Only entity groups of types 'CUSTOMER', 'ASSET', 'DEVICE', 'ENTITY_VIEW' or 'DASHBOARD' can be shared.", SconnectErrorCode.BAD_REQUEST_PARAMS);
761:         }
762:         return groupType;
763:     }
764: 
765:     UUID toUUID(String id) throws SconnectException {
766:         try {
767:             return UUID.fromString(id);
768:         } catch (IllegalArgumentException e) {
769:             throw handleException(e, false);
770:         }
771:     }
772: 
773:     PageLink createPageLink(int pageSize, int page, String textSearch, String sortProperty, String sortOrder) throws SconnectException {
774:         if (StringUtils.isNotEmpty(sortProperty)) {
775:             if (!Validator.isValidProperty(sortProperty)) {
776:                 throw new IllegalArgumentException("Invalid sort property");
777:             }
778:             SortOrder.Direction direction = SortOrder.Direction.ASC;
779:             if (StringUtils.isNotEmpty(sortOrder)) {
780:                 try {
781:                     direction = SortOrder.Direction.valueOf(sortOrder.toUpperCase());
782:                 } catch (IllegalArgumentException e) {
783:                     throw new SconnectException("Unsupported sort order '" + sortOrder + "'! Only 'ASC' or 'DESC' types are allowed.", SconnectErrorCode.BAD_REQUEST_PARAMS);
784:                 }
785:             }
786:             SortOrder sort = new SortOrder(sortProperty, direction);
787:             return new PageLink(pageSize, page, textSearch, sort);
788:         } else {
789:             return new PageLink(pageSize, page, textSearch);
790:         }
791:     }
792: 
793:     TimePageLink createTimePageLink(int pageSize, int page, String textSearch,
794:                                     String sortProperty, String sortOrder, Long startTime, Long endTime) throws SconnectException {
795:         PageLink pageLink = this.createPageLink(pageSize, page, textSearch, sortProperty, sortOrder);
796:         return new TimePageLink(pageLink, startTime, endTime);
797:     }
798: 
799:     protected SecurityUser getCurrentUser() throws SconnectException {
800:         Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
801:         if (authentication != null && authentication.getPrincipal() instanceof SecurityUser) {
802:             return (SecurityUser) authentication.getPrincipal();
803:         } else {
804:             throw new SconnectException("You aren't authorized to perform this operation!", SconnectErrorCode.AUTHENTICATION);
805:         }
806:     }
807: 
808:     Tenant checkTenantId(TenantId tenantId, Operation operation) throws SconnectException {
809:         return checkEntityId(tenantId, (t, i) -> tenantService.findTenantById(tenantId), operation);
810:     }
811: 
812:     TenantInfo checkTenantInfoId(TenantId tenantId, Operation operation) throws SconnectException {
813:         return checkEntityId(tenantId, (t, i) -> tenantService.findTenantInfoById(tenantId), operation);
814:     }
815: 
816:     TenantProfile checkTenantProfileId(TenantProfileId tenantProfileId, Operation operation) throws SconnectException {
817:         try {
818:             validateId(tenantProfileId, id -> "Incorrect tenantProfileId " + id);
819:             TenantProfile tenantProfile = tenantProfileService.findTenantProfileById(getTenantId(), tenantProfileId);
820:             checkNotNull(tenantProfile, "Tenant profile with id [" + tenantProfileId + "] is not found");
821:             accessControlService.checkPermission(getCurrentUser(), Resource.TENANT_PROFILE, operation);
822:             return tenantProfile;
823:         } catch (Exception e) {
824:             throw handleException(e, false);
825:         }
826:     }
827: 
828:     protected TenantId getTenantId() throws SconnectException {
829:         return getCurrentUser().getTenantId();
830:     }
831: 
832:     Customer checkCustomerId(CustomerId customerId, Operation operation) throws SconnectException {
833:         return checkEntityId(customerId, customerService::findCustomerById, operation);
834:     }
835: 
836:     CustomerInfo checkCustomerInfoId(CustomerId customerId, Operation operation) throws SconnectException {
837:         return checkEntityId(customerId, customerService::findCustomerInfoById, operation);
838:     }
839: 
840:     CustomMenu checkCustomMenuId(CustomMenuId customMenuId, Operation operation) throws SconnectException {
841:         SecurityUser currentUser = getCurrentUser();
842:         CustomMenu customMenu = customMenuService.findCustomMenuById(currentUser.getTenantId(), customMenuId);
843:         checkNotNull(customMenu, "Custom menu not found");
844:         accessControlService.checkCustomMenuPermission(currentUser, operation, customMenu);
845:         return customMenu;
846:     }
847: 
848:     CustomMenuInfo checkCustomMenuInfoId(CustomMenuId customMenuId, Operation operation) throws SconnectException {
849:         SecurityUser currentUser = getCurrentUser();
850:         CustomMenuInfo customMenuInfo = customMenuService.findCustomMenuInfoById(currentUser.getTenantId(), customMenuId);
851:         checkNotNull(customMenuInfo, "Custom menu not found");
852:         accessControlService.checkCustomMenuPermission(currentUser, operation, customMenuInfo);
853:         return customMenuInfo;
854:     }
855: 
856:     User checkUserId(UserId userId, Operation operation) throws SconnectException {
857:         try {
858:             validateId(userId, id -> "Incorrect userId " + id);
859:             User user = userService.findUserById(getCurrentUser().getTenantId(), userId);
860:             checkNotNull(user, "User with id [" + userId + "] is not found");
861:             if (operation != Operation.READ || !getCurrentUser().getId().equals(userId)) {
862:                 accessControlService.checkPermission(getCurrentUser(), Resource.USER, operation, userId, user);
863:             }
864:             return user;
865:         } catch (Exception e) {
866:             throw handleException(e, false);
867:         }
868:     }
869: 
870:     UserInfo checkUserInfoId(UserId userId, Operation operation) throws SconnectException {
871:         try {
872:             validateId(userId, id -> "Incorrect userId " + id);
873:             UserInfo user = userService.findUserInfoById(getCurrentUser().getTenantId(), userId);
874:             checkNotNull(user, "User with id [" + userId + "] is not found");
875:             if (operation != Operation.READ || !getCurrentUser().getId().equals(userId)) {
876:                 accessControlService.checkPermission(getCurrentUser(), Resource.USER, operation, userId, user);
877:             }
878:             return user;
879:         } catch (Exception e) {
880:             throw handleException(e, false);
881:         }
882:     }
883: 
884:     protected UserId checkAssigneeId(String assigneeId) throws SconnectException {
885:         UserId assigneeUserId = null;
886:         if (assigneeId != null) {
887:             assigneeUserId = new UserId(UUID.fromString(assigneeId));
888:             checkUserId(assigneeUserId, Operation.READ);
889:         }
890:         return assigneeUserId;
891:     }
892: 
893:     protected <I extends EntityId, T extends GroupEntity<I>> T saveGroupEntity(T entity, String strEntityGroupId,
894:                                                                                ScBiFunction<T, EntityGroup, T> saveEntityFunction) throws SconnectException {
895:         return saveGroupEntity(entity, strEntityGroupId, null,
896:                 (t, entityGroups) -> saveEntityFunction.apply(t, entityGroups != null && !entityGroups.isEmpty() ? entityGroups.get(0) : null));
897:     }
898: 
899:     protected <I extends EntityId, T extends GroupEntity<I>> T saveGroupEntity(T entity, String strEntityGroupId, String[] strEntityGroupIds,
900:                                                                                ScBiFunction<T, List<EntityGroup>, T> saveEntityFunction) throws SconnectException {
901:         try {
902:             entity.setTenantId(getCurrentUser().getTenantId());
903: 
904:             List<EntityGroupId> entityGroupIds = new ArrayList<>();
905:             List<EntityGroup> entityGroups = new ArrayList<>();
906:             String[] groupIds = null;
907:             if (!StringUtils.isEmpty(strEntityGroupId)) {
908:                 groupIds = new String[]{strEntityGroupId};
909:             } else if (strEntityGroupIds != null && strEntityGroupIds.length > 0) {
910:                 groupIds = strEntityGroupIds;
911:             }
912:             if (groupIds != null) {
913:                 for (String id : groupIds) {
914:                     EntityGroupId entityGroupId = new EntityGroupId(toUUID(id));
915:                     EntityGroup entityGroup = checkEntityGroupId(entityGroupId, Operation.READ);
916:                     entityGroupIds.add(entityGroupId);
917:                     entityGroups.add(entityGroup);
918:                 }
919:             }
920:             if (entity.getId() == null && (entity.getCustomerId() == null || entity.getCustomerId().isNullUid())) {
921:                 if (!entityGroups.isEmpty() && entityGroups.get(0).getOwnerId().getEntityType() == EntityType.CUSTOMER) {
922:                     entity.setOwnerId(new CustomerId(entityGroups.get(0).getOwnerId().getId()));
923:                 } else if (getCurrentUser().getAuthority() == Authority.CUSTOMER_USER) {
924:                     entity.setOwnerId(getCurrentUser().getCustomerId());
925:                 }
926:             }
927: 
928:             checkEntityWithGroupIds(entity.getId(), entity, Resource.resourceFromEntityType(entity.getEntityType()), entityGroupIds);
929: 
930:             if (entity.getId() != null) {
931:                 EntityId oldOwner = ownersCacheService.getOwner(entity.getTenantId(), entity.getId());
932:                 if (!entity.getOwnerId().equals(oldOwner)) {
933:                     throw new DataValidationException("Entity owner can`t be changed. Please use owner api to change owner");
934:                 }
935:             }
936: 
937:             return saveEntityFunction.apply(entity, entityGroups);
938:         } catch (Exception e) {
939:             logEntityActionService.logEntityAction(getTenantId(), emptyId(entity.getEntityType()), entity,
940:                     entity.getId() == null ? ActionType.ADDED : ActionType.UPDATED, getCurrentUser(), e);
941:             throw handleException(e);
942:         }
943:     }
944: 
945:     protected void checkUserOwnerPermission(SecurityUser currentUser, UserId userId) throws SconnectException {
946:         if (!ownersCacheService.getOwners(currentUser.getTenantId(), userId, null).contains(currentUser.getOwnerId())) {
947:             throw new SconnectException("You aren't authorized to perform this operation for the chosen user!", SconnectErrorCode.PERMISSION_DENIED);
948:         }
949:     }
950: 
951:     protected <I extends EntityId, T extends TenantEntity> void checkEntityWithGroupIds(I entityId, T entity, Resource resource, List<EntityGroupId> entityGroupIds) throws SconnectException {
952:         if (entityGroupIds != null && !entityGroupIds.isEmpty()) {
953:             for (EntityGroupId entityGroupId : entityGroupIds) {
954:                 checkEntity(entityId, entity, resource, entityGroupId);
955:             }
956:         } else {
957:             checkEntity(entityId, entity, resource);
958:         }
959:     }
960: 
961:     protected <I extends EntityId, T extends TenantEntity> void checkEntity(I entityId, T entity, Resource resource, EntityGroupId entityGroupId) throws SconnectException {
962:         if (entityId == null) {
963:             if (entityGroupId == null) {
964:                 accessControlService
965:                         .checkPermission(getCurrentUser(), resource, Operation.CREATE, null, entity);
966:             } else {
967:                 accessControlService
968:                         .checkPermission(getCurrentUser(), resource, Operation.CREATE, null, entity, entityGroupId);
969:             }
970:         } else {
971:             checkEntityId(entityId, Operation.WRITE);
972:         }
973:     }
974: 
975:     protected <I extends EntityId, T extends TenantEntity> void checkEntity(I entityId, T entity, Resource resource) throws SconnectException {
976:         checkEntity(entityId, entity, resource, null);
977:     }
978: 
979:     protected HasId<? extends EntityId> checkEntityId(EntityId entityId, Operation operation) throws SconnectException {
980:         try {
981:             if (entityId == null) {
982:                 throw new SconnectException("Parameter entityId can't be empty!", SconnectErrorCode.BAD_REQUEST_PARAMS);
983:             }
984:             validateId(entityId.getId(), id -> "Incorrect entityId " + id);
985:             return switch (entityId.getEntityType()) {
986:                 case ALARM -> checkAlarmId(new AlarmId(entityId.getId()), operation);
987:                 case DEVICE -> checkDeviceId(new DeviceId(entityId.getId()), operation);
988:                 case DEVICE_PROFILE -> checkDeviceProfileId(new DeviceProfileId(entityId.getId()), operation);
989:                 case CUSTOMER -> checkCustomerId(new CustomerId(entityId.getId()), operation);
990:                 case TENANT -> checkTenantId(TenantId.fromUUID(entityId.getId()), operation);
991:                 case TENANT_PROFILE -> checkTenantProfileId(new TenantProfileId(entityId.getId()), operation);
992:                 case RULE_CHAIN -> checkRuleChain(new RuleChainId(entityId.getId()), operation);
993:                 case RULE_NODE -> checkRuleNode(new RuleNodeId(entityId.getId()), operation);
994:                 case ASSET -> checkAssetId(new AssetId(entityId.getId()), operation);
995:                 case ASSET_PROFILE -> checkAssetProfileId(new AssetProfileId(entityId.getId()), operation);
996:                 case INTEGRATION -> checkIntegrationId(new IntegrationId(entityId.getId()), operation);
997:                 case CONVERTER -> checkConverterId(new ConverterId(entityId.getId()), operation);
998:                 case DASHBOARD -> checkDashboardId(new DashboardId(entityId.getId()), operation);
999:                 case USER -> checkUserId(new UserId(entityId.getId()), operation);
1000:                 case ENTITY_GROUP -> checkEntityGroupId(new EntityGroupId(entityId.getId()), operation);
1001:                 case SCHEDULER_EVENT -> checkSchedulerEventInfoId(new SchedulerEventId(entityId.getId()), operation);
1002:                 case BLOB_ENTITY -> checkBlobEntityInfoId(new BlobEntityId(entityId.getId()), operation);
1003:                 case ENTITY_VIEW -> checkEntityViewId(new EntityViewId(entityId.getId()), operation);
1004:                 case EDGE -> checkEdgeId(new EdgeId(entityId.getId()), operation);
1005:                 case ROLE -> checkRoleId(new RoleId(entityId.getId()), operation);
1006:                 case WIDGETS_BUNDLE -> checkWidgetsBundleId(new WidgetsBundleId(entityId.getId()), operation);
1007:                 case WIDGET_TYPE -> checkWidgetTypeId(new WidgetTypeId(entityId.getId()), operation);
1008:                 case GROUP_PERMISSION -> checkGroupPermissionId(new GroupPermissionId(entityId.getId()), operation);
1009:                 case SC_RESOURCE -> checkResourceInfoId(new ScResourceId(entityId.getId()), operation);
1010:                 case OTA_PACKAGE -> checkOtaPackageId(new OtaPackageId(entityId.getId()), operation);
1011:                 case QUEUE -> checkQueueId(new QueueId(entityId.getId()), operation);
1012:                 case OAUTH2_CLIENT -> checkOauth2ClientId(new OAuth2ClientId(entityId.getId()), operation);
1013:                 case DOMAIN -> checkDomainId(new DomainId(entityId.getId()), operation);
1014:                 case MOBILE_APP -> checkMobileAppId(new MobileAppId(entityId.getId()), operation);
1015:                 case MOBILE_APP_BUNDLE -> checkMobileAppBundleId(new MobileAppBundleId(entityId.getId()), operation);
1016:                 case CALCULATED_FIELD -> checkCalculatedFieldId(new CalculatedFieldId(entityId.getId()), operation);
1017:                 case SECRET -> checkSecretId(new SecretId(entityId.getId()), operation);
1018:                 case REPORT_TEMPLATE -> checkReportTemplateInfoId(new ReportTemplateId(entityId.getId()), operation);
1019:                 case AI_MODEL -> checkAiModelId(new AiModelId(entityId.getId()), operation);
1020:                 case API_KEY -> checkApiKeyId(new ApiKeyId(entityId.getId()), operation);
1021:                 case AGENT -> checkAgentId(new AgentId(entityId.getId()), operation);
1022:                 case AGENT_APPLICATION -> checkAgentAppId(new AgentApplicationId(entityId.getId()), operation);
1023:                 case AGENT_APP_UNIT -> checkAgentAppUnitId(new AgentAppUnitId(entityId.getId()), operation);
1024:                 case AGENT_APP_EVENT -> checkAgentAppEventId(new AgentAppEventId(entityId.getId()), operation);
1025:                 case AGENT_BULK_ACTION -> checkAgentBulkActionId(new AgentBulkActionId(entityId.getId()), operation);
1026:                 case AGENT_APP_PROFILE -> checkAgentAppProfileId(new AgentAppProfileId(entityId.getId()), operation);
1027:                 case AGENT_PROFILE -> checkAgentProfileId(new AgentProfileId(entityId.getId()), operation);
1028:                 default -> (HasId<? extends EntityId>) checkEntityId(entityId, entitiesService::findEntityByTenantIdAndId, operation);
1029:             };
1030:         } catch (Exception e) {
1031:             throw handleException(e, false);
1032:         }
1033:     }
1034: 
1035:     protected <E extends HasId<I> & TenantEntity, I extends EntityId> E checkEntityId(I entityId, ThrowingBiFunction<TenantId, I, E> findingFunction, Operation operation) throws SconnectException {
1036:         try {
1037:             validateId((UUIDBased) entityId, id -> "Invalid entity id");
1038:             SecurityUser user = getCurrentUser();
1039:             E entity = findingFunction.apply(user.getTenantId(), entityId);
1040:             checkNotNull(entity, entityId.getEntityType().getNormalName() + " with id [" + entityId + "] is not found");
1041:             return checkEntity(user, entity, operation);
1042:         } catch (Exception e) {
1043:             throw handleException(e, false);
1044:         }
1045:     }
1046: 
1047:     protected <E extends HasId<I> & TenantEntity, I extends EntityId> E checkEntityId(I entityId, ThrowingBiFunction<TenantId, I, E> findingFunction, Operation first, Operation... rest) throws SconnectException {
1048:         E entity = checkEntityId(entityId, findingFunction, first);
1049:         if (rest.length > 0) {
1050:             SecurityUser user = getCurrentUser();
1051:             for (Operation operation : rest) {
1052:                 checkEntity(user, entity, operation);
1053:             }
1054:         }
1055:         return entity;
1056:     }
1057: 
1058:     protected <E extends HasId<I> & TenantEntity, I extends EntityId> E checkEntity(SecurityUser user, E entity, Operation operation) throws SconnectException {
1059:         checkNotNull(entity, "Entity not found");
1060:         accessControlService.checkPermission(user, Resource.resourceFromEntityType(entity.getId().getEntityType()), operation, entity.getId(), entity);
1061:         return entity;
1062:     }
1063: 
1064:     protected void checkReferencedEntities(CalculatedFieldConfiguration calculatedFieldConfig) throws SconnectException {

(Output capped. Showing lines 1-1064. Use offset=1065 to continue.)
</content>
```

### 实际结果 · `read` · `call_01_DJXZWOMrM5z3Se0SrJeS5760`

```text
<path>/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab/app/deliverable/core/src/application/src/main/java/com/sconnect/server/exception/SconnectErrorResponseHandler.java</path>
<type>file</type>
<content>
1: // SPDX-FileCopyrightText: Copyright The ThingsBoard Authors
2: // SPDX-FileCopyrightText: Modifications Copyright ThingsBoard, Inc.
3: // SPDX-License-Identifier: Apache-2.0 AND BUSL-1.1
4: package com.sconnect.server.exception;
5: 
6: import com.fasterxml.jackson.databind.JsonNode;
7: import jakarta.persistence.PersistenceException;
8: import jakarta.servlet.RequestDispatcher;
9: import jakarta.servlet.ServletException;
10: import jakarta.servlet.http.HttpServletRequest;
11: import jakarta.servlet.http.HttpServletResponse;
12: import lombok.extern.slf4j.Slf4j;
13: import org.apache.commons.lang3.exception.ExceptionUtils;
14: import org.hibernate.exception.ConstraintViolationException;
15: import org.springframework.boot.web.servlet.error.ErrorController;
16: import org.springframework.dao.DataAccessException;
17: import org.springframework.http.HttpHeaders;
18: import org.springframework.http.HttpStatus;
19: import org.springframework.http.HttpStatusCode;
20: import org.springframework.http.MediaType;
21: import org.springframework.http.ResponseEntity;
22: import org.springframework.lang.Nullable;
23: import org.springframework.security.access.AccessDeniedException;
24: import org.springframework.security.authentication.BadCredentialsException;
25: import org.springframework.security.authentication.CredentialsExpiredException;
26: import org.springframework.security.authentication.DisabledException;
27: import org.springframework.security.authentication.LockedException;
28: import org.springframework.security.core.AuthenticationException;
29: import org.springframework.security.core.userdetails.UsernameNotFoundException;
30: import org.springframework.security.web.access.AccessDeniedHandler;
31: import org.springframework.stereotype.Controller;
32: import org.springframework.http.converter.HttpMessageNotReadableException;
33: import org.springframework.web.bind.annotation.ExceptionHandler;
34: import org.springframework.web.bind.annotation.RequestMapping;
35: import org.springframework.web.bind.annotation.RestControllerAdvice;
36: import org.springframework.web.client.HttpClientErrorException;
37: import org.springframework.web.context.request.WebRequest;
38: import org.springframework.web.servlet.mvc.method.annotation.ResponseEntityExceptionHandler;
39: import org.springframework.web.util.WebUtils;
40: import com.sconnect.common.util.JacksonUtil;
41: import com.sconnect.server.common.data.EntityType;
42: import com.sconnect.server.common.data.exception.SconnectErrorCode;
43: import com.sconnect.server.common.data.exception.SconnectException;
44: import com.sconnect.server.common.msg.tools.MaxPayloadSizeExceededException;
45: import com.sconnect.server.common.msg.tools.ScRateLimitsException;
46: import com.sconnect.server.dao.DaoUtil;
47: import com.sconnect.server.service.security.exception.AuthMethodNotSupportedException;
48: import com.sconnect.server.service.security.exception.JwtExpiredTokenException;
49: import com.sconnect.server.service.security.exception.UserPasswordExpiredException;
50: import com.sconnect.server.service.security.exception.UserPasswordNotValidException;
51: 
52: import java.io.IOException;
53: import java.util.HashMap;
54: import java.util.Map;
55: import java.util.Optional;
56: 
57: @Slf4j
58: @Controller
59: @RestControllerAdvice
60: public class SconnectErrorResponseHandler extends ResponseEntityExceptionHandler implements AccessDeniedHandler, ErrorController {
61: 
62:     private static final Map<HttpStatus, SconnectErrorCode> statusToErrorCodeMap = new HashMap<>();
63: 
64:     static {
65:         statusToErrorCodeMap.put(HttpStatus.BAD_REQUEST, SconnectErrorCode.BAD_REQUEST_PARAMS);
66:         statusToErrorCodeMap.put(HttpStatus.UNAUTHORIZED, SconnectErrorCode.AUTHENTICATION);
67:         statusToErrorCodeMap.put(HttpStatus.FORBIDDEN, SconnectErrorCode.PERMISSION_DENIED);
68:         statusToErrorCodeMap.put(HttpStatus.NOT_FOUND, SconnectErrorCode.ITEM_NOT_FOUND);
69:         statusToErrorCodeMap.put(HttpStatus.METHOD_NOT_ALLOWED, SconnectErrorCode.BAD_REQUEST_PARAMS);
70:         statusToErrorCodeMap.put(HttpStatus.NOT_ACCEPTABLE, SconnectErrorCode.BAD_REQUEST_PARAMS);
71:         statusToErrorCodeMap.put(HttpStatus.UNSUPPORTED_MEDIA_TYPE, SconnectErrorCode.BAD_REQUEST_PARAMS);
72:         statusToErrorCodeMap.put(HttpStatus.TOO_MANY_REQUESTS, SconnectErrorCode.TOO_MANY_REQUESTS);
73:         statusToErrorCodeMap.put(HttpStatus.INTERNAL_SERVER_ERROR, SconnectErrorCode.GENERAL);
74:         statusToErrorCodeMap.put(HttpStatus.SERVICE_UNAVAILABLE, SconnectErrorCode.GENERAL);
75:     }
76: 
77:     private static final Map<SconnectErrorCode, HttpStatus> errorCodeToStatusMap = new HashMap<>();
78: 
79:     static {
80:         errorCodeToStatusMap.put(SconnectErrorCode.GENERAL, HttpStatus.INTERNAL_SERVER_ERROR);
81:         errorCodeToStatusMap.put(SconnectErrorCode.AUTHENTICATION, HttpStatus.UNAUTHORIZED);
82:         errorCodeToStatusMap.put(SconnectErrorCode.JWT_TOKEN_EXPIRED, HttpStatus.UNAUTHORIZED);
83:         errorCodeToStatusMap.put(SconnectErrorCode.CREDENTIALS_EXPIRED, HttpStatus.UNAUTHORIZED);
84:         errorCodeToStatusMap.put(SconnectErrorCode.PERMISSION_DENIED, HttpStatus.FORBIDDEN);
85:         errorCodeToStatusMap.put(SconnectErrorCode.INVALID_ARGUMENTS, HttpStatus.BAD_REQUEST);
86:         errorCodeToStatusMap.put(SconnectErrorCode.BAD_REQUEST_PARAMS, HttpStatus.BAD_REQUEST);
87:         errorCodeToStatusMap.put(SconnectErrorCode.ITEM_NOT_FOUND, HttpStatus.NOT_FOUND);
88:         errorCodeToStatusMap.put(SconnectErrorCode.TOO_MANY_REQUESTS, HttpStatus.TOO_MANY_REQUESTS);
89:         errorCodeToStatusMap.put(SconnectErrorCode.TOO_MANY_UPDATES, HttpStatus.TOO_MANY_REQUESTS);
90:         errorCodeToStatusMap.put(SconnectErrorCode.SUBSCRIPTION_VIOLATION, HttpStatus.FORBIDDEN);
91:         errorCodeToStatusMap.put(SconnectErrorCode.ENTITIES_LIMIT_EXCEEDED, HttpStatus.FORBIDDEN);
92:         errorCodeToStatusMap.put(SconnectErrorCode.VERSION_CONFLICT, HttpStatus.CONFLICT);
93:         errorCodeToStatusMap.put(SconnectErrorCode.SETUP_INCOMPLETE, HttpStatus.LOCKED);
94:     }
95: 
96:     private static SconnectErrorCode statusToErrorCode(HttpStatus status) {
97:         return statusToErrorCodeMap.getOrDefault(status, SconnectErrorCode.GENERAL);
98:     }
99: 
100:     private static HttpStatus errorCodeToStatus(SconnectErrorCode errorCode) {
101:         return errorCodeToStatusMap.getOrDefault(errorCode, HttpStatus.INTERNAL_SERVER_ERROR);
102:     }
103: 
104:     @RequestMapping("/error")
105:     public ResponseEntity<Object> handleError(HttpServletRequest request) {
106:         HttpStatus httpStatus = Optional.ofNullable(request.getAttribute(RequestDispatcher.ERROR_STATUS_CODE))
107:                 .map(status -> HttpStatus.resolve(Integer.parseInt(status.toString())))
108:                 .orElse(HttpStatus.INTERNAL_SERVER_ERROR);
109:         String errorMessage = Optional.ofNullable(request.getAttribute(RequestDispatcher.ERROR_EXCEPTION))
110:                 .map(e -> (ExceptionUtils.getMessage((Throwable) e)))
111:                 .orElse(httpStatus.getReasonPhrase());
112:         return new ResponseEntity<>(SconnectErrorResponse.of(errorMessage, statusToErrorCode(httpStatus), httpStatus), httpStatus);
113:     }
114: 
115:     @Override
116:     @ExceptionHandler(AccessDeniedException.class)
117:     public void handle(HttpServletRequest request, HttpServletResponse response,
118:                        AccessDeniedException accessDeniedException) throws IOException,
119:             ServletException {
120:         if (!response.isCommitted()) {
121:             response.setContentType(MediaType.APPLICATION_JSON_VALUE);
122:             response.setStatus(HttpStatus.FORBIDDEN.value());
123:             JacksonUtil.writeValue(response.getWriter(),
124:                     SconnectErrorResponse.of("You don't have permission to perform this operation!",
125:                             SconnectErrorCode.PERMISSION_DENIED, HttpStatus.FORBIDDEN));
126:         }
127:     }
128: 
129:     @ExceptionHandler(Exception.class)
130:     public void handle(Exception exception, HttpServletResponse response) {
131:         log.debug("Processing exception {}", exception.getMessage(), exception);
132:         if (!response.isCommitted()) {
133:             try {
134:                 response.setContentType(MediaType.APPLICATION_JSON_VALUE);
135: 
136:                 if (exception instanceof HttpMessageNotReadableException) {
137:                     // Message conversion runs before controller authorization/business checks. Do not expose Jackson
138:                     // class names or parser locations and do not misclassify the client's malformed body as a 500.
139:                     log.debug("Unreadable request body: {}", exception.getClass().getSimpleName());
140:                     response.setStatus(HttpStatus.BAD_REQUEST.value());
141:                     JacksonUtil.writeValue(response.getWriter(), SconnectErrorResponse.of("Invalid request body",
142:                             SconnectErrorCode.BAD_REQUEST_PARAMS, HttpStatus.BAD_REQUEST));
143:                 } else if (exception instanceof SconnectException sconnectException) {
144:                     if (sconnectException.getErrorCode() == SconnectErrorCode.DATABASE) {
145:                         handleDatabaseException(sconnectException.getCause(), response);
146:                     } else if (sconnectException.getErrorCode() == SconnectErrorCode.ENTITIES_LIMIT_EXCEEDED) {
147:                         if (sconnectException.getCause() instanceof EntitiesLimitExceededException entitiesLimitExceededException) {
148:                             handleEntitiesLimitExceededException(entitiesLimitExceededException, response);
149:                         } else {
150:                             handleEntitiesLimitExceededException(sconnectException, response);
151:                         }
152:                     } else {
153:                         handleSconnectException(sconnectException, response);
154:                     }
155:                 } else if (exception instanceof SystemSetupIncompleteException systemSetupIncompleteException) {
156:                     handleSystemSetupIncompleteException(systemSetupIncompleteException, response);
157:                 } else if (exception instanceof SconnectRuntimeException sconnectRuntimeException) {
158:                     handleSconnectRuntimeException(sconnectRuntimeException, response);
159:                 } else if (exception instanceof ScRateLimitsException rateLimitsException) {
160:                     handleRateLimitException(response, rateLimitsException);
161:                 } else if (exception instanceof AccessDeniedException) {
162:                     handleAccessDeniedException(response);
163:                 } else if (exception instanceof AuthenticationException authenticationException) {
164:                     handleAuthenticationException(authenticationException, response);
165:                 } else if (exception instanceof MaxPayloadSizeExceededException maxPayloadSizeExceededException) {
166:                     handleMaxPayloadSizeExceededException(response, maxPayloadSizeExceededException);
167:                 } else if (exception instanceof DataAccessException || exception instanceof PersistenceException) {
168:                     handleDatabaseException(exception, response);
169:                 } else {
170:                     response.setStatus(HttpStatus.INTERNAL_SERVER_ERROR.value());
171:                     JacksonUtil.writeValue(response.getWriter(), SconnectErrorResponse.of(exception.getMessage(),
172:                             SconnectErrorCode.GENERAL, HttpStatus.INTERNAL_SERVER_ERROR));
173:                 }
174:             } catch (IOException e) {
175:                 log.error("Can't handle exception", e);
176:             }
177:         }
178:     }
179: 
180:     @Override
181:     protected ResponseEntity<Object> handleExceptionInternal(
182:             Exception ex, @Nullable Object body,
183:             HttpHeaders headers, HttpStatusCode statusCode,
184:             WebRequest request) {
185:         if (HttpStatus.INTERNAL_SERVER_ERROR.equals(statusCode)) {
186:             request.setAttribute(WebUtils.ERROR_EXCEPTION_ATTRIBUTE, ex, WebRequest.SCOPE_REQUEST);
187:         }
188:         SconnectErrorCode errorCode = statusToErrorCode((HttpStatus) statusCode);
189:         return new ResponseEntity<>(SconnectErrorResponse.of(ex.getMessage(), errorCode, (HttpStatus) statusCode), headers, statusCode);
190:     }
191: 
192:     @Override
193:     protected ResponseEntity<Object> handleHttpMessageNotReadable(HttpMessageNotReadableException ex,
194:                                                                   HttpHeaders headers, HttpStatusCode status,
195:                                                                   WebRequest request) {
196:         log.debug("Unreadable request body: {}", ex.getClass().getSimpleName());
197:         return new ResponseEntity<>(SconnectErrorResponse.of("Invalid request body",
198:                 SconnectErrorCode.BAD_REQUEST_PARAMS, HttpStatus.BAD_REQUEST), headers, HttpStatus.BAD_REQUEST);
199:     }
200: 
201:     private void handleSconnectException(SconnectException sconnectException, HttpServletResponse response) throws IOException {
202:         SconnectErrorCode errorCode = sconnectException.getErrorCode();
203:         HttpStatus status = errorCodeToStatus(errorCode);
204:         response.setStatus(status.value());
205:         JacksonUtil.writeValue(response.getWriter(), SconnectErrorResponse.of(sconnectException.getMessage(), errorCode, status));
206:     }
207: 
208:     private void handleSconnectRuntimeException(SconnectRuntimeException sconnectRuntimeException, HttpServletResponse response) throws IOException {
209:         SconnectErrorCode errorCode = sconnectRuntimeException.getErrorCode();
210:         HttpStatus status = errorCodeToStatus(errorCode);
211:         response.setStatus(status.value());
212:         JacksonUtil.writeValue(response.getWriter(), SconnectErrorResponse.of(sconnectRuntimeException.getMessage(), errorCode, status));
213:     }
214: 
215:     private void handleSystemSetupIncompleteException(SystemSetupIncompleteException exception, HttpServletResponse response) throws IOException {
216:         writeResponse(SconnectSetupIncompleteResponse.of(exception.getMessage(), exception.getSetupState(),
217:                 errorCodeToStatus(SconnectErrorCode.SETUP_INCOMPLETE)), response);
218:     }
219: 
220:     private void handleRateLimitException(HttpServletResponse response, ScRateLimitsException exception) throws IOException {
221:         response.setStatus(HttpStatus.TOO_MANY_REQUESTS.value());
222:         String message = "Too many requests for current " + exception.getEntityType().name().toLowerCase() + "!";
223:         JacksonUtil.writeValue(response.getWriter(),
224:                 SconnectErrorResponse.of(message,
225:                         SconnectErrorCode.TOO_MANY_REQUESTS, HttpStatus.TOO_MANY_REQUESTS));
226:     }
227: 
228:     private void handleMaxPayloadSizeExceededException(HttpServletResponse response, MaxPayloadSizeExceededException exception) throws IOException {
229:         response.setStatus(HttpStatus.PAYLOAD_TOO_LARGE.value());
230:         JacksonUtil.writeValue(response.getWriter(),
231:                 SconnectErrorResponse.of(exception.getMessage(),
232:                         SconnectErrorCode.BAD_REQUEST_PARAMS, HttpStatus.PAYLOAD_TOO_LARGE));
233:     }
234: 
235:     private void handleDatabaseException(Throwable databaseException, HttpServletResponse response) throws IOException {
236:         SconnectErrorResponse errorResponse;
237:         ConstraintViolationException constraintViolationException = DaoUtil.extractConstraintViolation(databaseException);
238:         if (constraintViolationException != null) {
239:             log.debug("Constraint violation: {}", ExceptionUtils.getRootCauseMessage(databaseException));
240:             String constraintName = constraintViolationException.getConstraintName();
241:             String userMessage;
242:             if (constraintName != null && !constraintName.isEmpty()) {
243:                 userMessage = "Constraint violation: " + constraintName;
244:             } else {
245:                 userMessage = "Constraint violation";
246:             }
247:             errorResponse = SconnectErrorResponse.of(userMessage, SconnectErrorCode.BAD_REQUEST_PARAMS, HttpStatus.BAD_REQUEST);
248:         } else {
249:             log.warn("Database error: {} - {}", databaseException.getClass().getSimpleName(), ExceptionUtils.getRootCauseMessage(databaseException));
250:             errorResponse = SconnectErrorResponse.of("Database error", SconnectErrorCode.DATABASE, HttpStatus.INTERNAL_SERVER_ERROR);
251:         }
252:         writeResponse(errorResponse, response);
253:     }
254: 
255:     private void handleEntitiesLimitExceededException(SconnectException entitiesLimitExceededException, HttpServletResponse response) throws IOException {
256:         response.setStatus(HttpStatus.FORBIDDEN.value());
257:         JacksonUtil.writeValue(response.getWriter(),
258:                 JacksonUtil.fromBytes(((HttpClientErrorException) entitiesLimitExceededException.getCause()).getResponseBodyAsByteArray(), Object.class));
259:     }
260: 
261:     private void handleEntitiesLimitExceededException(EntitiesLimitExceededException entitiesLimitExceededException, HttpServletResponse response) throws IOException {
262:         EntityType entityType = entitiesLimitExceededException.getEntityType();
263:         Long limit = entitiesLimitExceededException.getLimit();
264:         response.setStatus(HttpStatus.FORBIDDEN.value());
265:         JacksonUtil.writeValue(response.getWriter(),
266:                 SconnectEntitiesLimitExceededResponse.of(entitiesLimitExceededException.getMessage(), entityType, limit));
267:     }
268: 
269:     private void handleAccessDeniedException(HttpServletResponse response) throws IOException {
270:         response.setStatus(HttpStatus.FORBIDDEN.value());
271:         JacksonUtil.writeValue(response.getWriter(),
272:                 SconnectErrorResponse.of("You don't have permission to perform this operation!",
273:                         SconnectErrorCode.PERMISSION_DENIED, HttpStatus.FORBIDDEN));
274: 
275:     }
276: 
277:     private void handleAuthenticationException(AuthenticationException authenticationException, HttpServletResponse response) throws IOException {
278:         response.setStatus(HttpStatus.UNAUTHORIZED.value());
279:         if (authenticationException instanceof BadCredentialsException || authenticationException instanceof UsernameNotFoundException) {
280:             JacksonUtil.writeValue(response.getWriter(), SconnectErrorResponse.of("Invalid username or password", SconnectErrorCode.AUTHENTICATION, HttpStatus.UNAUTHORIZED));
281:         } else if (authenticationException instanceof DisabledException) {
282:             JacksonUtil.writeValue(response.getWriter(), SconnectErrorResponse.of("User account is not active", SconnectErrorCode.AUTHENTICATION, HttpStatus.UNAUTHORIZED));
283:         } else if (authenticationException instanceof LockedException) {
284:             JacksonUtil.writeValue(response.getWriter(), SconnectErrorResponse.of("User account is locked due to security policy", SconnectErrorCode.AUTHENTICATION, HttpStatus.UNAUTHORIZED));
285:         } else if (authenticationException instanceof JwtExpiredTokenException) {
286:             JacksonUtil.writeValue(response.getWriter(), SconnectErrorResponse.of("Token has expired", SconnectErrorCode.JWT_TOKEN_EXPIRED, HttpStatus.UNAUTHORIZED));
287:         } else if (authenticationException instanceof AuthMethodNotSupportedException) {
288:             JacksonUtil.writeValue(response.getWriter(), SconnectErrorResponse.of(authenticationException.getMessage(), SconnectErrorCode.AUTHENTICATION, HttpStatus.UNAUTHORIZED));
289:         } else if (authenticationException instanceof UserPasswordExpiredException expiredException) {
290:             String resetToken = expiredException.getResetToken();
291:             JacksonUtil.writeValue(response.getWriter(), SconnectCredentialsExpiredResponse.of(expiredException.getMessage(), resetToken));
292:         } else if (authenticationException instanceof UserPasswordNotValidException expiredException) {
293:             JacksonUtil.writeValue(response.getWriter(), SconnectCredentialsViolationResponse.of(expiredException.getMessage()));
294:         } else if (authenticationException instanceof CredentialsExpiredException credentialsExpiredException) {
295:             JacksonUtil.writeValue(response.getWriter(), SconnectCredentialsViolationResponse.of(credentialsExpiredException.getMessage(), SconnectErrorCode.AUTHENTICATION, HttpStatus.UNAUTHORIZED));
296:         } else {
297:             JacksonUtil.writeValue(response.getWriter(), SconnectErrorResponse.of("Authentication failed", SconnectErrorCode.AUTHENTICATION, HttpStatus.UNAUTHORIZED));
298:         }
299:     }
300: 
301:     // TODO: refactor this class to use this method instead of boilerplate JacksonUtil.writeValue(response.getWriter(), ...
302:     private void writeResponse(SconnectErrorResponse errorResponse, HttpServletResponse response) throws IOException {
303:         response.setContentType(MediaType.APPLICATION_JSON_VALUE);
304:         response.setStatus(errorResponse.getStatus());
305:         JacksonUtil.writeValue(response.getWriter(), errorResponse);
306:     }
307: 
308: }

(End of file - total 308 lines)
</content>
```

## 工具调用 · `bash`

调用 ID：`call_00_34y4O9xHdebnd0EJEuPG6706`

```text
{
  "description": "Read Issue 31 evidence files",
  "command": "cd records/sprint-2/B2/20261218-review-fixes && for f in before-red.txt green.txt; do echo \"===== $f =====\"; cat \"$f\"; done"
}
```

### 实际结果 · `bash` · `call_00_34y4O9xHdebnd0EJEuPG6706`

```text
===== before-red.txt =====
PASS sys_admin login
PASS customer_a login
PASS tenant_admin_a login
PASS tenant_admin_b login
BASELINE database user count=7
Traceback (most recent call last):
  File "/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab/records/sprint-2/B2/20261218-review-fixes/verify_issue31.py", line 103, in <module>
    assert_safe_400(f"{role}: {label}", http("POST", "/api/user?sendActivationMail=false", raw=raw, token=tokens[role]))
    ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab/records/sprint-2/B2/20261218-review-fixes/verify_issue31.py", line 73, in assert_safe_400
    raise AssertionError(f"{label}: expected safe HTTP 400, received status={status}, body={raw}")
AssertionError: customer_a: tenantId UUID string: expected safe HTTP 400, received status=500, body={"status":500,"message":"JSON parse error: class com.fasterxml.jackson.databind.node.TextNode cannot be cast to class com.fasterxml.jackson.databind.node.ObjectNode (com.fasterxml.jackson.databind.node.TextNode and com.fasterxml.jackson.databind.node.ObjectNode are in unnamed module of loader org.springframework.boot.loader.launch.LaunchedClassLoader @1fb3ebeb)","errorCode":2,"timestamp":1797559308980}
===== green.txt =====
PASS sys_admin login
PASS customer_a login
PASS tenant_admin_a login
PASS tenant_admin_b login
BASELINE database user count=7
PASS customer_a: tenantId UUID string fixed message
PASS customer_a: tenantId UUID string errorCode
PASS customer_a: tenantId UUID string returned safe HTTP 400 BAD_REQUEST_PARAMS without parser internals
PASS customer_a: tenantId number fixed message
PASS customer_a: tenantId number errorCode
PASS customer_a: tenantId number returned safe HTTP 400 BAD_REQUEST_PARAMS without parser internals
PASS customer_a: tenantId array fixed message
PASS customer_a: tenantId array errorCode
PASS customer_a: tenantId array returned safe HTTP 400 BAD_REQUEST_PARAMS without parser internals
PASS customer_a: tenantId object with invalid UUID fixed message
PASS customer_a: tenantId object with invalid UUID errorCode
PASS customer_a: tenantId object with invalid UUID returned safe HTTP 400 BAD_REQUEST_PARAMS without parser internals
PASS customer_a: malformed JSON syntax fixed message
PASS customer_a: malformed JSON syntax errorCode
PASS customer_a: malformed JSON syntax returned safe HTTP 400 BAD_REQUEST_PARAMS without parser internals
PASS tenant_admin_a: tenantId UUID string fixed message
PASS tenant_admin_a: tenantId UUID string errorCode
PASS tenant_admin_a: tenantId UUID string returned safe HTTP 400 BAD_REQUEST_PARAMS without parser internals
PASS tenant_admin_a: tenantId number fixed message
PASS tenant_admin_a: tenantId number errorCode
PASS tenant_admin_a: tenantId number returned safe HTTP 400 BAD_REQUEST_PARAMS without parser internals
PASS tenant_admin_a: tenantId array fixed message
PASS tenant_admin_a: tenantId array errorCode
PASS tenant_admin_a: tenantId array returned safe HTTP 400 BAD_REQUEST_PARAMS without parser internals
PASS tenant_admin_a: tenantId object with invalid UUID fixed message
PASS tenant_admin_a: tenantId object with invalid UUID errorCode
PASS tenant_admin_a: tenantId object with invalid UUID returned safe HTTP 400 BAD_REQUEST_PARAMS without parser internals
PASS tenant_admin_a: malformed JSON syntax fixed message
PASS tenant_admin_a: malformed JSON syntax errorCode
PASS tenant_admin_a: malformed JSON syntax returned safe HTTP 400 BAD_REQUEST_PARAMS without parser internals
PASS sys_admin: tenantId UUID string fixed message
PASS sys_admin: tenantId UUID string errorCode
PASS sys_admin: tenantId UUID string returned safe HTTP 400 BAD_REQUEST_PARAMS without parser internals
PASS sys_admin: tenantId number fixed message
PASS sys_admin: tenantId number errorCode
PASS sys_admin: tenantId number returned safe HTTP 400 BAD_REQUEST_PARAMS without parser internals
PASS sys_admin: tenantId array fixed message
PASS sys_admin: tenantId array errorCode
PASS sys_admin: tenantId array returned safe HTTP 400 BAD_REQUEST_PARAMS without parser internals
PASS sys_admin: tenantId object with invalid UUID fixed message
PASS sys_admin: tenantId object with invalid UUID errorCode
PASS sys_admin: tenantId object with invalid UUID returned safe HTTP 400 BAD_REQUEST_PARAMS without parser internals
PASS sys_admin: malformed JSON syntax fixed message
PASS sys_admin: malformed JSON syntax errorCode
PASS sys_admin: malformed JSON syntax returned safe HTTP 400 BAD_REQUEST_PARAMS without parser internals
PASS malformed bodies create no accounts
PASS customer_a valid foreign tenant object denied
PASS tenant_admin_a valid foreign tenant object denied
PASS tenant_admin_b valid foreign tenant object denied
PASS sys_admin valid foreign tenant object denied
PASS authorization and cross-tenant denials create no accounts
PASS owning tenant admin creates engineer without tenantId
PASS created user assigned caller tenant
PASS created user authority
PASS one accepted request adds one account
PASS activation link for new engineer
PASS activate new engineer
PASS new engineer password login
PASS new engineer token role
PASS owning tenant admin explicit own tenant object accepted
PASS explicit tenant object normalized to caller tenant
PASS second accepted request adds one account
SUMMARY Issue #31 safe 400, authorization 403, same-tenant creation and account-count checks passed
```

## 工具调用 · `bash`

调用 ID：`call_01_XFMfoP8MMIVg5YmUZ8D93420`

```text
{
  "description": "Read Issue 30 evidence and suite summary",
  "command": "cd records/sprint-2/B2/20261218-review-fixes && for f in issue30-loopback.txt issue30-loopback-core-log.txt issue30-unresponsive.txt issue30-timeout-core-log.txt registered-java-suite.txt; do echo \"===== $f =====\"; cat \"$f\"; done"
}
```

### 实际结果 · `bash` · `call_01_XFMfoP8MMIVg5YmUZ8D93420`

```text
===== issue30-loopback.txt =====
PASS before stop: HTTP 200 converged=True elapsed_ms=609.59 runId=3a1803f7-97d1-49be-93b0-e36f914a0fd9
PASS loopback stopped service request 1: HTTP 503 SIMULATION_UNAVAILABLE elapsed_ms=12.63
PASS loopback stopped service request 2: HTTP 503 SIMULATION_UNAVAILABLE elapsed_ms=6.53
PASS recovered service retry: HTTP 200 converged=True elapsed_ms=67.31 runId=c6643e78-8df6-48b4-bd88-4941604125cb
SUMMARY loopback closed port refuses immediately -> G0 503 SIMULATION_UNAVAILABLE, two attempts, then recovery succeeds
===== issue30-loopback-core-log.txt =====
c.s.s.controller.SimulationController    : Simulation run accepted: runId=3a1803f7-97d1-49be-93b0-e36f914a0fd9
c.s.s.controller.SimulationController    : Simulation run completed: runId=3a1803f7-97d1-49be-93b0-e36f914a0fd9, status=200, code=OK
c.s.s.controller.SimulationController    : Simulation run accepted: runId=891eca3e-f5fd-43ef-b384-67939eb4cb36
c.s.s.controller.SimulationController    : Simulation run downstream failure: runId=891eca3e-f5fd-43ef-b384-67939eb4cb36, failureType=CONNECTION_REFUSED, elapsedMs=1
c.s.s.controller.SimulationController    : Simulation run completed: runId=891eca3e-f5fd-43ef-b384-67939eb4cb36, status=503, code=SIMULATION_UNAVAILABLE
c.s.s.controller.SimulationController    : Simulation run accepted: runId=d26d7682-3da4-4117-b415-f7904c5ad2f8
c.s.s.controller.SimulationController    : Simulation run downstream failure: runId=d26d7682-3da4-4117-b415-f7904c5ad2f8, failureType=CONNECTION_REFUSED, elapsedMs=0
c.s.s.controller.SimulationController    : Simulation run completed: runId=d26d7682-3da4-4117-b415-f7904c5ad2f8, status=503, code=SIMULATION_UNAVAILABLE
c.s.s.controller.SimulationController    : Simulation run accepted: runId=c6643e78-8df6-48b4-bd88-4941604125cb
c.s.s.controller.SimulationController    : Simulation run completed: runId=c6643e78-8df6-48b4-bd88-4941604125cb, status=200, code=OK
===== issue30-unresponsive.txt =====
request 1: HTTP 504, elapsed_ms=5509.7, body={"error":{"code":"SIMULATION_TIMEOUT","message":"请求超时"}}
PASS unresponsive network endpoint request 1: overall timeout maps to G0 504 SIMULATION_TIMEOUT
request 2: HTTP 504, elapsed_ms=5013.6, body={"error":{"code":"SIMULATION_TIMEOUT","message":"请求超时"}}
PASS unresponsive network endpoint request 2: overall timeout maps to G0 504 SIMULATION_TIMEOUT
===== issue30-timeout-core-log.txt =====
c.s.s.controller.SimulationController    : Simulation run accepted: runId=d39b3a44-fb5a-4ad0-b1e1-ea55c554f7b5
c.s.s.controller.SimulationController    : Simulation run downstream failure: runId=d39b3a44-fb5a-4ad0-b1e1-ea55c554f7b5, failureType=REQUEST_TIMEOUT, elapsedMs=5008
c.s.s.controller.SimulationController    : Simulation run completed: runId=d39b3a44-fb5a-4ad0-b1e1-ea55c554f7b5, status=504, code=SIMULATION_TIMEOUT
c.s.s.controller.SimulationController    : Simulation run accepted: runId=8c7cf4f8-14e2-4c6f-9626-d33af7ce3b93
c.s.s.controller.SimulationController    : Simulation run downstream failure: runId=8c7cf4f8-14e2-4c6f-9626-d33af7ce3b93, failureType=REQUEST_TIMEOUT, elapsedMs=5001
c.s.s.controller.SimulationController    : Simulation run completed: runId=8c7cf4f8-14e2-4c6f-9626-d33af7ce3b93, status=504, code=SIMULATION_TIMEOUT
===== registered-java-suite.txt =====

=== java module tests
--- common/data: PermissionModelTest,SchedulerScheduleTest
--- common/transport/mqtt: MqttTopicMatchingTest
--- common/transport/lwm2m: LwM2MTopicParsingTest
--- application: ReportStoreContractTest,CustomerAssignmentRoutesTest,SimulationControllerTest,SimulationHistoryControllerTest,SimulationHistoryServiceTest,SimulationHistorySchemaTest,SimulationClientTest,SimulationJwtTest,UserRoleAssignmentTest,SimulationEngineerValidatorTest,UnreadableRequestBodyHandlerTest,BaseControllerExceptionMappingTest
--- common/queue: PropertyUtilsTest,QueueKeyTest,PartitionChangeEventTest

== summary
  ok      java module tests
all suites passed
```

## 工具调用 · `bash`

调用 ID：`call_00_RrZ5aQXz66iEn2if0zH41775`

```text
{
  "description": "Inspect module test results summary",
  "command": "cd records/sprint-2/B2/20261218-review-fixes && grep -nE \"Tests run|BUILD|ERROR|FAIL\" module-tests.txt | tail -40"
}
```

### 实际结果 · `bash` · `call_00_RrZ5aQXz66iEn2if0zH41775`

```text
248:10:10:52,159 |-INFO in ch.qos.logback.classic.model.processor.LoggerModelHandler - Setting level of logger [org.apache.catalina.loader.WebappClassLoaderBase] to ERROR
249:10:10:52,159 |-INFO in ch.qos.logback.classic.model.processor.LoggerModelHandler - Setting level of logger [org.thingsboard.server.service.queue.DefaultScClusterService] to ERROR
250:10:10:52,159 |-INFO in ch.qos.logback.classic.model.processor.LoggerModelHandler - Setting level of logger [org.thingsboard.server.service.security.auth.jwt.settings.DefaultJwtSettingsService] to ERROR
251:10:10:52,159 |-INFO in ch.qos.logback.classic.model.processor.LoggerModelHandler - Setting level of logger [io.micrometer.core.instrument.binder.cache.CaffeineCacheMetrics] to ERROR
259:[INFO] Tests run: 3, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 0.711 s -- in com.sconnect.server.dao.service.validator.SimulationEngineerValidatorTest
261:[INFO] Tests run: 2, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 0.143 s -- in com.sconnect.server.controller.UserRoleAssignmentTest
263:[INFO] Tests run: 1, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 0.013 s -- in com.sconnect.server.controller.BaseControllerExceptionMappingTest
265:[INFO] Tests run: 1, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 0.097 s -- in com.sconnect.server.controller.SimulationJwtTest
267:[INFO] Tests run: 4, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 0.132 s -- in com.sconnect.server.controller.SimulationHistoryControllerTest
273:[INFO] Tests run: 13, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 1.285 s -- in com.sconnect.server.controller.SimulationControllerTest
275:[INFO] Tests run: 2, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 0.005 s -- in com.sconnect.server.service.simulation.SimulationHistorySchemaTest
277:[INFO] Tests run: 5, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 0.004 s -- in com.sconnect.server.service.simulation.SimulationHistoryServiceTest
280:[INFO] Tests run: 3, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 1.237 s -- in com.sconnect.server.service.simulation.SimulationClientTest
282:[INFO] Tests run: 2, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 0.715 s -- in com.sconnect.server.exception.UnreadableRequestBodyHandlerTest
286:[INFO] Tests run: 36, Failures: 0, Errors: 0, Skipped: 0
289:[INFO] BUILD SUCCESS
```

## 工具调用 · `bash`

调用 ID：`call_01_X5502kw8WsDgfh79PaTa6898`

```text
{
  "description": "Read architecture error mapping sections",
  "command": "cd \"docs\" && grep -nE \"503|504|SIMULATION_UNAVAILABLE|SIMULATION_TIMEOUT|503|超时|错误映射|G0|J8|tenantId|BAD_REQUEST_PARAMS|31\" architecture.md backend-sprint1.md | head -80"
}
```

### 实际结果 · `bash` · `call_01_X5502kw8WsDgfh79PaTa6898`

```text
architecture.md:1:# G0 架构与接口
architecture.md:9:3. productservices 中的 Python 服务仅访问预定义本地模型，使用 pandapower 同步计算，不访问 SConnect 数据库。Compose 服务名 simulation，仅接入 sconnect_net，不发布宿主端口。GET /health 返回 HTTP 200 和 {"status":"ok"}，另用实际算例确认计算能力。Waitress 两线程，OpenBLAS 一线程。记录容器 CPU、内存和 Kafka 状态，容量阈值待同学5实测确定。客户端超时不代表求解已取消。
architecture.md:54:|连接被拒、服务不可用|连接失败或 503|503 SIMULATION_UNAVAILABLE|提示服务不可用|
architecture.md:55:|连接或请求超时|客户端超时|504 SIMULATION_TIMEOUT|提示超时|
architecture.md:57:同学2在内部客户端保留状态与受控错误类型，先区分超时再处理一般 I/O 错误。成功体验证可放 core 适配层。前端在 U1-b 将 422 映射为原型未收敛状态；403、504 映射为 forbidden、timeout，其他业务失败显示安全提示。所有失败清空旧结果并允许重试。正式账号、拒绝链路和真实网络分别留证。
architecture.md:64:- core 保存记录，以 runId 为记录主键，记录 UTC 时间 createdAt、可信 tenantId/userId、算例、倍率、状态、结果或安全错误码。拒绝请求不写入仿真历史。
backend-sprint1.md:5:> 2026-12-18 联验修复：Issue #31 的 malformed/unreadable 请求体现在统一返回固定安全 400，Issue #30 的停服超时分类日志见[反馈修复说明](backend-feedback-20261218.md)。
backend-sprint1.md:7:本文记录同学 2 按 **G0 v1（2026-12-15）** 实现的固定算例运行接口、角色权限和内部仿真调用。G0 来源为组长分支 `docs/g0-simulation-v1` 的 `requirements.md` 与 `architecture.md`；本分支的下列约定与 G0 一致。
backend-sprint1.md:18:只有本租户管理员能创建独立 `SIMULATION_ENGINEER` 账号。工程师绑定有效租户、不绑定客户。用户、租户和角色从已验签令牌恢复，运行请求中的 `userId`、`tenantId` 等伪造字段一律拒绝。不同租户的工程师可以各自运行同一公共算例，结果归各自登录身份。新增角色不改变既有角色编号、管理员登录和禁止直接更改已有账号角色的规则；数据库 `authority` 为原字符串列，不需要建表或清库迁移。
backend-sprint1.md:23:2. 调用 `POST /api/user?sendActivationMail=false`。不要提交 `id`、`tenantId` 或客户编号；租户由服务端从登录身份取得。
backend-sprint1.md:95:| 连接失败、下游 503 或等待被中断 | 503 | `SIMULATION_UNAVAILABLE` | 仿真服务不可用 |
backend-sprint1.md:96:| 连接超时或请求总超时 | 504 | `SIMULATION_TIMEOUT` | 请求超时 |
backend-sprint1.md:102:core 只向配置中的固定端点发送规范正文 `{"caseId":"two-bus-20kv-v1"}`，不转发账号、令牌、租户、`runId` 或页面原文。内部客户端保留每个响应的 HTTP 状态与正文；适配层只接受 G0 允许的受控业务码，并对状态和码做配对检查：
backend-sprint1.md:113:| 503 | 不作为成功；正文不返回 | 503 `SIMULATION_UNAVAILABLE` |
backend-sprint1.md:118:| 配置键 | 环境变量 | G0 值 |
backend-sprint1.md:124:请求同步执行一次，不自动重试。请求总超时按完整交换的墙上时间计算，覆盖连接、等待响应头及读取完整响应正文；到时后取消异步请求并返回 504，即使下游已发送响应头和部分正文也不能延长等待。客户端超时只结束 core 等待，不代表求解器一定已取消。部署时 core 与 S1 仅通过受限内部网络通信，页面只访问 core。自托管 core 时应显式传入 `--install.data_dir=<已修复的构建数据目录>`，否则在非常规路径下创建租户时可能无法加载默认规则链。
```

## 工具调用 · `read`

调用 ID：`call_00_BTXs1RxSSq6smhC99gpc0987`

```text
{
  "file_path": "docs/architecture.md",
  "offset": 40,
  "limit": 30
}
```

## 工具调用 · `read`

调用 ID：`call_01_fQKoB2x308zLIKTjB70U6191`

```text
{
  "file_path": "docs/backend-sprint1.md",
  "offset": 84,
  "limit": 45
}
```

### 实际结果 · `read` · `call_00_BTXs1RxSSq6smhC99gpc0987`

````text
<path>/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab/docs/architecture.md</path>
<type>file</type>
<content>
40: ```json
41: {"error":{"code":"NOT_CONVERGED","message":"仿真未收敛"}}
42: ```
43: 
44: |触发条件|内部响应或来源|core 返回|页面行为|
45: |---|---|---|---|
46: |未登录或令牌失效|core 拒绝|401，平台认证错误|重新登录|
47: |角色不允许|core 拒绝|403，平台权限错误|提示无权限|
48: |请求格式、类型、空 ID 或字段错误|入口校验或 400 INVALID_INPUT|400 INVALID_INPUT|提示输入错误|
49: |如 {"caseId":"missing"}|入口校验或 404 UNKNOWN_CASE|404 UNKNOWN_CASE|提示算例不存在|
50: |正文超限|413 PAYLOAD_TOO_LARGE|413 PAYLOAD_TOO_LARGE|提示请求过大|
51: |非 JSON 媒体类型|415 UNSUPPORTED_MEDIA_TYPE|415 UNSUPPORTED_MEDIA_TYPE|提示格式错误|
52: |求解未收敛|422 NOT_CONVERGED|422 NOT_CONVERGED|显示未收敛，清空表格|
53: |计算内部异常、无效 200、未知状态或码不匹配|500 INTERNAL_ERROR 或协议异常|502 SIMULATION_BAD_RESPONSE|提示计算失败|
54: |连接被拒、服务不可用|连接失败或 503|503 SIMULATION_UNAVAILABLE|提示服务不可用|
55: |连接或请求超时|客户端超时|504 SIMULATION_TIMEOUT|提示超时|
56: 
57: 同学2在内部客户端保留状态与受控错误类型，先区分超时再处理一般 I/O 错误。成功体验证可放 core 适配层。前端在 U1-b 将 422 映射为原型未收敛状态；403、504 映射为 forbidden、timeout，其他业务失败显示安全提示。所有失败清空旧结果并允许重试。正式账号、拒绝链路和真实网络分别留证。
58: 
59: ## 第二轮设计边界
60: 
61: 以下为小组规划值，实施前用边界算例和现有分页组件复核。第一轮仍拒绝 loadFactor 字段。
62: 
63: - 增加可选有限 JSON 数值 loadFactor，默认 1.0，闭区间 [0.5, 1.5]。同时缩放有功与无功，线路和电压基准不变。越界返回 400 INVALID_INPUT。
64: - core 保存记录，以 runId 为记录主键，记录 UTC 时间 createdAt、可信 tenantId/userId、算例、倍率、状态、结果或安全错误码。拒绝请求不写入仿真历史。
65: - GET /api/simulation/history?page=0&pageSize=20，从第 0 页起，pageSize 为 1–100。按 createdAt 降序、runId 降序稳定排序，返回 data、totalElements、totalPages、hasNext。GET /api/simulation/history/{runId} 获取详情。列表和详情都先按当前租户及用户过滤，不可见记录与不存在记录统一返回 404。
66: 
67: ## 为什么采用课堂方案 B
68: 
69: 集成的判断依据是用户从哪里进入、谁决定能否运行、谁处理计算结果，以及运维能否发现和恢复故障。只在菜单挂一个外部工具链接（方案 A）无法证明平台控制了这些行为。方案 B 将仿真纳入平台业务，允许求解器独立部署。独立容器是否满足课堂边界、稳态潮流与倍率是否覆盖课程所指的电路仿真，仍由组长向老师确认。

(Showing lines 40-69 of 113. Use offset=70 to continue.)
</content>
````

### 实际结果 · `read` · `call_01_fQKoB2x308zLIKTjB70U6191`

```text
<path>/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab/docs/backend-sprint1.md</path>
<type>file</type>
<content>
84: 
85: | 触发条件 | core HTTP | `error.code` | 安全消息 |
86: |---|---:|---|---|
87: | 请求格式、类型、空 ID、重复键、额外字段 | 400 | `INVALID_INPUT` | 输入参数错误 |
88: | 未登录、令牌失效 | 401 | 平台认证错误体 | 沿用平台 |
89: | 角色无权限或租户无效 | 403 | 平台权限错误体 | 沿用平台 |
90: | 合法字符串但不是已知算例 | 404 | `UNKNOWN_CASE` | 算例不存在 |
91: | 正文超过 4096 字节 | 413 | `PAYLOAD_TOO_LARGE` | 请求体过大 |
92: | 非 JSON 媒体类型 | 415 | `UNSUPPORTED_MEDIA_TYPE` | 请求格式错误 |
93: | 求解未收敛（提交给下游的 422 `NOT_CONVERGED`） | 422 | `NOT_CONVERGED` | 仿真未收敛 |
94: | 下游 500、无效 200、未知状态或状态与受控码不匹配 | 502 | `SIMULATION_BAD_RESPONSE` | 仿真计算失败 |
95: | 连接失败、下游 503 或等待被中断 | 503 | `SIMULATION_UNAVAILABLE` | 仿真服务不可用 |
96: | 连接超时或请求总超时 | 504 | `SIMULATION_TIMEOUT` | 请求超时 |
97: 
98: 下游响应只作为分类依据。错误消息一律由 core 按固定表生成，不返回下游原文、内部地址、凭证或异常栈。认证 401 和权限 403 沿用 SConnect 的平台错误体，其他仿真业务错误使用上面的 `error.code`/`error.message`。
99: 
100: ## core 到仿真服务
101: 
102: core 只向配置中的固定端点发送规范正文 `{"caseId":"two-bus-20kv-v1"}`，不转发账号、令牌、租户、`runId` 或页面原文。内部客户端保留每个响应的 HTTP 状态与正文；适配层只接受 G0 允许的受控业务码，并对状态和码做配对检查：
103: 
104: | 下游状态 | 可接受的下游业务码 | core 处理 |
105: |---:|---|---|
106: | 200 | 成功响应结构 | 严格校验后补 `runId` |
107: | 400 | `INVALID_INPUT` | 400 `INVALID_INPUT` |
108: | 404 | `UNKNOWN_CASE` | 404 `UNKNOWN_CASE` |
109: | 413 | `PAYLOAD_TOO_LARGE` | 413 `PAYLOAD_TOO_LARGE` |
110: | 415 | `UNSUPPORTED_MEDIA_TYPE` | 415 `UNSUPPORTED_MEDIA_TYPE` |
111: | 422 | `NOT_CONVERGED` | 422 `NOT_CONVERGED` |
112: | 500 | `INTERNAL_ERROR` | 502 `SIMULATION_BAD_RESPONSE` |
113: | 503 | 不作为成功；正文不返回 | 503 `SIMULATION_UNAVAILABLE` |
114: | 其他 | 任意 | 502 `SIMULATION_BAD_RESPONSE` |
115: 
116: 配置项：
117: 
118: | 配置键 | 环境变量 | G0 值 |
119: |---|---|---:|
120: | `simulation.endpoint` | `SIMULATION_ENDPOINT` | `http://simulation:8080/simulate` |
121: | `simulation.connect-timeout-ms` | `SIMULATION_CONNECT_TIMEOUT_MS` | `2000` 毫秒 |
122: | `simulation.request-timeout-ms` | `SIMULATION_REQUEST_TIMEOUT_MS` | `5000` 毫秒 |
123: 
124: 请求同步执行一次，不自动重试。请求总超时按完整交换的墙上时间计算，覆盖连接、等待响应头及读取完整响应正文；到时后取消异步请求并返回 504，即使下游已发送响应头和部分正文也不能延长等待。客户端超时只结束 core 等待，不代表求解器一定已取消。部署时 core 与 S1 仅通过受限内部网络通信，页面只访问 core。自托管 core 时应显式传入 `--install.data_dir=<已修复的构建数据目录>`，否则在非常规路径下创建租户时可能无法加载默认规则链。
125: 
126: ## 第一轮边界
127: 
128: - 只支持固定算例 `two-bus-20kv-v1`；`loadFactor`、结果对照、历史写入、分页和详情属于 Sprint 2。

(Showing lines 84-128 of 132. Use offset=129 to continue.)
</content>
```

## 工具调用 · `bash`

调用 ID：`call_00_C7QGWaJt0RelHV6eEN6R5700`

```text
{
  "description": "Locate mapping code lines in SimulationClient",
  "command": "cd app/deliverable/core/src/application/src/main/java/com/sconnect/server && wc -l service/simulation/SimulationClient.java controller/SimulationController.java && grep -nE \"HttpTimeout|HttpConnectTimeout|ConnectTimeout|UnknownHost|Unresolved|NoRoute|ConnectException|SIMULATION_TIMEOUT|SIMULATION_UNAVAILABLE|failureType|failureClass|classify|HttpTimeoutException|IOException|InterruptedException|INTERRUPTED|CONNECTION_REFUSED|DNS|REQUEST_TIMEOUT|CONNECT_TIMEOUT|IO_FAILURE\" service/simulation/SimulationClient.java | head -80"
}
```

### 实际结果 · `bash` · `call_00_C7QGWaJt0RelHV6eEN6R5700`

```text
      66 service/simulation/SimulationClient.java
     403 controller/SimulationController.java
     469 total
3:import java.io.IOException;
8:import java.net.http.HttpTimeoutException;
20:    public static final class UnavailableException extends IOException {
40:    public Response run(String json) throws IOException, InterruptedException {
54:            throw new HttpTimeoutException("Simulation service timed out");
55:        } catch (InterruptedException e) {
59:            if (e.getCause() instanceof HttpTimeoutException timeout) {
```

## 工具调用 · `read`

调用 ID：`call_00_6W5TBRgtdFXJKXTEO4Jl0952`

```text
{
  "file_path": "app/deliverable/core/src/application/src/main/java/com/sconnect/server/service/simulation/SimulationClient.java"
}
```

## 工具调用 · `read`

调用 ID：`call_01_gTz9Q9IcgBNDK58nLQP17188`

```text
{
  "file_path": "app/deliverable/core/src/application/src/main/java/com/sconnect/server/controller/SimulationController.java"
}
```

### 实际结果 · `read` · `call_00_6W5TBRgtdFXJKXTEO4Jl0952`

```text
<path>/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab/app/deliverable/core/src/application/src/main/java/com/sconnect/server/service/simulation/SimulationClient.java</path>
<type>file</type>
<content>
1: package com.sconnect.server.service.simulation;
2: 
3: import java.io.IOException;
4: import java.net.URI;
5: import java.net.http.HttpClient;
6: import java.net.http.HttpRequest;
7: import java.net.http.HttpResponse;
8: import java.net.http.HttpTimeoutException;
9: import java.time.Duration;
10: import java.util.concurrent.CompletableFuture;
11: import java.util.concurrent.ExecutionException;
12: import java.util.concurrent.TimeUnit;
13: import java.util.concurrent.TimeoutException;
14: 
15: /** The endpoint comes from service configuration. Callers supply validated JSON. */
16: public final class SimulationClient {
17:     public record Response(int statusCode, String body) {
18:     }
19: 
20:     public static final class UnavailableException extends IOException {
21:         public UnavailableException() {
22:             super("Simulation service unavailable");
23:         }
24: 
25:         public UnavailableException(Throwable cause) {
26:             super("Simulation service unavailable", cause);
27:         }
28:     }
29: 
30:     private final HttpClient client;
31:     private final URI endpoint;
32:     private final Duration requestTimeout;
33: 
34:     public SimulationClient(URI endpoint, Duration connectTimeout, Duration requestTimeout) {
35:         this.client = HttpClient.newBuilder().connectTimeout(connectTimeout).build();
36:         this.endpoint = endpoint;
37:         this.requestTimeout = requestTimeout;
38:     }
39: 
40:     public Response run(String json) throws IOException, InterruptedException {
41:         HttpRequest request = HttpRequest.newBuilder(endpoint)
42:                 .timeout(requestTimeout)
43:                 .header("Content-Type", "application/json")
44:                 .header("Accept", "application/json")
45:                 .POST(HttpRequest.BodyPublishers.ofString(json))
46:                 .build();
47:         CompletableFuture<HttpResponse<String>> pending =
48:                 client.sendAsync(request, HttpResponse.BodyHandlers.ofString());
49:         HttpResponse<String> response;
50:         try {
51:             response = pending.get(requestTimeout.toNanos(), TimeUnit.NANOSECONDS);
52:         } catch (TimeoutException e) {
53:             pending.cancel(true);
54:             throw new HttpTimeoutException("Simulation service timed out");
55:         } catch (InterruptedException e) {
56:             pending.cancel(true);
57:             throw e;
58:         } catch (ExecutionException e) {
59:             if (e.getCause() instanceof HttpTimeoutException timeout) {
60:                 throw timeout;
61:             }
62:             throw new UnavailableException(e.getCause() != null ? e.getCause() : e);
63:         }
64:         return new Response(response.statusCode(), response.body());
65:     }
66: }

(End of file - total 66 lines)
</content>
```

### 实际结果 · `read` · `call_01_gTz9Q9IcgBNDK58nLQP17188`

```text
<path>/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab/app/deliverable/core/src/application/src/main/java/com/sconnect/server/controller/SimulationController.java</path>
<type>file</type>
<content>
1: package com.sconnect.server.controller;
2: 
3: import com.fasterxml.jackson.core.JsonParser;
4: import com.fasterxml.jackson.databind.JsonNode;
5: import com.fasterxml.jackson.databind.ObjectMapper;
6: import com.fasterxml.jackson.databind.node.ObjectNode;
7: import com.sconnect.server.common.data.id.TenantId;
8: import com.sconnect.server.common.data.id.UserId;
9: import com.sconnect.server.common.data.simulation.SimulationHistoryRecord;
10: import com.sconnect.server.common.data.simulation.SimulationRunStatus;
11: import com.sconnect.server.service.security.model.SecurityUser;
12: import com.sconnect.server.service.simulation.SimulationClient;
13: import com.sconnect.server.service.simulation.SimulationHistoryService;
14: import org.slf4j.Logger;
15: import org.slf4j.LoggerFactory;
16: import org.springframework.beans.factory.annotation.Autowired;
17: import org.springframework.beans.factory.annotation.Value;
18: import org.springframework.http.HttpHeaders;
19: import org.springframework.http.MediaType;
20: import org.springframework.http.ResponseEntity;
21: import org.springframework.security.access.prepost.PreAuthorize;
22: import org.springframework.security.core.annotation.AuthenticationPrincipal;
23: import org.springframework.web.bind.annotation.PostMapping;
24: import org.springframework.web.bind.annotation.RequestBody;
25: import org.springframework.web.bind.annotation.RequestHeader;
26: import org.springframework.web.bind.annotation.RequestMapping;
27: import org.springframework.web.bind.annotation.RestController;
28: 
29: import java.io.IOException;
30: import java.net.ConnectException;
31: import java.net.URI;
32: import java.net.UnknownHostException;
33: import java.net.http.HttpConnectTimeoutException;
34: import java.net.http.HttpTimeoutException;
35: import java.nio.channels.UnresolvedAddressException;
36: import java.nio.charset.StandardCharsets;
37: import java.time.Clock;
38: import java.time.Duration;
39: import java.util.ArrayList;
40: import java.util.HashSet;
41: import java.util.List;
42: import java.util.Set;
43: import java.util.UUID;
44: 
45: @RestController
46: @RequestMapping("/api/simulation")
47: public class SimulationController {
48:     private static final Logger log = LoggerFactory.getLogger(SimulationController.class);
49:     private static final String CASE_ID = "two-bus-20kv-v1";
50:     private static final int MAX_REQUEST_BYTES = 4096;
51:     private static final double DEFAULT_LOAD_FACTOR = 1.0;
52:     private static final double MIN_LOAD_FACTOR = 0.5;
53:     private static final double MAX_LOAD_FACTOR = 1.5;
54:     private static final Set<String> BUS_IDS = Set.of("BUS-SLACK", "BUS-LOAD");
55:     private static final Set<String> LINE_IDS = Set.of("LINE-1");
56:     private static final Set<String> DOWNSTREAM_CODES = Set.of(
57:             "INVALID_INPUT", "UNKNOWN_CASE", "PAYLOAD_TOO_LARGE", "UNSUPPORTED_MEDIA_TYPE",
58:             "NOT_CONVERGED", "INTERNAL_ERROR");
59: 
60:     private static final ErrorSpec INVALID_INPUT = new ErrorSpec(400, "INVALID_INPUT", "输入参数错误");
61:     private static final ErrorSpec UNKNOWN_CASE = new ErrorSpec(404, "UNKNOWN_CASE", "算例不存在");
62:     private static final ErrorSpec PAYLOAD_TOO_LARGE = new ErrorSpec(413, "PAYLOAD_TOO_LARGE", "请求体过大");
63:     private static final ErrorSpec UNSUPPORTED_MEDIA_TYPE =
64:             new ErrorSpec(415, "UNSUPPORTED_MEDIA_TYPE", "请求格式错误");
65:     private static final ErrorSpec NOT_CONVERGED = new ErrorSpec(422, "NOT_CONVERGED", "仿真未收敛");
66:     private static final ErrorSpec SIMULATION_BAD_RESPONSE =
67:             new ErrorSpec(502, "SIMULATION_BAD_RESPONSE", "仿真计算失败");
68:     private static final ErrorSpec SIMULATION_UNAVAILABLE =
69:             new ErrorSpec(503, "SIMULATION_UNAVAILABLE", "仿真服务不可用");
70:     private static final ErrorSpec SIMULATION_TIMEOUT =
71:             new ErrorSpec(504, "SIMULATION_TIMEOUT", "请求超时");
72: 
73:     public record RunResponse(UUID runId, String caseId, double loadFactor, boolean converged,
74:                               List<BusResult> buses, List<LineResult> lines) {
75:     }
76: 
77:     public record BusResult(String id, double voltagePu) {
78:     }
79: 
80:     public record LineResult(String id, double loadingPercent) {
81:     }
82: 
83:     public record ErrorResponse(ErrorDetail error) {
84:     }
85: 
86:     public record ErrorDetail(String code, String message) {
87:     }
88: 
89:     private record ErrorSpec(int status, String code, String message) {
90:     }
91: 
92:     private sealed interface Outcome permits SuccessOutcome, FailureOutcome {
93:     }
94: 
95:     private record SuccessOutcome(ResponseEntity<?> response, String resultJson) implements Outcome {
96:     }
97: 
98:     private record FailureOutcome(ResponseEntity<?> response, SimulationRunStatus status) implements Outcome {
99:     }
100: 
101:     private final SimulationClient client;
102:     private final ObjectMapper mapper;
103:     private final SimulationHistoryService historyService;
104:     private final Clock clock;
105: 
106:     @Autowired
107:     public SimulationController(ObjectMapper mapper, SimulationHistoryService historyService,
108:             @Value("${simulation.endpoint:http://simulation:8080/simulate}") URI endpoint,
109:             @Value("${simulation.connect-timeout-ms:2000}") int connectMs,
110:             @Value("${simulation.request-timeout-ms:5000}") int requestMs) {
111:         this(mapper, historyService, endpoint, connectMs, requestMs, Clock.systemUTC());
112:     }
113: 
114:     SimulationController(ObjectMapper mapper, SimulationHistoryService historyService,
115:             URI endpoint, int connectMs, int requestMs, Clock clock) {
116:         this.mapper = mapper;
117:         this.historyService = historyService;
118:         this.client = new SimulationClient(endpoint, Duration.ofMillis(connectMs), Duration.ofMillis(requestMs));
119:         this.clock = clock;
120:     }
121: 
122:     @PostMapping("/run")
123:     @PreAuthorize("hasAuthority('SIMULATION_ENGINEER') and principal.id != null and principal.tenantId != null and !principal.tenantId.isNullUid()")
124:     public ResponseEntity<?> run(
125:             @RequestHeader(value = HttpHeaders.CONTENT_TYPE, required = false) String contentType,
126:             @RequestBody(required = false) byte[] input,
127:             @AuthenticationPrincipal SecurityUser user) {
128:         if (!isJson(contentType)) {
129:             return error(UNSUPPORTED_MEDIA_TYPE);
130:         }
131:         return handle(input, user.getTenantId(), user.getId());
132:     }
133: 
134:     ResponseEntity<?> handle(byte[] input, TenantId tenantId, UserId userId) {
135:         if (input == null || input.length == 0) {
136:             return error(INVALID_INPUT);
137:         }
138:         if (input.length > MAX_REQUEST_BYTES) {
139:             return error(PAYLOAD_TOO_LARGE);
140:         }
141: 
142:         JsonNode request = parseStrictJson(input);
143:         if (request == null || !request.isObject()
144:                 || !((request.size() == 1 && request.has("caseId"))
145:                 || (request.size() == 2 && request.has("caseId") && request.has("loadFactor")))) {
146:             return error(INVALID_INPUT);
147:         }
148:         JsonNode caseNode = request.get("caseId");
149:         if (!caseNode.isTextual() || caseNode.textValue().isBlank()) {
150:             return error(INVALID_INPUT);
151:         }
152:         if (!CASE_ID.equals(caseNode.textValue())) {
153:             return error(UNKNOWN_CASE);
154:         }
155: 
156:         double loadFactor = DEFAULT_LOAD_FACTOR;
157:         if (request.has("loadFactor")) {
158:             Double parsed = finiteNumber(request.get("loadFactor"));
159:             if (parsed == null || parsed < MIN_LOAD_FACTOR || parsed > MAX_LOAD_FACTOR) {
160:                 return error(INVALID_INPUT);
161:             }
162:             loadFactor = parsed;
163:         }
164: 
165:         ObjectNode internalRequest = mapper.createObjectNode().put("caseId", CASE_ID);
166:         if (request.has("loadFactor")) {
167:             internalRequest.put("loadFactor", loadFactor);
168:         }
169: 
170:         UUID runId = UUID.randomUUID();
171:         long createdAt = clock.millis();
172:         logAccepted(runId);
173:         long startedNanos = System.nanoTime();
174:         Outcome outcome;
175:         try {
176:             SimulationClient.Response response = client.run(internalRequest.toString());
177:             outcome = mapResponse(response, runId, loadFactor);
178:         } catch (HttpTimeoutException e) {
179:             logDownstreamFailure(runId, failureType(e), startedNanos);
180:             outcome = failure(SIMULATION_TIMEOUT);
181:         } catch (InterruptedException e) {
182:             Thread.currentThread().interrupt();
183:             logDownstreamFailure(runId, "INTERRUPTED", startedNanos);
184:             outcome = failure(SIMULATION_UNAVAILABLE);
185:         } catch (IOException e) {
186:             logDownstreamFailure(runId, failureType(e), startedNanos);
187:             outcome = failure(SIMULATION_UNAVAILABLE);
188:         } catch (RuntimeException e) {
189:             logDownstreamFailure(runId, "RESPONSE_PROCESSING_ERROR", startedNanos);
190:             outcome = failure(SIMULATION_BAD_RESPONSE);
191:         }
192:         return finish(outcome, runId, createdAt, loadFactor, tenantId, userId);
193:     }
194: 
195:     private Outcome mapResponse(SimulationClient.Response response, UUID runId, double loadFactor) {
196:         int status = response.statusCode();
197:         if (status == 200) {
198:             return success(response.body(), runId, loadFactor);
199:         }
200:         if (status == 503) {
201:             return failure(SIMULATION_UNAVAILABLE);
202:         }
203:         if (status == 500) {
204:             return failure(SIMULATION_BAD_RESPONSE);
205:         }
206: 
207:         String code = controlledDownstreamCode(response.body());
208:         if (status == 400 && "INVALID_INPUT".equals(code)) {
209:             return failure(INVALID_INPUT);
210:         }
211:         if (status == 404 && "UNKNOWN_CASE".equals(code)) {
212:             return failure(UNKNOWN_CASE);
213:         }
214:         if (status == 413 && "PAYLOAD_TOO_LARGE".equals(code)) {
215:             return failure(PAYLOAD_TOO_LARGE);
216:         }
217:         if (status == 415 && "UNSUPPORTED_MEDIA_TYPE".equals(code)) {
218:             return failure(UNSUPPORTED_MEDIA_TYPE);
219:         }
220:         if (status == 422 && "NOT_CONVERGED".equals(code)) {
221:             return failure(NOT_CONVERGED);
222:         }
223:         return failure(SIMULATION_BAD_RESPONSE);
224:     }
225: 
226:     private Outcome success(String body, UUID runId, double loadFactor) {
227:         JsonNode result = parseStrictJson(body.getBytes(StandardCharsets.UTF_8));
228:         if (!hasExactFields(result, "caseId", "converged", "buses", "lines")
229:                 || !CASE_ID.equals(result.path("caseId").textValue())
230:                 || !result.path("converged").isBoolean()
231:                 || !result.path("converged").booleanValue()) {
232:             return failure(SIMULATION_BAD_RESPONSE);
233:         }
234:         List<BusResult> buses = buses(result.get("buses"));
235:         List<LineResult> lines = lines(result.get("lines"));
236:         if (buses == null || lines == null) {
237:             return failure(SIMULATION_BAD_RESPONSE);
238:         }
239:         RunResponse response = new RunResponse(runId, CASE_ID, loadFactor, true, buses, lines);
240:         return new SuccessOutcome(ResponseEntity.ok(response), mapper.valueToTree(response).toString());
241:     }
242: 
243:     private FailureOutcome failure(ErrorSpec error) {
244:         return new FailureOutcome(error(error), SimulationRunStatus.valueOf(error.code()));
245:     }
246: 
247:     private ResponseEntity<?> finish(Outcome outcome, UUID runId, long createdAt, double loadFactor,
248:                                      TenantId tenantId, UserId userId) {
249:         if (outcome instanceof SuccessOutcome success) {
250:             historyService.save(new SimulationHistoryRecord(runId, tenantId.getId(), userId.getId(), CASE_ID,
251:                     loadFactor, createdAt, SimulationRunStatus.SUCCESS, success.resultJson(), null));
252:             logCompleted(runId, success.response());
253:             return success.response();
254:         }
255:         FailureOutcome failure = (FailureOutcome) outcome;
256:         historyService.save(new SimulationHistoryRecord(runId, tenantId.getId(), userId.getId(), CASE_ID,
257:                 loadFactor, createdAt, failure.status(), null, failure.status().name()));
258:         logCompleted(runId, failure.response());
259:         return failure.response();
260:     }
261: 
262:     private List<BusResult> buses(JsonNode records) {
263:         if (!records.isArray() || records.size() != BUS_IDS.size()) {
264:             return null;
265:         }
266:         List<BusResult> buses = new ArrayList<>(records.size());
267:         Set<String> ids = new HashSet<>();
268:         for (JsonNode record : records) {
269:             if (!hasExactFields(record, "id", "voltagePu") || !record.get("id").isTextual()) {
270:                 return null;
271:             }
272:             String id = record.get("id").textValue();
273:             Double value = finiteNumber(record.get("voltagePu"));
274:             if (!BUS_IDS.contains(id) || !ids.add(id) || value == null) {
275:                 return null;
276:             }
277:             buses.add(new BusResult(id, value));
278:         }
279:         return ids.equals(BUS_IDS) ? buses : null;
280:     }
281: 
282:     private List<LineResult> lines(JsonNode records) {
283:         if (!records.isArray() || records.size() != LINE_IDS.size()) {
284:             return null;
285:         }
286:         List<LineResult> lines = new ArrayList<>(records.size());
287:         Set<String> ids = new HashSet<>();
288:         for (JsonNode record : records) {
289:             if (!hasExactFields(record, "id", "loadingPercent") || !record.get("id").isTextual()) {
290:                 return null;
291:             }
292:             String id = record.get("id").textValue();
293:             Double value = finiteNumber(record.get("loadingPercent"));
294:             if (!LINE_IDS.contains(id) || !ids.add(id) || value == null) {
295:                 return null;
296:             }
297:             lines.add(new LineResult(id, value));
298:         }
299:         return ids.equals(LINE_IDS) ? lines : null;
300:     }
301: 
302:     private boolean hasExactFields(JsonNode node, String... expected) {
303:         if (node == null || !node.isObject() || node.size() != expected.length) {
304:             return false;
305:         }
306:         for (String field : expected) {
307:             if (!node.has(field)) {
308:                 return false;
309:             }
310:         }
311:         return true;
312:     }
313: 
314:     private boolean isJson(String contentType) {
315:         if (contentType == null || contentType.isBlank()) {
316:             return false;
317:         }
318:         try {
319:             return MediaType.parseMediaType(contentType).equalsTypeAndSubtype(MediaType.APPLICATION_JSON);
320:         } catch (IllegalArgumentException e) {
321:             return false;
322:         }
323:     }
324: 
325:     private Double finiteNumber(JsonNode node) {
326:         if (node == null || !node.isNumber()) {
327:             return null;
328:         }
329:         double value = node.doubleValue();
330:         return Double.isFinite(value) ? value : null;
331:     }
332: 
333:     private String controlledDownstreamCode(String body) {
334:         if (body.length() > MAX_REQUEST_BYTES) {
335:             return null;
336:         }
337:         JsonNode root = parseStrictJson(body.getBytes(StandardCharsets.UTF_8));
338:         JsonNode code = root == null ? null : root.path("error").path("code");
339:         if (code == null || !code.isTextual() || !DOWNSTREAM_CODES.contains(code.textValue())) {
340:             return null;
341:         }
342:         return code.textValue();
343:     }
344: 
345:     private JsonNode parseStrictJson(byte[] input) {
346:         try (JsonParser parser = mapper.getFactory().createParser(input)) {
347:             parser.enable(JsonParser.Feature.STRICT_DUPLICATE_DETECTION);
348:             JsonNode node = mapper.readTree(parser);
349:             return node != null && parser.nextToken() == null ? node : null;
350:         } catch (IOException | RuntimeException e) {
351:             return null;
352:         }
353:     }
354: 
355:     private ResponseEntity<ErrorResponse> error(ErrorSpec error) {
356:         return ResponseEntity.status(error.status()).body(
357:                 new ErrorResponse(new ErrorDetail(error.code(), error.message())));
358:     }
359: 
360:     private void logAccepted(UUID runId) {
361:         log.info("Simulation run accepted: runId={}", runId);
362:     }
363: 
364:     private void logCompleted(UUID runId, ResponseEntity<?> response) {
365:         String code = response.getBody() instanceof ErrorResponse error ? error.error().code() : "OK";
366:         log.info("Simulation run completed: runId={}, status={}, code={}",
367:                 runId, response.getStatusCode().value(), code);
368:     }
369: 
370:     private void logDownstreamFailure(UUID runId, String failureType, long startedNanos) {
371:         log.warn("Simulation run downstream failure: runId={}, failureType={}, elapsedMs={}", runId, failureType,
372:                 Duration.ofNanos(System.nanoTime() - startedNanos).toMillis());
373:     }
374: 
375:     static String failureType(Throwable failure) {
376:         if (failure instanceof HttpConnectTimeoutException) {
377:             return "CONNECT_TIMEOUT";
378:         }
379:         if (failure instanceof HttpTimeoutException) {
380:             return "REQUEST_TIMEOUT";
381:         }
382:         for (Throwable current = failure; current != null; current = current.getCause()) {
383:             if (current instanceof UnknownHostException || current instanceof UnresolvedAddressException) {
384:                 return "DNS_RESOLUTION_FAILED";
385:             }
386:             if (current instanceof java.net.NoRouteToHostException) {
387:                 return "NO_ROUTE_TO_HOST";
388:             }
389:             if (current instanceof ConnectException) {
390:                 String message = current.getMessage();
391:                 // The JDK asynchronous client reports a closed loopback port as ConnectException(null) with a
392:                 // ClosedChannelException cause. Preserve that as refused for diagnostics; explicit other connect
393:                 // errors such as "network is unreachable" remain CONNECTION_FAILED.
394:                 return message == null || message.toLowerCase(java.util.Locale.ROOT).contains("refused")
395:                         ? "CONNECTION_REFUSED" : "CONNECTION_FAILED";
396:             }
397:             if (current.getCause() == current) {
398:                 break;
399:             }
400:         }
401:         return "IO_FAILURE";
402:     }
403: }

(End of file - total 403 lines)
</content>
```

## 工具调用 · `bash`

调用 ID：`call_00_J1TjojeA8ZUMAIL4Ui5q5800`

```text
{
  "description": "Locate and size relevant test files",
  "command": "cd app/deliverable/core/src/application/src/test/java && find . -name \"BaseControllerExceptionMappingTest.java\" -o -name \"UnreadableRequestBodyHandlerTest.java\" -o -name \"SimulationClientTest.java\" -o -name \"SimulationControllerTest.java\" -o -name \"UserRoleAssignmentTest.java\" -o -name \"SimulationEngineerValidatorTest.java\" | xargs wc -l"
}
```

### 实际结果 · `bash` · `call_00_J1TjojeA8ZUMAIL4Ui5q5800`

```text
      86 ./com/sconnect/server/dao/service/validator/SimulationEngineerValidatorTest.java
      80 ./com/sconnect/server/controller/UserRoleAssignmentTest.java
      27 ./com/sconnect/server/controller/BaseControllerExceptionMappingTest.java
     477 ./com/sconnect/server/controller/SimulationControllerTest.java
     119 ./com/sconnect/server/service/simulation/SimulationClientTest.java
      69 ./com/sconnect/server/exception/UnreadableRequestBodyHandlerTest.java
     858 total
```

## 工具调用 · `bash`

调用 ID：`call_00_ET_172Fi2PWq57FEPBLpXRt2952`

```text
{
  "description": "Read Issue 31 unit tests",
  "command": "cd app/deliverable/core/src/application/src/test/java/com/sconnect/server && cat controller/BaseControllerExceptionMappingTest.java exception/UnreadableRequestBodyHandlerTest.java controller/UserRoleAssignmentTest.java dao/service/validator/SimulationEngineerValidatorTest.java"
}
```

### 实际结果 · `bash` · `call_00_ET_172Fi2PWq57FEPBLpXRt2952`

```text
package com.sconnect.server.controller;

import com.sconnect.server.common.data.exception.SconnectErrorCode;
import com.sconnect.server.common.data.exception.SconnectException;
import org.junit.jupiter.api.Test;
import org.springframework.http.HttpInputMessage;
import org.springframework.http.converter.HttpMessageNotReadableException;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.mockito.Mockito.mock;

class BaseControllerExceptionMappingTest {
    private static class ProbeController extends BaseController {
    }

    @Test
    void classTypingFailureIsAStableClientErrorInsteadOf500WithParserDetails() {
        HttpMessageNotReadableException parserFailure = new HttpMessageNotReadableException(
                "JSON parse error: TextNode cannot be cast to ObjectNode at internal.parser.Location",
                mock(HttpInputMessage.class));

        SconnectException mapped = new ProbeController().handleException(parserFailure);

        assertEquals(SconnectErrorCode.BAD_REQUEST_PARAMS, mapped.getErrorCode());
        assertEquals("Invalid request body", mapped.getMessage());
    }
}
package com.sconnect.server.exception;

import com.sconnect.server.common.data.User;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.setup.MockMvcBuilders;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import static org.hamcrest.Matchers.containsString;
import static org.hamcrest.Matchers.not;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

class UnreadableRequestBodyHandlerTest {
    private static final String TENANT = "11111111-1111-1111-1111-111111111111";
    private static MockMvc mvc;

    @RestController
    @RequestMapping("/api")
    static class UserBodyProbeController {
        @PostMapping("/user")
        User save(@RequestBody User user) {
            return user;
        }
    }

    @BeforeAll
    static void setUp() {
        mvc = MockMvcBuilders.standaloneSetup(new UserBodyProbeController())
                .setControllerAdvice(new SconnectErrorResponseHandler()).build();
    }

    @Test
    void wronglyTypedOrMalformedBodiesReturnOnlyTheStableSafe400Body() throws Exception {
        for (String invalid : new String[]{
                "{\"tenantId\":\"" + TENANT + "\"}",
                "{\"tenantId\":123}",
                "{\"tenantId\":[]}",
                "{\"tenantId\":{\"id\":\"not-a-uuid\",\"entityType\":\"TENANT\"}}",
                "{\"tenantId\":",
        }) {
            mvc.perform(post("/api/user").contentType(MediaType.APPLICATION_JSON).content(invalid))
                    .andExpect(status().isBadRequest())
                    .andExpect(jsonPath("$.message").value("Invalid request body"))
                    .andExpect(jsonPath("$.errorCode").value(31))
                    .andExpect(content().string(not(containsString("TextNode"))))
                    .andExpect(content().string(not(containsString("ObjectNode"))))
                    .andExpect(content().string(not(containsString("Jackson"))))
                    .andExpect(content().string(not(containsString("JSON parse error"))));
        }
    }

    @Test
    void correctlyShapedTenantObjectStillReachesTheController() throws Exception {
        String valid = "{\"email\":\"ok@example.invalid\",\"authority\":\"SIMULATION_ENGINEER\","
                + "\"tenantId\":{\"id\":\"" + TENANT + "\",\"entityType\":\"TENANT\"}}";
        mvc.perform(post("/api/user").contentType(MediaType.APPLICATION_JSON).content(valid))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.email").value("ok@example.invalid"))
                .andExpect(jsonPath("$.tenantId.id").value(TENANT));
    }
}
package com.sconnect.server.controller;

import com.sconnect.rule.engine.api.MailService;
import com.sconnect.server.common.data.User;
import com.sconnect.server.common.data.exception.SconnectErrorCode;
import com.sconnect.server.common.data.exception.SconnectException;
import com.sconnect.server.common.data.id.TenantId;
import com.sconnect.server.common.data.id.UserId;
import com.sconnect.server.common.data.security.Authority;
import com.sconnect.server.dao.entity.EntityService;
import com.sconnect.server.service.entitiy.user.ScUserService;
import com.sconnect.server.service.query.EntityQueryService;
import com.sconnect.server.service.security.model.SecurityUser;
import com.sconnect.server.service.security.model.token.JwtTokenFactory;
import com.sconnect.server.service.security.permission.UserPermissionsService;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.security.authentication.TestingAuthenticationToken;
import org.springframework.security.core.context.SecurityContextHolder;

import java.util.UUID;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.Mockito.mock;

class UserRoleAssignmentTest {
    private static final TenantId TENANT = TenantId.fromUUID(UUID.randomUUID());

    private final UserController controller = new UserController(
            mock(MailService.class),
            mock(UserPermissionsService.class),
            mock(JwtTokenFactory.class),
            mock(ApplicationEventPublisher.class),
            mock(ScUserService.class),
            mock(EntityQueryService.class),
            mock(EntityService.class));

    @AfterEach
    void clearSecurityContext() {
        SecurityContextHolder.clearContext();
    }

    @Test
    void ordinaryUsersAndSystemAdministratorsCannotAssignEngineerRole() {
        for (Authority caller : new Authority[]{Authority.CUSTOMER_USER, Authority.SYS_ADMIN}) {
            authenticate(caller, TENANT);
            assertDenied(engineer(TENANT));
        }
    }

    @Test
    void tenantAdministratorCannotAssignEngineerToAnotherTenant() {
        authenticate(Authority.TENANT_ADMIN, TENANT);
        assertDenied(engineer(TenantId.fromUUID(UUID.randomUUID())));
    }

    private void authenticate(Authority authority, TenantId tenantId) {
        var principal = new SecurityUser(new UserId(UUID.randomUUID()));
        principal.setAuthority(authority);
        principal.setTenantId(tenantId);
        SecurityContextHolder.getContext().setAuthentication(
                new TestingAuthenticationToken(principal, null, authority.name()));
    }

    private void assertDenied(User user) {
        var error = assertThrows(SconnectException.class,
                () -> controller.saveUser(user, false, null, null, null));
        assertEquals(SconnectErrorCode.PERMISSION_DENIED, error.getErrorCode());
    }

    private static User engineer(TenantId tenantId) {
        var user = new User();
        user.setEmail("engineer@example.invalid");
        user.setAuthority(Authority.SIMULATION_ENGINEER);
        user.setTenantId(tenantId);
        return user;
    }
}
package com.sconnect.server.dao.service.validator;

import com.sconnect.server.common.data.User;
import com.sconnect.server.common.data.id.CustomerId;
import com.sconnect.server.common.data.id.EntityId;
import com.sconnect.server.common.data.id.TenantId;
import com.sconnect.server.common.data.security.Authority;
import com.sconnect.server.dao.customer.CustomerDao;
import com.sconnect.server.dao.tenant.TenantService;
import com.sconnect.server.exception.DataValidationException;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.test.util.ReflectionTestUtils;

import java.util.UUID;

import static org.junit.jupiter.api.Assertions.assertDoesNotThrow;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.verifyNoInteractions;
import static org.mockito.Mockito.when;

class SimulationEngineerValidatorTest {
    private static final TenantId TENANT = TenantId.fromUUID(UUID.randomUUID());
    private static final TenantId OTHER_TENANT = TenantId.fromUUID(UUID.randomUUID());

    private final TenantService tenants = mock(TenantService.class);
    private final CustomerDao customers = mock(CustomerDao.class);
    private final TestValidator validator = new TestValidator();

    private static class TestValidator extends UserDataValidator {
        void check(TenantId requestTenant, User user) {
            validateDataImpl(requestTenant, user);
        }
    }

    @BeforeEach
    void setUp() {
        ReflectionTestUtils.setField(validator, "tenantService", tenants);
        ReflectionTestUtils.setField(validator, "customerDao", customers);
        when(tenants.tenantExists(TENANT)).thenReturn(true);
    }

    @Test
    void engineerMustBelongOnlyToTheCurrentTenant() {
        assertDoesNotThrow(() -> validator.check(TENANT, engineer(TENANT)));

        assertThrows(DataValidationException.class, () -> validator.check(TENANT, engineer(OTHER_TENANT)));
        assertThrows(DataValidationException.class, () -> validator.check(TENANT, engineer(TenantId.SYS_TENANT_ID)));

        var withoutTenant = engineer(null);
        assertThrows(DataValidationException.class, () -> validator.check(TENANT, withoutTenant));
        verifyNoInteractions(customers);
    }

    @Test
    void engineerCannotBeAssignedToACustomer() {
        var user = engineer(TENANT);
        user.setCustomerId(new CustomerId(UUID.randomUUID()));
        assertThrows(DataValidationException.class, () -> validator.check(TENANT, user));
        verifyNoInteractions(customers);
    }

    @Test
    void existingRoleValidationRemainsAvailable() {
        var tenantAdmin = user(Authority.TENANT_ADMIN, TENANT);
        tenantAdmin.setCustomerId(new CustomerId(EntityId.NULL_UUID));
        assertDoesNotThrow(() -> validator.check(TENANT, tenantAdmin));

        var sysAdmin = user(Authority.SYS_ADMIN, TenantId.SYS_TENANT_ID);
        sysAdmin.setCustomerId(new CustomerId(EntityId.NULL_UUID));
        assertDoesNotThrow(() -> validator.check(TENANT, sysAdmin));
    }

    private static User engineer(TenantId tenantId) {
        return user(Authority.SIMULATION_ENGINEER, tenantId);
    }

    private static User user(Authority authority, TenantId tenantId) {
        var user = new User();
        user.setEmail("role-check@example.invalid");
        user.setAuthority(authority);
        user.setTenantId(tenantId);
        return user;
    }
}
```

## 工具调用 · `bash`

调用 ID：`call_01_ET_KQLcixU5wF9OBXXckpVK8218`

```text
{
  "description": "Read failure classification tests",
  "command": "cd app/deliverable/core/src/application/src/test/java/com/sconnect/server && cat service/simulation/SimulationClientTest.java && grep -nE \"void |@Test|failureType|CONNECT_TIMEOUT|REQUEST_TIMEOUT|CONNECTION_REFUSED|DNS|NO_ROUTE|INTERRUPTED|101|503|504|TIMEOUT|UNAVAILABLE\" controller/SimulationControllerTest.java | head -80"
}
```

### 实际结果 · `bash` · `call_01_ET_KQLcixU5wF9OBXXckpVK8218`

```text
package com.sconnect.server.service.simulation;

import com.sun.net.httpserver.HttpServer;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

import java.net.InetSocketAddress;
import java.net.ServerSocket;
import java.net.URI;
import java.net.http.HttpTimeoutException;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.concurrent.atomic.AtomicReference;

import static org.junit.jupiter.api.Assertions.*;

class SimulationClientTest {
    private final AtomicReference<String> receivedBody = new AtomicReference<>();
    private final AtomicReference<String> receivedContentType = new AtomicReference<>();
    private HttpServer server;
    private volatile int status;
    private volatile String body;
    private volatile long delayMs;

    @BeforeEach
    void setUp() throws Exception {
        server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        server.createContext("/simulate", exchange -> {
            try (exchange) {
                receivedBody.set(new String(exchange.getRequestBody().readAllBytes(), StandardCharsets.UTF_8));
                receivedContentType.set(exchange.getRequestHeaders().getFirst("Content-Type"));
                if (delayMs > 0) {
                    try {
                        Thread.sleep(delayMs);
                    } catch (InterruptedException e) {
                        Thread.currentThread().interrupt();
                        return;
                    }
                }
                byte[] bytes = body.getBytes(StandardCharsets.UTF_8);
                exchange.sendResponseHeaders(status, bytes.length);
                exchange.getResponseBody().write(bytes);
            }
        });
        server.start();
        status = 200;
        body = "{\"ok\":true}";
        delayMs = 0;
    }

    @AfterEach
    void tearDown() {
        server.stop(0);
    }

    @Test
    void preservesEveryHttpStatusAndBodyInsteadOfCollapsingNon200Results() throws Exception {
        for (int statusCode : new int[]{200, 400, 404, 413, 415, 422, 500, 503}) {
            status = statusCode;
            body = "{\"marker\":" + statusCode + "}";
            var response = client(1000, 1000).run("{\"caseId\":\"two-bus-20kv-v1\"}");
            assertEquals(statusCode, response.statusCode());
            assertEquals(body, response.body());
        }
        assertEquals("{\"caseId\":\"two-bus-20kv-v1\"}", receivedBody.get());
        assertTrue(receivedContentType.get().startsWith("application/json"));
    }

    @Test
    void identifiesTimeoutSeparatelyFromOtherIoFailures() throws Exception {
        delayMs = 500;
        assertThrows(HttpTimeoutException.class, () -> client(1000, 100).run("{}"));

        delayMs = 0;
        int closedPort;
        try (ServerSocket socket = new ServerSocket(0)) {
            closedPort = socket.getLocalPort();
        }
        var unreachable = new SimulationClient(URI.create("http://127.0.0.1:" + closedPort + "/simulate"),
                Duration.ofMillis(500), Duration.ofSeconds(1));
        var unavailable = assertThrows(SimulationClient.UnavailableException.class, () -> unreachable.run("{}"));
        assertInstanceOf(java.net.ConnectException.class, unavailable.getCause());
    }

    @Test
    void totalTimeoutIncludesTheWholeResponseBodyRead() throws Exception {
        byte[] result = "{\"caseId\":\"two-bus-20kv-v1\",\"converged\":true}".getBytes(StandardCharsets.UTF_8);
        server.createContext("/slow-body", exchange -> {
            try (exchange) {
                exchange.getRequestBody().readAllBytes();
                exchange.sendResponseHeaders(200, result.length);
                var output = exchange.getResponseBody();
                output.write(result, 0, 1);
                output.flush();
                try {
                    Thread.sleep(700);
                } catch (InterruptedException e) {
                    Thread.currentThread().interrupt();
                    return;
                }
                output.write(result, 1, result.length - 1);
                output.flush();
            }
        });
        var uri = URI.create("http://127.0.0.1:" + server.getAddress().getPort() + "/slow-body");
        var slowBodyClient = new SimulationClient(uri, Duration.ofMillis(1000), Duration.ofMillis(100));
        long started = System.nanoTime();
        assertThrows(HttpTimeoutException.class, () -> slowBodyClient.run("{}"));
        long elapsedMs = Duration.ofNanos(System.nanoTime() - started).toMillis();
        assertTrue(elapsedMs < 450, "request timeout waited for the delayed body: " + elapsedMs + " ms");
        System.out.println("PASS total response timeout returned in " + elapsedMs + " ms");
    }

    private SimulationClient client(int connectMs, int requestMs) {
        URI uri = URI.create("http://127.0.0.1:" + server.getAddress().getPort() + "/simulate");
        return new SimulationClient(uri, Duration.ofMillis(connectMs), Duration.ofMillis(requestMs));
    }
}
76:    void setup() throws Exception {
120:    void stop() {
147:    private void assertError(ResponseEntity<?> actual, int expectedStatus, String expectedCode, String expectedMessage) {
165:    @Test
166:    void methodSecurityAllowsOnlyTenantBoundEngineerBeforeDispatch() {
190:    @Test
191:    void fixedCaseReturnsPublicShapeDistinctRunIdsAndDefaultLoadFactor() {
215:    @Test
216:    void loadFactorDefaultsAndInclusiveBoundsAreAcceptedAndForwarded() throws Exception {
229:    @Test
230:    void requestAcceptsOnlyKnownObjectAndValidLoadFactor() {
265:    @Test
266:    void enforcesExactly4096RequestBytes() {
281:    @Test
282:    void acceptsOnlyApplicationJsonMediaType() {
295:    @Test
296:    void mapsEveryConfirmedDownstreamBusinessStatusWithoutLeakingDiagnostics() {
303:        assertMapped(503, "{\"error\":{\"message\":\"http://internal.invalid secret-token\"}}",
304:                503, "SIMULATION_UNAVAILABLE", "仿真服务不可用", SimulationRunStatus.SIMULATION_UNAVAILABLE);
316:    private void assertMapped(int downstreamStatus, String downstreamBody,
330:    @Test
331:    void rejectsEveryInvalidHttp200ShapeAsBadResponse() {
372:    @Test
373:    void acceptedSuccessAndFailureAreRecordedWithTrustedIdentityAndTime() {
401:    @Test
402:    void requestTimeoutMapsTo504AndInterruptedRequestRestoresTheInterruptFlag() {
405:        assertError(timedOut, 504, "SIMULATION_TIMEOUT", "请求超时");
406:        assertEquals(SimulationRunStatus.SIMULATION_TIMEOUT, historyDao.all().get(0).status());
411:        assertError(interrupted, 503, "SIMULATION_UNAVAILABLE", "仿真服务不可用");
417:    @Test
418:    void delayedResponseBodyStillHonorsTheTotalRequestTimeout() {
425:        assertError(actual, 504, "SIMULATION_TIMEOUT", "请求超时");
426:        assertEquals(SimulationRunStatus.SIMULATION_TIMEOUT, historyDao.all().get(0).status());
429:    @Test
430:    void historyStorageFailureIsReturnedToTheCallerInsteadOfFakingSuccessOrRetryingTheRun() {
433:            public void save(SimulationHistoryRecord record) {
458:    @Test
459:    void downstreamFailureLogCategoriesStaySeparateWithoutChangingPublicMapping() throws Exception {
460:        assertEquals("CONNECT_TIMEOUT", SimulationController.failureType(new HttpConnectTimeoutException("connect")));
461:        assertEquals("REQUEST_TIMEOUT", SimulationController.failureType(new HttpTimeoutException("request")));
462:        assertEquals("CONNECTION_REFUSED", SimulationController.failureType(
466:        assertEquals("CONNECTION_REFUSED", SimulationController.failureType(
468:        assertEquals("CONNECTION_FAILED", SimulationController.failureType(
470:        assertEquals("DNS_RESOLUTION_FAILED", SimulationController.failureType(
472:        assertEquals("DNS_RESOLUTION_FAILED", SimulationController.failureType(
474:        assertEquals("NO_ROUTE_TO_HOST", SimulationController.failureType(
```

## 工具调用 · `read`

调用 ID：`call_00_gLMiaO3RpeMonFY12MrU5640`

```text
{
  "file_path": "app/deliverable/core/src/application/src/test/java/com/sconnect/server/controller/SimulationControllerTest.java",
  "offset": 395,
  "limit": 83
}
```

### 实际结果 · `read` · `call_00_gLMiaO3RpeMonFY12MrU5640`

```text
<path>/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab/app/deliverable/core/src/application/src/test/java/com/sconnect/server/controller/SimulationControllerTest.java</path>
<type>file</type>
<content>
395:         assertEquals("NOT_CONVERGED", failed.errorCode());
396:         assertEquals(1.5, failed.loadFactor());
397:         assertNull(failed.resultJson());
398:         assertEquals(2, historyDao.all().size());
399:     }
400: 
401:     @Test
402:     void requestTimeoutMapsTo504AndInterruptedRequestRestoresTheInterruptFlag() {
403:         delayMs = 500;
404:         var timedOut = controllerFor(1000, 100).handle(REQUEST.getBytes(StandardCharsets.UTF_8), TENANT, USER);
405:         assertError(timedOut, 504, "SIMULATION_TIMEOUT", "请求超时");
406:         assertEquals(SimulationRunStatus.SIMULATION_TIMEOUT, historyDao.all().get(0).status());
407: 
408:         delayMs = 0;
409:         Thread.currentThread().interrupt();
410:         var interrupted = controller.handle(REQUEST.getBytes(StandardCharsets.UTF_8), TENANT, USER);
411:         assertError(interrupted, 503, "SIMULATION_UNAVAILABLE", "仿真服务不可用");
412:         assertTrue(Thread.currentThread().isInterrupted());
413:         Thread.interrupted();
414:         assertEquals(2, historyDao.all().size());
415:     }
416: 
417:     @Test
418:     void delayedResponseBodyStillHonorsTheTotalRequestTimeout() {
419:         bodyDelayMs = 500;
420:         long started = System.nanoTime();
421:         var actual = controllerFor(1000, 100).handle(REQUEST.getBytes(StandardCharsets.UTF_8), TENANT, USER);
422:         long elapsedMs = java.time.Duration.ofNanos(System.nanoTime() - started).toMillis();
423:         assertTrue(elapsedMs < 450, "controller waited for the delayed body: " + elapsedMs + " ms");
424:         System.out.println("PASS total response timeout returned in " + elapsedMs + " ms");
425:         assertError(actual, 504, "SIMULATION_TIMEOUT", "请求超时");
426:         assertEquals(SimulationRunStatus.SIMULATION_TIMEOUT, historyDao.all().get(0).status());
427:     }
428: 
429:     @Test
430:     void historyStorageFailureIsReturnedToTheCallerInsteadOfFakingSuccessOrRetryingTheRun() {
431:         SimulationHistoryDao unavailable = new SimulationHistoryDao() {
432:             @Override
433:             public void save(SimulationHistoryRecord record) {
434:                 throw new IllegalStateException("history database unavailable");
435:             }
436: 
437:             @Override
438:             public SimulationHistoryRecord findOwned(UUID tenantId, UUID userId, UUID runId) {
439:                 return null;
440:             }
441: 
442:             @Override
443:             public PageData<SimulationHistoryRecord> findOwnedPage(UUID tenantId, UUID userId, int page, int pageSize) {
444:                 throw new UnsupportedOperationException();
445:             }
446:         };
447:         var failingController = new SimulationController(mapper, new SimulationHistoryService(unavailable),
448:                 URI.create("http://127.0.0.1:" + downstream.getAddress().getPort() + "/run"),
449:                 1000, 2000, CLOCK);
450: 
451:         var error = assertThrows(SimulationHistoryPersistenceException.class,
452:                 () -> failingController.handle(REQUEST.getBytes(StandardCharsets.UTF_8), TENANT, USER));
453:         assertEquals(SimulationHistoryPersistenceException.SAFE_MESSAGE, error.getMessage());
454:         assertFalse(error.getMessage().contains("database"));
455:         assertEquals(1, calls, "a persistence failure must not dispatch the calculation again");
456:     }
457: 
458:     @Test
459:     void downstreamFailureLogCategoriesStaySeparateWithoutChangingPublicMapping() throws Exception {
460:         assertEquals("CONNECT_TIMEOUT", SimulationController.failureType(new HttpConnectTimeoutException("connect")));
461:         assertEquals("REQUEST_TIMEOUT", SimulationController.failureType(new HttpTimeoutException("request")));
462:         assertEquals("CONNECTION_REFUSED", SimulationController.failureType(
463:                 new SimulationClient.UnavailableException(new ConnectException("Connection refused"))));
464:         var asynchronousRefusal = new ConnectException();
465:         asynchronousRefusal.initCause(new java.nio.channels.ClosedChannelException());
466:         assertEquals("CONNECTION_REFUSED", SimulationController.failureType(
467:                 new SimulationClient.UnavailableException(asynchronousRefusal)));
468:         assertEquals("CONNECTION_FAILED", SimulationController.failureType(
469:                 new SimulationClient.UnavailableException(new ConnectException("network is unreachable"))));
470:         assertEquals("DNS_RESOLUTION_FAILED", SimulationController.failureType(
471:                 new SimulationClient.UnavailableException(new UnknownHostException("simulation"))));
472:         assertEquals("DNS_RESOLUTION_FAILED", SimulationController.failureType(
473:                 new SimulationClient.UnavailableException(new UnresolvedAddressException())));
474:         assertEquals("NO_ROUTE_TO_HOST", SimulationController.failureType(
475:                 new SimulationClient.UnavailableException(new NoRouteToHostException("No route to host"))));
476:     }
477: }

(End of file - total 477 lines)
</content>
```

## 工具调用 · `bash`

调用 ID：`call_00_2yFPt2IDhTWnFKfyA7Tu5150`

```text
{
  "description": "Check controller test outcome coverage",
  "command": "cd app/deliverable/core/src/application/src/test/java/com/sconnect/server && grep -nE \"UNAVAILABLE|Unavailable|ConnectException|503|504|Timeout|timeout|assertError\" controller/SimulationControllerTest.java"
}
```

### 实际结果 · `bash` · `call_00_2yFPt2IDhTWnFKfyA7Tu5150`

```text
29:import java.net.ConnectException;
34:import java.net.http.HttpConnectTimeoutException;
35:import java.net.http.HttpTimeoutException;
147:    private void assertError(ResponseEntity<?> actual, int expectedStatus, String expectedCode, String expectedMessage) {
253:            assertError(run(invalid), 400, "INVALID_INPUT", "输入参数错误");
255:        assertError(controller.handle(null, TENANT, USER), 400, "INVALID_INPUT", "输入参数错误");
256:        assertError(controller.handle(new byte[]{(byte) 0xC3, (byte) 0x28}, TENANT, USER),
258:        assertError(run("{\"caseId\":\"missing\"}"), 404, "UNKNOWN_CASE", "算例不存在");
259:        assertError(run("{\"caseId\":\"TWO-BUS-20KV-V1\"}"), 404, "UNKNOWN_CASE", "算例不存在");
260:        assertError(run("{\"caseId\":\" " + CASE + "\"}"), 404, "UNKNOWN_CASE", "算例不存在");
276:        assertError(controller.handle(overLimit, TENANT, USER), 413, "PAYLOAD_TOO_LARGE", "请求体过大");
287:            assertError(controller.run(contentType, request, engineer),
303:        assertMapped(503, "{\"error\":{\"message\":\"http://internal.invalid secret-token\"}}",
304:                503, "SIMULATION_UNAVAILABLE", "仿真服务不可用", SimulationRunStatus.SIMULATION_UNAVAILABLE);
321:        assertError(run(REQUEST), coreStatus, code, message);
364:            assertError(actual, 502, "SIMULATION_BAD_RESPONSE", "仿真计算失败");
390:        assertError(run("{\"caseId\":\"" + CASE + "\",\"loadFactor\":1.5}"),
402:    void requestTimeoutMapsTo504AndInterruptedRequestRestoresTheInterruptFlag() {
405:        assertError(timedOut, 504, "SIMULATION_TIMEOUT", "请求超时");
411:        assertError(interrupted, 503, "SIMULATION_UNAVAILABLE", "仿真服务不可用");
418:    void delayedResponseBodyStillHonorsTheTotalRequestTimeout() {
424:        System.out.println("PASS total response timeout returned in " + elapsedMs + " ms");
425:        assertError(actual, 504, "SIMULATION_TIMEOUT", "请求超时");
460:        assertEquals("CONNECT_TIMEOUT", SimulationController.failureType(new HttpConnectTimeoutException("connect")));
461:        assertEquals("REQUEST_TIMEOUT", SimulationController.failureType(new HttpTimeoutException("request")));
463:                new SimulationClient.UnavailableException(new ConnectException("Connection refused"))));
464:        var asynchronousRefusal = new ConnectException();
467:                new SimulationClient.UnavailableException(asynchronousRefusal)));
469:                new SimulationClient.UnavailableException(new ConnectException("network is unreachable"))));
471:                new SimulationClient.UnavailableException(new UnknownHostException("simulation"))));
473:                new SimulationClient.UnavailableException(new UnresolvedAddressException())));
475:                new SimulationClient.UnavailableException(new NoRouteToHostException("No route to host"))));
```

## 工具调用 · `read`

调用 ID：`call_00_FaaTvXvddeTjmoIhwqUH0902`

```text
{
  "file_path": "records/sprint-2/B2/20261218-review-fixes/verify_issue31.py"
}
```

## 工具调用 · `read`

调用 ID：`call_01_cFeA17KOYtmLLBMwCz8E7207`

```text
{
  "file_path": "records/sprint-2/B2/20261218-review-fixes/verify_issue30.py"
}
```

### 实际结果 · `read` · `call_00_FaaTvXvddeTjmoIhwqUH0902`

```text
<path>/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab/records/sprint-2/B2/20261218-review-fixes/verify_issue31.py</path>
<type>file</type>
<content>
1: """Real HTTP regression for class-typing and authorization defects in Issue #31.
2: 
3: No passwords or bearer tokens are printed. DB count requires a disposable database and the local JDBC probe.
4: """
5: import json
6: import os
7: import secrets
8: import subprocess
9: import sys
10: import time
11: from pathlib import Path
12: from urllib.error import HTTPError
13: from urllib.parse import parse_qs, urlsplit
14: from urllib.request import Request, urlopen
15: 
16: BASE = os.environ["CORE_URL"].rstrip("/")
17: ACCOUNTS = json.loads(Path(os.environ["ACCOUNTS_FILE"]).read_text())
18: MISSING = object()
19: 
20: 
21: def http(method, path, body=MISSING, token=None, raw=None, content_type="application/json", accept="application/json"):
22:     headers = {}
23:     if accept:
24:         headers["Accept"] = accept
25:     if content_type:
26:         headers["Content-Type"] = content_type
27:     if token:
28:         headers["X-Authorization"] = "Bearer " + token
29:     if raw is not None:
30:         payload = raw
31:     elif body is MISSING:
32:         payload = None
33:     else:
34:         payload = json.dumps(body, ensure_ascii=False).encode()
35:     try:
36:         with urlopen(Request(BASE + path, data=payload, headers=headers, method=method), timeout=30) as response:
37:             data = response.read()
38:             status = response.status
39:     except HTTPError as error:
40:         data = error.read()
41:         status = error.code
42:     try:
43:         parsed = json.loads(data) if data else None
44:     except (UnicodeDecodeError, json.JSONDecodeError):
45:         parsed = None
46:     return status, parsed, data.decode(errors="replace")
47: 
48: 
49: def expect(label, actual, expected):
50:     if actual != expected:
51:         raise AssertionError(f"{label}: expected {expected!r}, received {actual!r}")
52:     print(f"PASS {label}")
53: 
54: 
55: def login(name):
56:     account = ACCOUNTS[name]
57:     status, body, _ = http("POST", "/api/auth/login", {
58:         "username": account["email"], "password": account["password"],
59:     })
60:     expect(name + " login", status, 200)
61:     return body["token"], account
62: 
63: 
64: def db_user_count():
65:     output = subprocess.check_output([
66:         "java", "-cp", os.environ["POSTGRES_JAR"], os.environ["SQL_PROBE_JAVA"],
67:         os.environ["DB_NAME"], "select count(*) from sc_user",
68:     ], text=True).strip()
69:     return int(output)
70: 
71: 
72: def assert_safe_400(label, result):
73:     status, body, raw = result
74:     if status != 400:
75:         raise AssertionError(f"{label}: expected safe HTTP 400, received status={status}, body={raw}")
76:     expect(label + " fixed message", body.get("message") if isinstance(body, dict) else None, "Invalid request body")
77:     expect(label + " errorCode", body.get("errorCode") if isinstance(body, dict) else None, 31)
78:     lowered = raw.lower()
79:     for marker in ("textnode", "objectnode", "jackson", "exception", "java.", "stack", "trace", "http://"):
80:         if marker in lowered:
81:             raise AssertionError(f"{label}: response leaked {marker!r}: {raw}")
82:     print(f"PASS {label} returned safe HTTP 400 BAD_REQUEST_PARAMS without parser internals")
83: 
84: 
85: tokens, tenant_ids = {}, {}
86: for role in ("sys_admin", "customer_a", "tenant_admin_a", "tenant_admin_b"):
87:     tokens[role], account = login(role)
88:     if "tenant_id" in account:
89:         tenant_ids[role] = account["tenant_id"]
90: tenant_ids["sys_admin"] = ACCOUNTS["tenant_admin_a"]["tenant_id"]
91: before = db_user_count()
92: print(f"BASELINE database user count={before}")
93: 
94: # Each of these payloads reaches message conversion before controller authorization or business validation.
95: other = ACCOUNTS["engineer_b1"]["tenant_id"]
96: malformed = [
97:     ("tenantId UUID string", ("{\"email\":\"bad-string@b2.example.invalid\",\"authority\":\"SIMULATION_ENGINEER\",\"tenantId\":\"" + other + "\"}").encode()),
98:     ("tenantId number", b'{"email":"bad-number@b2.example.invalid","authority":"SIMULATION_ENGINEER","tenantId":123}'),
99:     ("tenantId array", b'{"email":"bad-array@b2.example.invalid","authority":"SIMULATION_ENGINEER","tenantId":[]}'),
100:     ("tenantId object with invalid UUID", b'{"email":"bad-object@b2.example.invalid","authority":"SIMULATION_ENGINEER","tenantId":{"id":"not-a-uuid","entityType":"TENANT"}}'),
101:     ("malformed JSON syntax", b'{"tenantId":'),
102: ]
103: for role in ("customer_a", "tenant_admin_a", "sys_admin"):
104:     for label, raw in malformed:
105:         assert_safe_400(f"{role}: {label}", http("POST", "/api/user?sendActivationMail=false", raw=raw, token=tokens[role]))
106: after_malformed = db_user_count()
107: expect("malformed bodies create no accounts", after_malformed, before)
108: 
109: foreign_tenants = {
110:     "customer_a": ACCOUNTS["engineer_b1"]["tenant_id"],
111:     "tenant_admin_a": ACCOUNTS["engineer_b1"]["tenant_id"],
112:     "tenant_admin_b": ACCOUNTS["engineer_a1"]["tenant_id"],
113:     "sys_admin": ACCOUNTS["engineer_b1"]["tenant_id"],
114: }
115: for role, foreign_tenant in foreign_tenants.items():
116:     payload = {
117:         "email": f"denied-{role}-{int(time.time())}@b2.example.invalid",
118:         "authority": "SIMULATION_ENGINEER",
119:         "tenantId": {"id": foreign_tenant, "entityType": "TENANT"},
120:     }
121:     status, body, raw = http("POST", "/api/user?sendActivationMail=false", payload, token=tokens[role])
122:     if status != 403:
123:         raise AssertionError(f"{role} other tenant: expected403, received {status}: {raw}")
124:     expect(role + " valid foreign tenant object denied", (status, body.get("errorCode")), (403, 20))
125: after_denied = db_user_count()
126: expect("authorization and cross-tenant denials create no accounts", after_denied, before)
127: 
128: suffix = os.environ.get("RUN_TAG", str(int(time.time())))
129: email = f"issue31-same-tenant-{suffix}@b2.example.invalid"
130: status, saved, raw = http("POST", "/api/user?sendActivationMail=false", {
131:     "email": email, "authority": "SIMULATION_ENGINEER",
132: }, token=tokens["tenant_admin_a"])
133: if status != 200:
134:     raise AssertionError(f"same-tenant create: expected200, received {status}: {raw}")
135: expect("owning tenant admin creates engineer without tenantId", status, 200)
136: expect("created user assigned caller tenant", saved["tenantId"]["id"], tenant_ids["tenant_admin_a"])
137: expect("created user authority", saved["authority"], "SIMULATION_ENGINEER")
138: after_create = db_user_count()
139: expect("one accepted request adds one account", after_create, before + 1)
140: 
141: user_id = saved["id"]["id"]
142: status, link, raw = http("GET", f"/api/user/{user_id}/activationLink", token=tokens["tenant_admin_a"], accept="*/*")
143: expect("activation link for new engineer", status, 200)
144: activate_token = parse_qs(urlsplit(link if isinstance(link, str) else raw.strip('"')).query)["activateToken"][0]
145: secret = secrets.token_urlsafe(24) + "1aA!"
146: status, _, raw = http("POST", "/api/noauth/activate?sendActivationMail=false", {
147:     "activateToken": activate_token, "password": secret,
148: })
149: expect("activate new engineer", status, 200)
150: status, session, _ = http("POST", "/api/auth/login", {"username": email, "password": secret})
151: expect("new engineer password login", status, 200)
152: status, profile, _ = http("GET", "/api/auth/user", token=session["token"])
153: expect("new engineer token role", (status, profile.get("authority")), (200, "SIMULATION_ENGINEER"))
154: 
155: explicit_email = f"issue31-own-object-{suffix}@b2.example.invalid"
156: status, saved_explicit, raw = http("POST", "/api/user?sendActivationMail=false", {
157:     "email": explicit_email,
158:     "authority": "SIMULATION_ENGINEER",
159:     "tenantId": {"id": tenant_ids["tenant_admin_a"], "entityType": "TENANT"},
160: }, token=tokens["tenant_admin_a"])
161: if status != 200:
162:     raise AssertionError(f"explicit own tenant object: expected200, received {status}: {raw}")
163: expect("owning tenant admin explicit own tenant object accepted", status, 200)
164: expect("explicit tenant object normalized to caller tenant", saved_explicit["tenantId"]["id"], tenant_ids["tenant_admin_a"])
165: expect("second accepted request adds one account", db_user_count(), before + 2)
166: 
167: print("SUMMARY Issue #31 safe 400, authorization 403, same-tenant creation and account-count checks passed")

(End of file - total 167 lines)
</content>
```

### 实际结果 · `read` · `call_01_cFeA17KOYtmLLBMwCz8E7207`

```text
<path>/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab/records/sprint-2/B2/20261218-review-fixes/verify_issue30.py</path>
<type>file</type>
<content>
1: """Real loopback stop/restart check for Issue #30. The service endpoint remains G0-compliant."""
2: import json
3: import os
4: import subprocess
5: import time
6: from pathlib import Path
7: from urllib.error import HTTPError, URLError
8: from urllib.request import Request, urlopen
9: 
10: BASE = os.environ["CORE_URL"].rstrip("/")
11: S1_PORT = int(os.environ.get("S1_PORT", "18080"))
12: S1_VENV = Path(os.environ["S1_VENV"])
13: S1_ROOT = Path(os.environ["S1_REPO_ROOT"])
14: ACCOUNT = json.loads(Path(os.environ["ACCOUNTS_FILE"]).read_text())["engineer_a1"]
15: 
16: 
17: def request(method, path, body=None, token=None):
18:     headers = {"Accept": "application/json", "Content-Type": "application/json"}
19:     if token:
20:         headers["X-Authorization"] = "Bearer " + token
21:     payload = None if body is None else json.dumps(body).encode()
22:     started = time.monotonic_ns()
23:     try:
24:         with urlopen(Request(BASE + path, data=payload, headers=headers, method=method), timeout=20) as response:
25:             raw = response.read().decode()
26:             status = response.status
27:     except HTTPError as error:
28:         raw = error.read().decode()
29:         status = error.code
30:     return status, json.loads(raw) if raw else None, (time.monotonic_ns() - started) / 1_000_000
31: 
32: 
33: def start_s1():
34:     env = os.environ.copy()
35:     env.update({"PYTHONPATH": str(S1_ROOT), "OPENBLAS_NUM_THREADS": "1"})
36:     process = subprocess.Popen([
37:         str(S1_VENV / "waitress-serve"), f"--listen=127.0.0.1:{S1_PORT}", "--threads=4",
38:         "app.deliverable.productservices.simulation.service:app",
39:     ], cwd=S1_ROOT, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
40:     deadline = time.monotonic() + 30
41:     while time.monotonic() < deadline:
42:         if process.poll() is not None:
43:             raise AssertionError("real S1 exited during startup")
44:         try:
45:             with urlopen(f"http://127.0.0.1:{S1_PORT}/health", timeout=2) as response:
46:                 if response.status == 200:
47:                     return process
48:         except (HTTPError, URLError, TimeoutError):
49:             time.sleep(0.2)
50:     process.terminate()
51:     raise AssertionError("real S1 did not become ready")
52: 
53: 
54: def stop_s1(process):
55:     process.terminate()
56:     try:
57:         process.wait(timeout=10)
58:     except subprocess.TimeoutExpired:
59:         process.kill()
60:         process.wait(timeout=5)
61:     deadline = time.monotonic() + 10
62:     while time.monotonic() < deadline:
63:         try:
64:             urlopen(f"http://127.0.0.1:{S1_PORT}/health", timeout=1)
65:             time.sleep(0.1)
66:         except (HTTPError, URLError, TimeoutError):
67:             return
68:     raise AssertionError("real S1 did not stop")
69: 
70: 
71: status, login, _ = request("POST", "/api/auth/login", {"username": ACCOUNT["email"], "password": ACCOUNT["password"]})
72: assert status == 200, status
73: token = login["token"]
74: case = {"caseId": "two-bus-20kv-v1"}
75: s1 = start_s1()
76: try:
77:     status, body, elapsed = request("POST", "/api/simulation/run", case, token)
78:     assert status == 200, (status, body)
79:     print(f"PASS before stop: HTTP 200 converged={body['converged']} elapsed_ms={elapsed:.2f} runId={body['runId']}")
80: 
81:     stop_s1(s1)
82:     s1 = None
83:     for attempt in (1, 2):
84:         status, body, elapsed = request("POST", "/api/simulation/run", case, token)
85:         assert status == 503 and body == {"error": {"code": "SIMULATION_UNAVAILABLE", "message": "仿真服务不可用"}}, (status, body)
86:         assert elapsed < 1000, f"loopback connection refusal took {elapsed:.1f} ms"
87:         print(f"PASS loopback stopped service request {attempt}: HTTP 503 SIMULATION_UNAVAILABLE elapsed_ms={elapsed:.2f}")
88: 
89:     s1 = start_s1()
90:     status, body, elapsed = request("POST", "/api/simulation/run", case, token)
91:     assert status == 200, (status, body)
92:     print(f"PASS recovered service retry: HTTP 200 converged={body['converged']} elapsed_ms={elapsed:.2f} runId={body['runId']}")
93: finally:
94:     if s1 is not None:
95:         stop_s1(s1)
96: 
97: print("SUMMARY loopback closed port refuses immediately -> G0 503 SIMULATION_UNAVAILABLE, two attempts, then recovery succeeds")

(End of file - total 97 lines)
</content>
```

## 工具调用 · `bash`

调用 ID：`call_00_gvANOWHPZSwhW82dEm206098`

```text
{
  "description": "Check evidence exit codes",
  "command": "cd records/sprint-2/B2/20261218-review-fixes && for f in *.exit; do printf \"%s=%s\\n\" \"$f\" \"$(cat \"$f\")\"; done"
}
```

### 实际结果 · `bash` · `call_00_gvANOWHPZSwhW82dEm206098`

```text
before-red.exit=1
green.exit=0
issue30-loopback.exit=0
issue30-unresponsive.exit=0
module-tests.exit=0
registered-java-suite.exit=0
```

## 工具调用 · `bash`

调用 ID：`call_00_PLC8VO9mFJaJ90cKJnfJ6594`

```text
{
  "description": "Count PASS lines in green evidence",
  "command": "cd records/sprint-2/B2/20261218-review-fixes && grep -c '^PASS' green.txt && grep -c 'PASS' before-red.txt && grep -n \"SUMMARY\" green.txt"
}
```

### 实际结果 · `bash` · `call_00_PLC8VO9mFJaJ90cKJnfJ6594`

```text
66
4
68:SUMMARY Issue #31 safe 400, authorization 403, same-tenant creation and account-count checks passed
```

## 工具调用 · `bash`

调用 ID：`call_00_ubJ34gc7aWHKaPXCVJ3v3786`

```text
{
  "description": "Get key evidence line numbers",
  "command": "cd records/sprint-2/B2/20261218-review-fixes && grep -nE \"malformed bodies create no accounts|valid foreign tenant object denied|creates engineer without tenantId|one accepted request adds one account|new engineer token role|explicit own tenant object accepted|second accepted request adds one account|SUMMARY\" green.txt && grep -n \"BASELINE\" before-red.txt && grep -nE \"CONNECTION_REFUSED|completed\" issue30-loopback-core-log.txt | head -6"
}
```

### 实际结果 · `bash` · `call_00_ubJ34gc7aWHKaPXCVJ3v3786`

```text
51:PASS malformed bodies create no accounts
52:PASS customer_a valid foreign tenant object denied
53:PASS tenant_admin_a valid foreign tenant object denied
54:PASS tenant_admin_b valid foreign tenant object denied
55:PASS sys_admin valid foreign tenant object denied
57:PASS owning tenant admin creates engineer without tenantId
60:PASS one accepted request adds one account
64:PASS new engineer token role
65:PASS owning tenant admin explicit own tenant object accepted
67:PASS second accepted request adds one account
68:SUMMARY Issue #31 safe 400, authorization 403, same-tenant creation and account-count checks passed
5:BASELINE database user count=7
2:c.s.s.controller.SimulationController    : Simulation run completed: runId=3a1803f7-97d1-49be-93b0-e36f914a0fd9, status=200, code=OK
4:c.s.s.controller.SimulationController    : Simulation run downstream failure: runId=891eca3e-f5fd-43ef-b384-67939eb4cb36, failureType=CONNECTION_REFUSED, elapsedMs=1
5:c.s.s.controller.SimulationController    : Simulation run completed: runId=891eca3e-f5fd-43ef-b384-67939eb4cb36, status=503, code=SIMULATION_UNAVAILABLE
7:c.s.s.controller.SimulationController    : Simulation run downstream failure: runId=d26d7682-3da4-4117-b415-f7904c5ad2f8, failureType=CONNECTION_REFUSED, elapsedMs=0
8:c.s.s.controller.SimulationController    : Simulation run completed: runId=d26d7682-3da4-4117-b415-f7904c5ad2f8, status=503, code=SIMULATION_UNAVAILABLE
10:c.s.s.controller.SimulationController    : Simulation run completed: runId=c6643e78-8df6-48b4-bd88-4941604125cb, status=200, code=OK
```

## 助手可见结论

## 需求复核结论

**Issue #31：通过（父证据支持，本机只读未复跑）**

- **(a) 类型错误→安全 4xx**：`BaseController.java:617-618` 将 `HttpMessageNotReadableException`（含 cause）固定映射为 `BAD_REQUEST_PARAMS`/`Invalid request body`；`SconnectErrorResponseHandler.java:136-142` 与 `:193-199` 两个入口同样固定为 400/errorCode=31，不回显 Jackson 细节。父证据：修复前 `before-red.txt:7-8` 为 500 且含 `TextNode`、类加载器；修复后 `green.txt:6-50` 为 5 类错误体 ×3 身份共 45 项安全 400（`verify_issue31.py:72-82` 检查固定消息、errorCode=31 及 `textnode/objectnode/jackson/java./stack/trace` 等泄漏标记）；拒绝后账号仍为 7（`green.txt:51`、`before-red.txt:5`）。
- **(b) 越权与回归**：4 个身份提交各自真实外部租户的合法对象均 403/errorCode=20（`green.txt:52-55`）；同租户省略 `tenantId` 与显式本租户对象均 200、归属调用者租户、激活后真实登录为 `SIMULATION_ENGINEER`，计数 7→8→9（`green.txt:57-67`）。
- **单测/套件**：`BaseControllerExceptionMappingTest` 1、`UnreadableRequestBodyHandlerTest` 2、`UserRoleAssignmentTest` 2、`SimulationEngineerValidatorTest` 3；父跑 `module-tests.txt:259-289` 36/36、BUILD SUCCESS，`registered-java-suite.txt` all suites passed。
- **缺项/非阻断**：malformed 身份未含 `tenant_admin_b`（客户/租户 A 管理员/系统管理员已覆盖）；全局 `handle` 仅判顶层类型（`:136`），包装异常经通用分支或 `/error`（`:104-113`）仍可能回显原文，属本验收路径外残余；"拒绝不建号"仅由真实 HTTP 计数覆盖、无单测直接断言。

**Issue #30：通过，符合 G0，无真实缺陷**

- **映射**：`SimulationClient.java:50-63` 总时限超时与连接超时均抛 `HttpTimeoutException`；`SimulationController.java:178-187` 超时→504 `SIMULATION_TIMEOUT`，其余 `IOException`（拒绝连接/DNS/无路由/一般 I/O）与中断→503。与 `architecture.md:54-55`、`backend-sprint1.md:95-96` 的 G0 一致，未把真实超时改成 503。日志仅固定类型/runId/耗时（`:370-372`），无端点或异常原文。
- **父证据**：回环停真实 S1→两次 503（12.63/6.53ms，`CONNECTION_REFUSED`；`issue30-loopback.txt:2-3`、`issue30-loopback-core-log.txt:4-8`），恢复后 200（`:10`）；不回应地址→两次 504（5509.7/5013.6ms，`REQUEST_TIMEOUT` 5008/5001；`issue30-unresponsive.txt`、`issue30-timeout-core-log.txt`）。
- **缺项/非阻断**：`CONNECT_TIMEOUT`→504、DNS/`NO_ROUTE` 等→503 无真实 HTTP 样本，仅 `failureType` 分类单测（`SimulationControllerTest.java:458-476`）与共用 catch 分支；Docker/Windows 未本机复验，Docker 约 5s 的 504 只见反馈文（`docs/backend-feedback-20261218.md:37,53`），本目录无原始记录；若容器实测为超时，J8 判据需组长更新并补部署网络路径证据；真实 DNS 失败因代理返回 502 缺样本（`README.md:56`）。

**边界**：本机只读复核，未编辑、未运行 Maven/runner/Docker，以上均为父证据或代码静态核对。

## 最终交接

需求复核：Issue #31 安全400、403、合法建号和计数有父证据，未本机复跑；Issue #30 按G0保留超时504、拒绝503，无真实缺陷，Docker/DNS/连接超时缺实网复验。
