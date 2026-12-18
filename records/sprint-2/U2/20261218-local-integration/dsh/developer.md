# U2-DSH-20261218-CANDIDATE-REVIEW · 开发只读审查

角色 developer ｜ 预设 developer ｜ 审查对象：候选 171086f（补审查，非重新开发）｜ 角色会话 ID：78b1f4f3-be60-4039-993a-f65a32d89fc7

范围：仅只读本快照 8 个前端文件，结论独立得出；未读 tester 产物、未执行任何测试/服务/安装。依据 contract-v2.md 第 2–5 节与 review-output/requirements.md 的交接要点。

审查文件：app/deliverable/webconsole/src/apps/console/src/api/console/simulation.ts、api/generated/{paths,client}.ts（paths 仅精读 /api/simulation 段）、types/simulation.ts、views/console/simulation/{fixed-case,history,index}.vue、tests/simulation-request.test.mjs（只读）。

## 逐项结论

| 项 | 核对点 | 结论 | 依据 |
|---|---|---|---|
| a1 | 运行请求单飞/双击防重 | 正确：handleRun 同步判 running 并置位，按钮 disabled | fixed-case.vue:86,96,139-146 |
| a2 | 运行迟到响应/销毁 | 正确：销毁 abort；返回后查 aborted；超时由 Promise.race 先决并 abort 传输，迟到响应不落状态 | fixed-case.vue:82-83,102-114；simulation.ts:175-235 |
| a3 | 列表/详情换请求与迟到 | 正确：新请求先 abort 旧请求，await 后查 aborted，旧结果不写 | history.vue:69-88,90-111 |
| a4 | 页面销毁/账号切换清理 | 销毁清理正确（history.vue:126-129）；换号依赖 `:key="authStore.sessionVersion"` 重挂载，store 不在快照 → 无法验证 | index.vue:16；fixed-case.vue:82-83 |
| a5 | 刷新历史回第一页 | 正确：按钮与 refreshVersion 均 loadPage(0)，并关闭详情 | history.vue:125,135,69-72 |
| a6 | 详情用当次倍率 | 正确：详情显示 detail.loadFactor；运行结果显示 result.loadFactor | history.vue:210；fixed-case.vue:176-177 |
| a7 | 失败/超时清旧结果、恢复提交 | 正确：提交即清 result/error，finally 复位 running；超时文案引导先看历史 | fixed-case.vue:88-96,101-114,160-162 |
| a8 | 超时先刷新历史 | 正确：运行结束（含超时）emit settled，父页 refreshVersion++ 触发 loadPage(0) | fixed-case.vue:113；index.vue:21；history.vue:125 |
| b1 | 运行错误映射 | 正确：400/401/403/404/413/415/503/504→静态消息，422 仅 NOT_CONVERGED 判未收敛，502/500/其他→failed | simulation.ts:21-30,215-231；fixed-case.vue:46-56 |
| b2 | 历史错误映射 | 正确：400/401/403/404/504→invalidInput/loginRequired/forbidden/notFound/timeout，500/502/503/其他→failed（安全通用文案） | simulation.ts:110-116,126-135；history.vue:33-40 |
| b3 | 安全输出 | 正确：页面只渲染静态文案与白名单校验后的字段（errorCode 白名单、状态映射）；catch 不拼接响应文本 | simulation.ts:68-83,126-136；history.vue:21-40,214-216；types/simulation.ts:37-46 |
| b4 | 列表/详情各自错误与重试 | 正确：列表“重试列表”；详情“重试详情”（notFound 不给重试）；错误态清空旧数据 | history.vue:78,82-86,140-143,202-205 |
| c1 | 生成路径登记 | 正确：三条路由均已登记；GET history（page/pageSize 可选取值）、GET history/{runId}（params.runId: string）、POST run（body?: string） | paths.ts:5381-5404 |
| c2 | 适配使用生成客户端 | 正确：path/method 为字面量实参，经 apiCall 类型约束传参；query/params/body 与声明一致，无手写不一致 URL | simulation.ts:144-169,193-204；client.ts:85-99,102-151 |
| c3 | Object 返回下的前端校验 | 基本正确：运行成功体校验 caseId/converged/runId/节点与线路固定行数与数值；列表/详情校验摘要、分页计数、归属字段与 result 结构；细节缺口见 D1–D3 | simulation.ts:36-108,204-209；types/simulation.ts:65-70 |
| d1 | 省略与显式 1.0 | 正确：省略时 JSON.stringify 丢弃 loadFactor 键，显式值原样提交 | simulation.ts:178-181；tests/simulation-request.test.mjs:35-60 |
| d2 | 不截断/不夹取/非法输入 | 正确：Number(raw) 后仅有限且 [0.5,1.5] 放行，不取整不夹取；清空→0、NaN、越界均本地拦截并提示，不发 Core | types/simulation.ts:5-11；fixed-case.vue:90-95,123-137,151-155 |
| d3 | 6/4 位显示与基准列 | 正确：电压 6 位、负载率 4 位；基准列取 1.0 独立参考常量（BUS-SLACK 1、BUS-LOAD 0.9991989968543008、LINE-1 30.16272930776694），并标明“基准倍率 1.0” | fixed-case.vue:38-45,63-80,176-177 |
| d4 | 历史精度 | 列表/详情倍率原值不取整（history.vue:170,210）；详情结果按展示规则 6/4 位（history.vue:223,231），若“历史保留原精度”被解释为详情不取整则口径待核对；存储原精度属服务端 | history.vue:223,231 |
| e1 | 分页 | 正确：page 从 0、pageSize=20；上一页/下一页/末页由 page/hasNext/totalPages 驱动；刷新回 0；空记录与空页分态 | history.vue:20,42,75,117-119,145-147,179-184 |
| e2 | UTC 与时区标注 | 正确：校验 createdAt 以 Z 结尾且可解析；列头/详情标“UTC”，按 UTC 时间值显示（去 T/Z，不做本地换算） | simulation.ts:75-77；history.vue:121-123,151,159,211-212 |
| e3 | 本人历史/404 等价 | 客户端不传归属字段，仅由服务端按当前账号返回与 404 判定；前端对 notFound 统一提示“历史记录不存在”，符合安全预期；服务端归属无法在快照验证 | history.vue:38,204；simulation.ts:110-116 |
| e4 | 详情成功/失败结构展示 | 正确：成功显示基本信息+两张表；失败仅显示白名单 errorCode，不显示 result | history.vue:206-235；simulation.ts:100-108 |

## 缺陷与风险

- D1（低）省略 loadFactor 的运行成功体未校验生效倍率：`loadFactor` 可缺省或越界仍被接受（simulation.ts:204-209,56-66），与契约“Core 补入生效 loadFactor”不一致；页面固定传显式倍率，故页面影响有限，仅影响省略路径/适配器复用。建议成功体要求 loadFactor 为 [0.5,1.5] 有限数，省略请求时校验为 1。
- D2（低）详情 runId 大小写不一致：请求路径用原始 runId，回包却要求等于 `runId.toLowerCase()`（simulation.ts:162-167）；契约称 UUID 路径大小写均可。若列表/回包为大写 UUID，详情会被判 failed。统一为大写规范化或不敏感比对。
- D3（低）列表页校验不完整：未核对 hasNext 与 page/totalPages/页长的一致性，未限制 data.length≤pageSize（simulation.ts:85-98）；逻辑不一致的 200 页会被信任，UI 翻页按钮直接采用 hasNext。
- 观察（非缺陷）：除 422 NOT_CONVERGED 外错误只按 HTTP 状态映射，500 GENERAL/HISTORY_RESULT_INVALID、502 BAD_RESPONSE 与未知错误都归通用 failed；页面安全、有重试，但无法区分提示。

## 快照无法验证（服务端/平台）

- authStore 不在快照：sessionVersion 是否随账号切换变化、页面是否真正重挂载并 abort 在途运行/列表/详情，无法静态确认（index.vue:16）。
- requestClient/@vben/request 不在快照：`responseReturn:'raw'`、`skipErrorHandler`、`timeout` 实际语义，以及 422 错误体是否保留为 `error.response.data.error.code`（simulation.ts:215-223）、平台错误体兼容性，均依赖运行时。
- 路由/菜单注册、paths.ts 与 171086f 实际 OpenAPI 是否同步，本快照无证据。
- 服务端项均不可验证：历史归属与 404 等价、排序、UTC 毫秒、落库/不落库、4096 字节、错误码、5s 下游时限、6/4 原值精度。本地联调证据不等同 171086f 验收。

## 单测覆盖边界与待运行时核对

- 单测仅覆盖 API 适配层（request-green.txt 7 项）；未覆盖任何 .vue 组件行为：清旧表、双击、失败恢复按钮、超时后自动刷新历史、分页按钮、UTC 展示、6/4 位与基准列、空态/错误态、列表错误映射、列表校验失败、大写 UUID、省略倍率回包。
- 待 tester 在统一候选运行时核对：换号时迟到运行/列表/详情被忽略；真实 401/403/404/500/503/504 下的文案与重试；真实 422 是否进入“仿真未收敛”；超时 10s 的刷新顺序与恢复提交；分页 20/页、末页、刷新回首页；详情倍率与列表原值；`caseId`/runId 校验在真实回包下不误杀。

## 待组内核对与交接

- 待核对：D1–D3 是否修；`sessionVersion` 语义；快照这 8 个文件与候选 171086f 是否一致（本地证据为 c049f1f+本地改动，不能外推）；“历史保留原精度”的展示口径。
- 给项目经理：静态审查未发现阻断级缺陷，主路径（单飞/清理/换号入口/错误白名单/分页/UTC/倍率）实现与契约一致；3 个低风险校验缺口建议候选修正或明确接受。既有原始红灯(request-red.txt)与绿灯(request-green.txt)保留；本审查只读，不替代 tester 在 171086f 上的独立复测与 API/浏览器原始证据。

角色会话 ID：78b1f4f3-be60-4039-993a-f65a32d89fc7

只读代码审查，未修改源码，未执行测试。
