# 测试工程师执行记录（task-3）

- 候选：c88442b；测试环境：Node v24.23.0，工作区根目录 `[U3 审查快照]`。
- 执行时间：2026-12-20（Asia/Shanghai）。
- 精确命令（仅执行一次，未重跑）：

```bash
node --experimental-strip-types --test app/deliverable/webconsole/src/apps/console/tests/simulation-request.test.mjs
```

- 真实退出码：0（shell 实测退出码 0；命令墙钟耗时约 191 ms）。
- 原始 stdout：`review-output/tester-stdout.txt`（Node test 默认 spec 样式输出，未改写；stderr 为空）。

## 计数（来自原始输出的汇总行）

| tests | pass | fail | cancelled | skipped | todo | duration_ms |
|---|---|---|---|---|---|---|
| 18 | 18 | 0 | 0 | 0 | 0 | 113.234083 |

## 覆盖的断言边界

- 三节点请求：仅提交 `caseId` + `loads`，按 ID 匹配响应、不依赖节点/线路顺序；本地拒绝缺负荷、重复负荷、NaN/Infinity/空串/越界 pMw（-0.00001、2.00001、1.50001 边界样例）、qMvar 0.60001、未知字段，且不发起请求。
- 三节点结果：拒绝双节点结果、混入 loadFactor、loads 被改写、重复线路、缺节点等无效结果，不展示部分结果。
- 固定算例倍率：0.5–1.5 边界（0.49999、1.50001、null/false/'1'/Infinity/NaN 拒绝），0.50001 原样透传不舍入；回显倍率不一致或省略时要求默认 1，1.25/1.51/'1'/null 回显判失败。
- 请求契约：`POST /simulation/run`、JSON 体字面量、Content-Type、`responseReturn:'raw'`、`skipErrorHandler`、`timeout:10000`、AbortSignal；成功状态仅接受 200，非法 body/未收敛/重复节点/非数值负载率均失败。
- 错误映射：400/401/403/404/413/415/422/502/503/504 映射为页面状态，不回传服务端文本；422 `NOT_CONVERGED` 映射为 `converged:false`。
- 超时与取消：用 Node `mock.timers` 在 10 s 期限触发 `{error:'timeout'}` 并中止传输；页面 AbortSignal 取消时中止挂起传输（mock 传输，非真实浏览器）。
- 历史：服务端分页参数、两次读取均携带调用方 signal、分页一致性（空页可越过末尾、多余项/错误 totalPages 拒绝）、UUID 大小写不敏感、失败详情不含 result、错误码与状态不匹配拒绝、认证/可见性错误 401/403/404/500 映射、同页双模型及快照校验、三节点详情按 ID 校验与安全失败。

## 未覆盖范围

- 无真实 Core/HTTP 请求、无真实浏览器页面渲染与交互；`requestClient` 全程被 mock，`/simulation/run` 等由内存替身返回。
- 未验证真实求解/收敛、数据库持久化与刷新还原、历史归属/跨租户/换号、真实登录态与凭据、旧记录迁移。
- 未验证真实网络超时/重试、服务端校验、展示层 6 位电压/4 位负载率舍入与越限颜色提示、多结果曲线对比。

## 既有证据区分

- 本报告只对应本次本地 Node 测试执行。
- `records/sprint-3/U3/evidence/browser.txt` 的摘要以及 `request-red`/`request-green` 属既有证据，本次未重跑、未引用为本次结果。
- 结论：该测试是使用 mock 与受控计时器的本地 Node 测试，验证页面请求/结果校验逻辑，不等同于真实 Core/真实浏览器端到端验证。
