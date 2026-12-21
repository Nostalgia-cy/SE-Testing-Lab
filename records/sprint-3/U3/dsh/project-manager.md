# 项目经理评审汇总（U3-DSH-20261220-CANDIDATE-REVIEW）

- 候选：c88442b。工作区无 `.git`，无法独立核对提交号；评审对象是本工作区前端快照（`app/deliverable/webconsole` 与 `app/script/test/ui`）。
- 范围：只读源码、测试与 `records/sprint-3/U3/evidence` 既有摘要；只在 `review-output` 写入。未改源码/测试/记录，未启动服务、联网、提交或发送 GitHub 消息。未运行 `evidence_runner.py`（无已初始化状态，且本次为评审而非 TDD 开发）；该 runner 只是本地证据/阶段门，**不是 DSH 硬隔离**，其存在不扩大本次证据范围。

## 实际子会话与分派

| 子会话 | agent_preset | 共享任务（均已完成） | 产物与范围 |
|---|---|---|---|
| requirements | requirements-analyst | task-1 | `review-output/requirements.md`：按 R11/T11、R12/T12 核对双模型、P/Q 边界、拓扑、历史还原与验证边界 |
| developer | developer | task-2 | `review-output/developer.md`：独立静态审查请求、按 ID 拓扑、混合历史、模型切换、超时与迟到响应 |
| tester | test-engineer | task-3 | `review-output/tester-stdout.txt`（原始 stdout）、`review-output/tester.md`（命令、计数、边界）；仅执行测试一次 |

## 本次实测结果

- 命令：`node --experimental-strip-types --test app/deliverable/webconsole/src/apps/console/tests/simulation-request.test.mjs`
- 退出码 0；tests=18，pass=18，fail=0，cancelled/skipped/todo=0，duration_ms=113.234083（墙钟约 191 ms）。原始输出见 `review-output/tester-stdout.txt`。
- 性质：本地 Node 测试，`requestClient` 被 mock，超时用 `mock.timers` 受控触发；证明请求/结果校验、错误映射、分页/详情校验与页面超时逻辑，**不等于真实 Core、真实浏览器、数据库/租户或旧库升级验证**。

## 既有证据（本次未重跑，原文件保留）

- `records/sprint-3/U3/evidence/request-red.txt`：先失败 3 项（`runThreeBus is not a function`），18 项中 15 通过；`request-green.txt`：18 项通过。保留为先失败后复测记录，不当作本次结果。
- `records/sprint-3/U3/evidence/browser.txt`：5 条 PASS 摘要，无原始命令/响应/截图。对应脚本 `simulation-multicase-live.mjs` 用路由注入 504 模拟**浏览器受控超时**，正常路径才调用真实 Core；不能把该条等同于真实网络超时或 Core 故障。脚本依赖的账号/证据目录及截图、响应文件不在工作区，本次未复跑。

## 角色发现（项目经理核对源码后的汇总）

1. **请求/拓扑主路径通过静态核对**：双模型请求隔离，三节点只发 `caseId+loads`，P∈[0,2]、Q∈[0,0.6] 且 A/B 各一次；非法输入不发请求；结果按 ID 集合校验，固定拓扑 BUS-SLACK→LINE-1→BUS-A→LINE-2→BUS-B 取值，不依赖响应顺序；6/4 位显示与混合历史还原实现存在（`simulation.ts:43-115,241-271`；`three-bus-topology.vue:10-29`；`history.vue:213-253`；`fixed-case.vue:88-105`）。
2. **中（条件触发）：历史读取无页面级超时**。列表/详情只把 10 s 交给共享客户端，没有运行路径那样的页面 deadline；若客户端卡在令牌刷新或网络挂起，loading 不会落定，也无超时重试（`simulation.ts:188-239`；`history.vue:80-91,102-114`；对照 `simulation.ts:285-292`）。真实共享客户端不在工作区，触发条件未实测。
3. **低：分页空页自洽性校验有缺口**。`simulation.ts:155` 在 `data=[]` 时直接放行，可接受“totalElements>0 但首页为空”的矛盾响应，页面显示“当前页没有记录”；单测只覆盖合法越末页空页。
4. **低：历史列表未校验 runId 唯一**。异常响应重复 runId 会与 `history.vue:162` 的 `:key` 冲突；仅畸形响应触发。
5. **兼容风险待旧记录样例确认**：固定算例历史项强制要求 `loadFactor`，详情要求 `result.loadFactor===item.loadFactor`（`simulation.ts:123,170-176`）。运行路径允许旧形状省略倍率（`249-255`），若旧库成功记录省略或返回 null，单条记录会使整页/详情失败，需按升级后样例验证“旧记录仍读原倍率”。空库建表、升级、旧记录数量/归属不在工作区。
6. **模型切换、超时与换号**：模型切换/还原通过 `formVersion` 重建组件并 abort 在途请求（`index.vue:20-33,51-60`；`fixed-case.vue:107-108,140-160`）；运行 10 s deadline 与取消有单测（`simulation.ts:280-333`；测试 218-248）。既有换号脚本只证同浏览器换号后无历史，且换号发生在延迟响应释放之后，**未证换号时在途迟到响应**；`authStore.sessionVersion` 语义不可核实。
7. **测试编号证据缺口**：T11 缺“从默认出发仅改 Q”的单独运行（既有脚本是在 P=1.5 基础上改 Q，见 `simulation-multicase-live.mjs:100-109`）；A/B 不互换的独立参考值/误差不在工作区。T12 缺真实 Core 的 400 不写历史、同租户其他用户/跨租户权限、失败记录真实形状及历史超时的独立证据。三节点越界仅证前端拦截而非 Core 返回 400。

## 结论与建议

前端候选在请求校验、按 ID 拓扑、混合历史还原、模型切换/运行超时主路径与测试断言一致，18 项本地测试通过；但存在 1 项条件触发中等级缺陷、2 项低风险校验缺口和旧记录兼容风险，且真实 Core、真实浏览器、租户隔离与旧库升级证据不足。**本工作区不足以判定 T11/T12 整体验收通过**。建议补测并留原始证据：默认出发仅改 Q、真实网络超时与历史卡住场景、升级后旧双节点记录（含失败记录）、同租户他人/跨租户、换号时在途请求，以及独立参考值对照；再决定是否修复历史 deadline、空页/重复 runId 校验。
