# 开发独立评审（task-2 / 候选 c88442b）

范围：仅静态阅读本工作区相关前端 API、类型、4 个 Vue 视图、单测与浏览器脚本；未执行测试、未启动服务、未访问工作区外文件。测试工程师已执行 18/18，本轮不重复。共享 `requestClient`、`authStore`、真实 Core 及旧库均不在本工作区。

## 确认的缺陷

1. **中（条件触发）：历史读取没有页面级超时** — `api/console/simulation.ts:188-207,209-239` 只把 `timeout:10_000` 交给共享客户端并使用调用方 signal；`history.vue:80-91,102-114` 的 loading 只能等请求落定。对比运行路径 `simulation.ts:285-292` 的 10 s deadline，其注释明确说客户端 timeout 不覆盖令牌刷新等待。触发：打开/刷新历史时客户端卡在 401 刷新或网络挂起。影响：列表/详情一直“正在加载”，无超时提示和重试入口（仅卸载时会 abort）。正常 504/ECONNABORTED 映射已实现，但历史超时无单测，浏览器证据只覆盖运行 504。
2. **低：分页校验接受自相矛盾的空页** — `simulation.ts:155` 在 `data=[]` 时无条件放行；page=0、totalElements>0 且 hasNext/totalPages 自洽的响应也会通过，页面显示“当前页没有记录”而不报错，可能掩盖服务端漏行。测试只论证“越过末页的空页”。
3. **低：列表未校验 runId 唯一** — `simulation.ts:117-135,146` 与 `history.vue:162` 的 `:key="item.runId"`；异常响应中的重复 runId 会触发 Vue key 冲突，两行共用同一详情。仅畸形响应触发。

## 兼容风险（待旧记录样例确认，未计为已确认缺陷）

- **固定算例历史详情强制回显 `loadFactor`**：`simulation.ts:170-176` 要求 `result.loadFactor === item.loadFactor`，而运行路径 `249-255` 明确容忍 Sprint 1 形状（请求省略时 result 可省略 loadFactor），页面 `fixed-case.vue:120-122` 却总是显式发送倍率。若旧库两节点成功记录的 result 省略 loadFactor（或 item 缺 caseId/loadFactor），该记录校验失败；又因 `simulation.ts:146,194-195` 全有或全无，单条坏记录会让整页历史显示“读取历史记录失败”，无法还原“旧记录仍读原倍率”。测试夹具均带完整 loadFactor，无旧形状用例。

## 设计观察（非缺陷）

- 历史列表/详情整体校验是安全取向，但错误放大：一条不合约的记录即整页失败（同上）。
- 运行落定即刷新历史到第 1 页并关闭已打开详情（`history.vue:129,73-76`；`index.vue:59`）；切换模型/还原历史会取消在途运行（`fixed-case.vue:107-108`；`index.vue:20-23,25-33`），且不刷新历史——若 Core 已落库，用户需手动刷新才看到该次记录。
- `settled` 在超时/失败时也刷新历史，与“超时后先看历史”的提示一致，属合理行为。

## 静态核对通过（测试未覆盖处经读码确认，不构成缺陷）

- 请求：双模型分离，固定算例只带原字段（省略时不发 loadFactor），三节点只带 `caseId+loads`（`simulation.ts:241-271`）；P/Q 有限、[0,2]/[0,0.6]、A/B 各一次、未知字段拒绝，非法输入不发请求（`75-115`；`fixed-case.vue:110-137`；单测 56-167）。越界由前端拦截而非交给 Core，是设计选择。
- 拓扑：`three-bus-topology.vue:10-29` 按固定节点/线路序列生成，值按 ID 查找，不依赖响应顺序；表格保留数值并 6/4 位格式化（`fixed-case.vue:88-105`；`history.vue:236-251`）。结果校验拒绝缺/重/未知/非有限（`43-61,96-115`；单测 90-103、348-395）。
- 混合历史与还原：列表项不得带 result，失败详情不得带 result，详情按 runId/快照/倍率交叉校验（`simulation.ts:117-178`）；详情只展示 API 记录，还原时才回填表单（`history.vue:213-252`；`index.vue:25-33`），未用当前表单重建历史。
- 模型切换/换号/迟到：`formVersion` 与根节点 `:key="sessionVersion"` 重挂载清空结果并 abort 在途请求（`index.vue:35-43`；`fixed-case.vue:107-108,140-160`）；运行与历史读均以 aborted 守卫丢弃迟到响应；`Promise.race` 超时后忽略后到响应（`simulation.ts:280-333`）。换号中途在途请求未在既有浏览器证据中覆盖。
- 取消与超时：页面 signal→transport abort，deadline 触发 abort 并清理定时器/监听（单测 218-248，mock 计时器/传输）。
- 错误安全：无 `v-html`/`innerHTML`；服务端 message/body 从不渲染，仅渲染静态文案、白名单 status/errorCode/caseId、UUID runId 与已校验数值（`simulation.ts:189-216,310-329`；`fixed-case.vue:245-264`；`history.vue:143-147,208-212`；单测 189-216、307-335）。

## 未验证范围

- `requestClient` 不在工作区：401/403/404/500 映射依赖其“抛错且 `error.response.status`”形状，ECONNABORTED/ETIMEDOUT 与 AbortSignal 传播、令牌刷新挂起均未核实（单测全为 mock；既有浏览器证据仅 200/504）。
- `authStore.sessionVersion` 语义不可核实：换号重置依赖它递增；若令牌刷新也会递增，运行中的仿真可能被中途重置（`index.vue:35-39`）。既有浏览器脚本换号发生在延迟响应结束之后，未覆盖在途请求+换号（`simulation-multicase-live.mjs:159-192`）。
- 真实 Core 的失败历史形状（`status===errorCode`、失败详情无 result）、同租户他用户/跨租户的 403/404 实际返回，均仅用自造夹具覆盖；既有 `records/sprint-3/U3/evidence/browser.txt` 只摘要成功历史与一次运行 504。
- 旧库升级后两节点记录的实际形状与原倍率读取（见兼容风险）。
- 真实网络超时/取消/迟到响应、失败后重试、历史 504 的页面表现；视图层无自动化单测，浏览器脚本证据为候选自产且本轮未复跑。
