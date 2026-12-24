# U3-70-LATE-RESPONSE 开发核查：取消与迟到守卫

基线 `77d23d4`，分支 `test/70-history-late-response`。范围：只读
`app/deliverable/webconsole/src/apps/console/src/views/console/simulation/history.vue`（下称 vue）与
`app/deliverable/webconsole/src/apps/console/src/api/console/simulation.ts`（下称 ts），以及
`records/sprint-3/U3/history-review/` 既有证据。未改生产源码、未读凭据、未跑真实页面测试。

## 1. 结论摘要

同一账号先点详情 A、再点详情 B 的路径上，当前代码的三层机制分别保证：

- `AbortController`（vue 55-56、60、99-100、130-133）：每次打开详情先中止上一次详情请求的
  **客户端**信号；关闭详情、翻页/刷新列表、组件销毁也会中止在途请求。它不保证服务端停止处理，只保证客户端取消与 `signal.aborted` 变真。
- `Promise.race`（ts 191-216，尤其 211）：即使传输层不响应取消，`aborted` Promise 也会用
  `signal.reason` 抢先拒绝，让 `withSimulationDeadline` 立即结束，不会在页面上等到超时；超时定时器同时覆盖传输。
- `aborted` 守卫（vue 85、104、108）：`readHistory` 把中止/异常统一转成 `{ error }` 返回而非抛出
  （ts 233-244），所以**守卫是唯一阻止“迟到的 A 写状态”的关卡**：vue 108 在 A 的 `controller.signal.aborted`
  为真时直接 `return`，不写 `detail`/`detailError`/`detailLoading`；vue 104 还阻止迟到请求抢焦点。

静态结论：在“仅点击详情、关闭详情、刷新/翻页”这些真实入口下，打开 B 之前必先执行 vue 95
`closeDetail()`，其中 vue 60 中止 A 的 controller；每个请求只检查自己的 controller（vue 108），
A 的写入因此被挡住。未发现可让“迟到的 A 覆盖已显示的 B”发生的生产代码路径。

## 2. 入口与状态不变量

真实入口（vue 模板）：

- 点 A/B 的“查看运行详情”按钮（vue 165-172）→ `openDetail(item, $event)`（vue 94-115）。
- “关闭详情”（vue 205）→ `dismissDetail`（vue 67-71）→ `closeDetail`（vue 59-65）。
- “重试详情”（vue 211）→ `retryDetail`（vue 117-119）→ `openDetail(selected)`，同样先 `closeDetail`。
- “刷新历史/上一页/下一页/末页”（vue 139、146、188-190）与 `refreshVersion` 监听（vue 129）→ `loadPage`
  （vue 73-92）→ vue 74-75 同时中止列表请求并 `closeDetail()`。
- 组件销毁（vue 130-133）→ 中止列表与详情 controller。
- 详情请求本身：`getSimulationHistoryDetail`（ts 269-285）→ `readHistory`（ts 225-245）→
  `withSimulationDeadline`（ts 191-216）。超时常量 `requestTimeout = 10_000`、`pageDeadline` 符号（ts 26-27）。

不变量：同一时刻至多一个“未被中止”的详情请求，且 `detailRequest` 指向它。理由：`openDetail` 开头无条件
`closeDetail()`（vue 95）先中止旧 controller，再在 vue 99-100 把新 controller 赋给 `detailRequest`；
两者之间没有 `await`。`detail`/`detailError`/`detailLoading` 只由 `closeDetail` 或通过 vue 108 守卫的
请求 continuation 写入；A 的 continuation 若在 B 开始后执行，其 `controller.signal.aborted` 必为真。

## 3. 四类结果：真实网络下能否发生

以下按“同账号、A 在途或已显示时点击 B，之后不再操作”的路径判断；具体发生哪类由 tester 的时序观测确认。

| 结果 | 真实网络下 | 触发条件与源码依据 |
| --- | --- | --- |
| A 已取消 | 可发生，且是 A 未返回时点击 B 的确定性客户端行为 | B 的 `openDetail` 先 `closeDetail` → vue 60 `detailRequest?.abort()`（A 的 controller）。ts 206 注册的 `cancel` 监听同步 `controller.abort(signal.reason)`（ts 198），中止内层传输并让 `aborted` Promise 拒绝（ts 199-205），`Promise.race`（ts 211）以中止原因结束；ts 237-243 转成 `{error}`；vue 108 因 A 的 signal 已中止而返回。浏览器侧请求取消；服务端是否已处理完不由前端决定，也不影响 DOM。 |
| A 返回但被忽略 | 当前真实网络下未观测到（tester 3 次乱序均归入“A 已取消”） | tester 证据：B 点击后 A 在 CDP 为 `loadingFailed canceled=true` / `net::ERR_ABORTED`，无 `response`/`requestfinished`；说明 abort 已在传输层取消 A，A 没有“返回”到可写状态。vue 108 守卫仍是**未命中但保留**的防线：只有当响应已到客户端/`readHistory` 已产出结果、且 A 的 continuation 晚于 abort 执行时才会命中。另一种静态子情形是 A 在 B 点击前已解析并显示、随后被 B 的 vue 95 `closeDetail`（vue 61-64）清空，那属于 B 清理而非守卫忽略。本轮未覆盖守卫命中分支，不能声称已覆盖；需“释放 A 晚于 B 显示”的受控时序才能验证。 |
| A 覆盖 B | 当前代码下不可发生（静态结论） | 要发生需至少破坏一个不变量：vue 95 不先 `closeDetail`、vue 60 不中止旧请求、或去掉 vue 108 守卫。现有代码下 A 的写入必经 vue 108 且此时 `signal.aborted === true`；B 的写入后 A 无法再写 `detail`/`detailError`。若 tester 真实复现最终 DOM 显示 A 而最后点击的是 B，则与静态分析矛盾，应按 runner red/confirm-red 由 PM 确认后再修。 |
| 时序未验证 | 是，属于静态分析之外 | 真实页面最终 DOM 的时刻与身份、A 被取消后服务端是否仍占用资源、传输层取消在 Chromium/Playwright 拦截下的具体表现、Vue 调度与渲染节拍、以及 10s 页面截止与用户取消交叉的情形，均需 tester 实测，不能由本次静态核查代替。 |

补充：A 若在 B 点击前已解析，其 continuation 是点击任务之前的微任务；点击 B 后 vue 95-100 立即清空 A 并
设置 B 加载态，因此最多出现“A 短暂显示后被 B 替换”，不会出现“B 已显示后 A 覆盖”。这一结论依赖浏览器
事件循环的任务/微任务顺序；真实观测仍以 tester 为准。

## 4. 与 tester 真实观察的对应

证据：`records/sprint-3/U3/late-response/observations.json` 与 `outputs/rerun-5.stdout.txt`（真实 28400 页面 + 真实 Core；
A=`ff0aa82f` 双节点 1.5 倍，B=`f746c580` 三节点 BUS-B 1.5/0.5，同账号）。结果：正常对照 3/3 通过；
乱序 3/3 通过，三次均在 attempt 1 归为 **A 已取消**，`A 返回但被忽略` 0、`A 覆盖 B` 0、`时序未验证` 0；
每轮 A/B 请求各 1 次，B 最终 DOM 与 Core 一致，`requests(A=1,B=1)`、`failedChecks=[]`。

| tester 观察 | 对应判定 |
| --- | --- |
| 3 次乱序中 A 均在 CDP 为 `loadingFailed canceled=true` / `net::ERR_ABORTED`，B 点击后 A 无 `response`/`requestfinished`；`holdCaptured=200`、`releaseOutcome=fulfill-resolved`，最终详情稳定为 B | A 已取消；对应 vue 60 的 `detailRequest?.abort()` 经 ts 198-211 取消传输并结束请求，与静态预期一致；非缺陷 |
| `A 返回但被忽略` 计数 0 | 本轮真实网络下未观测到该结果；abort 在传输层已取消 A，vue 108 守卫未命中、仍保留为后续时序的防线，不能声称该分支已被覆盖 |
| `A 覆盖 B` 计数 0；最终 DOM 显示 B 的 runId/模型/参数，无 A 旧内容 | 未复现覆盖；与 §3 静态结论（当前代码不可发生）一致 |
| `时序未验证` 计数 0；A/B 各 1 次请求、B 与 Core 一致 | 本轮时序有效，非“无法判定”；但“迟到的 A 响应已到达后被 108 守卫忽略”的时序仍未验证 |

负控夹具仍单列于 `records/sprint-3/U3/late-response/fixture/`：它只证明同口径断言能识别“迟到 A 覆盖已显示的 B”
的错误 DOM，不是真实页面缺陷，不是 TDD 红灯，不计入 tester 的通过/失败统计。真实页面未复现覆盖，故本次**不改生产代码**
（未改 `history.vue`）；若后续出现“最后点击 B 却显示 A”的真实证据，再按 runner red/confirm-red 由 PM 确认后最小修复。

## 5. 隔离负控夹具（fixture only）

位置：`records/sprint-3/U3/late-response/fixture/`。

- `late-response-fixture.html`：纯本地小页面，不访问真实页面/Core/凭据。`?mode=broken`（默认）故意去掉
  取消与守卫，点击 A 后 40ms 点击 B：B（120ms）先显示，A（500ms）迟到并覆盖详情，最终 DOM 显示 A；
  `?mode=guarded` 为带 `AbortController` 与 aborted 守卫的对照实现。
- `check-negative-control.mjs`：本地 Chromium 中按与真实页面最终 DOM 断言同口径检查——运行详情
  region 的“运行编号/算例/负载倍率”必须为 B，加载提示结束，且不出现 A 的 runId/算例/节点。
- `check-output.txt`：原始输出与退出码。运行命令：
  `node records/sprint-3/U3/late-response/fixture/check-negative-control.mjs`

结果（退出码 0）：`mode=broken` 先显示 B、随后最终为 A 的 runId/算例，识别到 7 项违规，输出
`NEGATIVE CONTROL DETECTED`；`mode=guarded` 最终为 B，0 项违规。退出码 0 表示“负控识别成功且对照通过”。
**该夹具只证明同口径断言能识别“迟到 A 覆盖 B”的错误 DOM；它不是真实页面缺陷，不是 TDD 红灯，也未修改
生产代码或删守卫。**

## 6. 是否建议改生产代码

默认不改：当前无真实页面覆盖证据，静态分析也未发现可触发“A 覆盖 B”的路径。修复触发条件：
tester 在真实页面复现最终 DOM 覆盖，且 PM 明确通知走 runner red/confirm-red；届时再对
`history.vue` 做最小修复（例如为详情请求引入递增令牌并在写入前校验，或保持现有 abort+守卫语义的等价加固），
用同一 tester 命令复测；在此之前不改守卫、不制造红灯。本次未改任何生产源码。
