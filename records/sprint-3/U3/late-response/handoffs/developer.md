# developer 最终交接

交付 developer.md 与单列负控夹具 fixture/（未改生产源码/未读凭据/未提交）。
- 静态核查：history.vue 的 closeDetail→AbortController.abort、simulation.ts 的 Promise.race、history.vue 的 aborted 守卫三层；当前代码不可让迟到的 A 覆盖 B，需破坏 closeDetail/abort/守卫之一。
- 真实证据：正常 3/3、乱序 3/3 通过；乱序均为 A 已取消（CDP loadingFailed canceled=true / ERR_ABORTED，B 点击后 A 无 response/requestfinished）；A 返回但被忽略 0、A 覆盖 B 0、时序未验证 0；A/B 请求各 1 次，B 最终 DOM 与 Core 一致。
- “A 返回但被忽略”当前真实网络下未观测到，vue 108 守卫是未命中但保留的防线，不能声称已覆盖。
- 负控夹具 broken 模式故意让迟到 A 覆盖 B，同口径检查识别 7 项违规；guarded 对照 0；仅证明断言敏感性，不是产品缺陷/TDD 红灯，不计入真实统计。
- 无真实页面覆盖证据，不改生产代码；仅真实复现后才按 runner red/confirm-red 最小修复。
