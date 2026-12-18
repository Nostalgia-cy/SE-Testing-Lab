# 2026-12-18 联验反馈：建号反序列化与停服超时分类

本文记录组长在最新 `main`（`c049f1f`）验收后建立的两个后端相关 Issue 及排查结果。验证使用隔离 PostgreSQL、真实 core HTTP 和真实账号；完整原始输出见 [反馈修复验收记录](../records/sprint-2/B2/20261218-review-fixes/README.md)。

## Issue #31：建号 `tenantId` 类型错误

### 复现与原因

客户用户真实登录后调用 `POST /api/user?sendActivationMail=false`，把 `tenantId` 误传为另一租户的 UUID **字符串**。修复前实际得到 HTTP 500，响应 `message` 直接包含 `TextNode cannot be cast to ObjectNode`、Jackson 包名、类加载器和加载器地址，`errorCode=2`。这是消息转换/反序列化错误，发生在进入 `UserController.saveUser` 的权限与业务校验之前。

两条异常处理路径都需要分类：控制器继承的 `BaseController.handleException` 把未知异常折叠为 `GENERAL`；全局 `SconnectErrorResponseHandler` 的通用错误路径也会使用原始异常文本。只改控制器业务判断无法覆盖反序列化阶段。

### 修复后的分层契约

| 阶段 | 样例 | 结果 |
|---|---|---|
| 请求解析/类型转换 | `tenantId` 为 UUID 字符串、数字、数组、缺少/非法 `id` 的对象，或 JSON 语法错误 | **400**，平台错误体 `errorCode=31 BAD_REQUEST_PARAMS`，固定消息 `Invalid request body`；不含类名、解析位置或异常文本 |
| 已认证但无建号权限 | 客户或系统管理员提交类型正确的工程师对象 | **403**，`errorCode=20 PERMISSION_DENIED` |
| 类型正确但跨租户 | 租户 A 管理员把类型正确的 `tenantId` 对象指向租户 B | **403**，无新增账号 |
| 同租户合法建号 | 本租户管理员省略 `tenantId`，或显式提交本租户合法对象 | **200**；账号归属调用者租户，可激活并真实登录为 `SIMULATION_ENGINEER` |

物理数据库 `sc_user` 在测试库中的计数为：初始 7；15 个错误请求（5 种错误体 × 客户、租户 A 管理员、系统管理员）后仍 7；四次类型正确的越权请求后仍 7；一次合法建号后 8；再提交显式本租户对象后 9。拒绝请求不会产生影子账号。

实现涉及 `BaseController` 和 `SconnectErrorResponseHandler` 两层固定映射，并由 `BaseControllerExceptionMappingTest`、`UnreadableRequestBodyHandlerTest` 与真实 HTTP 回归覆盖。该规则适用于 malformed/unreadable 请求体；业务字段校验仍由原控制器和 validator 返回各自的 400/403，不把所有客户端错误混成同一分支。

## Issue #30：停服后返回 504 还是 503

### 实测差异

| 场景 | 首次/两次结果 | 耗时 | 脱敏日志分类 | 与 G0 |
|---|---:|---:|---|---|
| 真实 S1 在回环端口正常运行 | 200 收敛 | 约 610 ms（含首次调用） | 正常完成 | 符合 |
| 仅停止真实 S1，端口关闭（TCP RST/拒绝连接） | 连续两次 **503 `SIMULATION_UNAVAILABLE`** | 12.63 ms、6.53 ms | `CONNECTION_REFUSED`，内部约 1 ms、0 ms | 符合“连接被拒/不可用→503” |
| 恢复真实 S1，同 core 立即重试 | **200** 收敛 | 67.31 ms | 正常完成 | 符合恢复重试 |
| 隔离 core 指向不回应的网络地址（连接期间无响应，模拟停服后丢包） | 连续两次 **504 `SIMULATION_TIMEOUT`** | HTTP 侧 5509.7 ms、5013.6 ms；core 内部 5008 ms、5001 ms | `REQUEST_TIMEOUT` | 符合“连接或请求超时→504” |

组长/同学 5 在 Docker 停 `simulation` 后收到两次约 5 秒的 504，与上表“关闭端口立即拒绝→503”不同，却与“地址不再响应、总时限到达→504”的实测一致。容器停止后网络路径可能丢弃 SYN 或挂起连接，不能预先断言一定收到 RST；应以实际失败类型为准。

### 保留 G0 映射并增强内部诊断

- 拒绝连接（`ConnectException`，JDK 异步客户端在回环关闭时可能为无 message 且 cause 为 `ClosedChannelException`）→ 503 `SIMULATION_UNAVAILABLE`。
- 无法解析主机（`UnknownHostException` / `UnresolvedAddressException`）→ 503 `SIMULATION_UNAVAILABLE`。
- 无路由（`NoRouteToHostException`）或其他一般 I/O → 503 `SIMULATION_UNAVAILABLE`。
- 连接超时（`HttpConnectTimeoutException`）或整体请求超时（`HttpTimeoutException` / 5 秒总时限）→ 504 `SIMULATION_TIMEOUT`。本轮不把真实 504 改写成 503。

`SimulationClient` 现在保留非超时 I/O 的原因链；`SimulationController` 只向服务日志写固定的失败分类，不输出端点、用户/租户、凭证或原始异常正文，例如：

```text
Simulation run downstream failure: runId=<uuid>, failureType=CONNECTION_REFUSED, elapsedMs=1
Simulation run downstream failure: runId=<uuid>, failureType=REQUEST_TIMEOUT, elapsedMs=5008
```

这样部署和系统测试可按 runId 区分拒绝连接、解析失败、连接/请求超时和普通 I/O，同时对外错误码不变。Issue #30 无需为迎合停服预期将 504 改成 503；若 Docker 实测确为超时，应由组长更新 J8 判据并由部署同学补充实际网络路径证据。本机没有复跑最终 Docker 环境，不能用回环实验替代同学 5 的容器级复验。

## 验证范围

最终后端模块测试在本分支 37 项中覆盖请求体安全 400、角色/租户拒绝、深层 cause、失败分类及既有仿真/历史回归；真实 HTTP 证据包括 Issue #31 的错误类型、403、正常建号/激活/登录和数据库计数，以及 Issue #30 的真实停服/恢复与不回应地址超时。DSH 四角色独立复跑当次 24 项通过并指出非阻断边界，主任务随后完成深层 cause 和 ConnectException timeout 加固并复跑 37 项，详见[DSH 归档](../records/sprint-2/B2/20261218-review-fixes/dsh/README.md)。暂未完成最终 Docker/Windows 部署复验与页面人工复测，相关结论仍标为待同学5和组长确认。
