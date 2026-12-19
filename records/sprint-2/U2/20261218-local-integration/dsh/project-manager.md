# U2-DSH-20261218-CANDIDATE-REVIEW · 项目经理汇总

任务：候选 171086f 补审查与复测（非重新开发）｜快照：`[U2 复核快照]`｜北京时间 2026-12-18
项目经理：lead（会话 ID `session-f75716fd-b104-4219-aad8-7adf5de3dc94`）

已阅读 `agent-team/evidence_runner.py`：红灯需先过需求、测试哈希冻结、绿测仅接受红灯/重试后运行、交付与终结需三角色清单及绿测通过。本任务是既有候选的补审查，**只读取 runner，不调用 init/red/green/handoff/deliver/finalize**，因此未产生新的 runner 状态，也未制造新红灯。既有原始红灯 `records/sprint-2/U2/20261218-local-integration/evidence/request-red.txt`（7 项中 2 项有效失败）与绿灯 `request-green.txt`（7 项通过）原样保留，mtime 仍为 19:05:33。除 `review-output/` 外无文件更新（`find` 校验）。

## 一、需求交接（requirements，预设 requirements-analyst）

- 角色会话 ID：`b64817c5-737e-42ee-acfc-1da2e8ab5293`
- 产物：[requirements.md](requirements.md)
- 交接：独立对照 contract-v2.md 第 2–5 节及 R09/T09、R10/T10，产出 8 条验收映射（倍率与精度、入口拒绝与边界、真实故障/受控注入与落库、本人历史与 404 等价、服务端分页与排序、UTC、页面与换号、统一候选验收归属）。结论：现有证据全部是本地隔离联调（基线 c049f1f、Core 8f13a3b、求解 2ead691），**171086f 无验证记录**；真实 504 与浏览器受控超时、真实失败详情与受控失败详情必须分开留证。
- 交接给开发/测试：补齐边界与注入证据；在统一候选上复跑 171086f，区分真实/受控、浏览器/直连，核对同毫秒排序、B/C/不存在 404 等价与换号迟到响应。
- 需求角色主要缺口记录：4096/4097 字节、重复键、0.49999/1.50001、413/415、注入 422/502/503/504、明确拒绝 503、非法分页 400、不存在 ID 的 404 原始体、同毫秒排序原始输出、换号迟到响应原始输出；report 引用的截图、api.log、browser.log 等不在快照。

## 二、实现核对（developer，预设 developer）

- 角色会话 ID：`78b1f4f3-be60-4039-993a-f65a32d89fc7`
- 产物：[developer.md](developer.md)
- 交接：独立只读审查快照全部 8 个前端文件（`api/console/simulation.ts`、生成的 `paths.ts`/`client.ts`、`types/simulation.ts`、`fixed-case.vue`、`history.vue`、`index.vue`、单测文件），未执行测试。
- 结论：未发现阻断级缺陷；主路径与契约一致——运行单飞防双击、销毁/超时 abort 并查 `aborted` 丢弃迟到响应、列表/详情新请求先 abort 旧请求、刷新历史回第 0 页并关详情、详情/结果显示当次倍率、错误用静态文案并白名单校验、三条 `/api/simulation` 路由在生成 `paths.ts` 中登记且经生成客户端调用、分页 page 0/20 起、UTC 带 Z 校验并标注、6/4 位显示与 1.0 基准列、倍率不取整不夹取且非法输入本地拦截。
- 低风险发现（待组内定夺）：
  - D1 省略 loadFactor 的成功回包未校验生效倍率（`simulation.ts:204-209,56-66`），缺失/越界仍被接受；页面固定显式传值，影响有限。
  - D2 详情路径用原始 runId、回包比对用 `runId.toLowerCase()`（`simulation.ts:162-167`），大写 UUID 回包可能被误判失败。
  - D3 列表页未核对 `hasNext` 与 page/totalPages/页长一致性（`simulation.ts:85-98`）。
- 快照无法静态验证：`authStore.sessionVersion` 换号重挂载（`index.vue:16`）、`requestClient` 的 422 错误体与超时语义、路由/菜单注册、`paths.ts` 与 171086f 实际 OpenAPI 同步；以及全部服务端项（归属过滤、404 等价、排序、落库、4096 字节、错误码、时限、原精度）。
- 单测边界：只覆盖 API 适配层，不覆盖 `.vue` 组件行为（清表、双击、按钮恢复、超时刷新历史、分页 UI、UTC 展示、6/4 位、空态/错误态、换号迟到响应）。

## 三、测试运行（tester，预设 test-engineer）

- 角色会话 ID：`5593f049-2315-4aab-a3ec-c8d23502502e`
- 产物：[tester.md](tester.md)、原始输出 [tester-stdout.txt](tester-stdout.txt)
- 唯一必跑命令（工作目录根，仅执行一次，未改命令/测试）：
  `node --experimental-strip-types --test app/deliverable/webconsole/src/apps/console/tests/simulation-request.test.mjs`
- 实际结果：退出码 **0**；tests **10** / pass **10** / fail **0** / cancelled 0 / skipped 0 / todo 0；duration_ms 106.926208；node v24.23.0；执行时间 2026-12-18T15:56:33Z（北京时间 23:56:33）。
- 原始输出：18 行，10 条测试全过，无错误输出；测试文件 SHA-256 执行前后一致（`59346a8c…24ae4`）。
- 与既有绿灯对照：原 `request-green.txt` 为 7 项通过；本次 10 项通过，前 7 项同名，新增 3 项为服务端分页/携带调用方 signal、失败详情无 result 与成功记录一致性、认证与可见性错误映射。
- 覆盖：倍率 0.50001 原样入参与回显校验、0.49999/1.50001/null/false/字符串/Infinity/NaN 本地拒绝不发请求、运行请求头/省略倍率/超时/取消、非法成功体、400/401/403/404/413/415/422/502/503/504 状态映射且不透传服务端文案、10s 截止与 dispose 取消、history 分页/详情请求与结构校验。
- 证据缺口：仅为本地前端单测，未执行服务端、浏览器、Docker 或真实 HTTP/数据库/求解器；不证明真实 504、明确拒绝 503、慢正文、注入故障落库、计算精度与容差、4096/4097 与重复键、B/C/不存在 404 等价、默认/非法分页、同毫秒排序、UTC 页面展示、换号迟到响应、双击与按钮恢复。

## 四、复测结论与待组内核对项

复测结论：**本地唯一必跑单测在当前快照通过（10/10，退出码 0）**；静态审查主路径符合契约，存在 D1–D3 低风险校验缺口；未制造新红灯，未改源码/证据。该通过**不等同于候选 171086f 的验收**，也不替代真实 504、受控异常、Docker/浏览器联调与统一候选回归。

待组内核对：
1. 快照 8 个前端文件与候选 171086f 的一致性；统一候选（#27 + 前端 + 生成客户端）上确认两个历史路由声明并复跑 `test_api_contract.py`；同学 4 独立系统回归与组长签核仍缺。
2. 真实 504 证据已保留（暂停求解容器，5097 ms，50→51 条，恢复后 200/52 条）；须与浏览器受控超时/500/延迟分开留证，不可互替。契约 #30 要求的明确拒绝 503、慢正文另测。
3. 需求列出的原始证据缺口（4096/4097、重复键、0.49999/1.50001、413/415、注入 422/502/503/504、非法分页 400、B/C/不存在 404 原始等价体、同毫秒排序、换号迟到响应）需在统一候选环境补齐；report 引用的截图、api.log、browser.log、live-outage-core.txt、versions.txt、openapi.txt 不在本快照。
4. D1–D3 是否修复或明确接受；D2 大写 UUID、D3 hasNext 校验；`sessionVersion` 换号重挂载语义；“历史保留原精度”与详情 6/4 位展示口径；`paths.ts` 与 171086f OpenAPI 同步性。
5. 既有红灯/绿灯仅作历史证据引用，不重新触发；本次 runner 未启动，无新状态可交付。

仅向 `review-output/` 写入 5 个新文件；未修改源码，未安装依赖、启动服务或写真实数据，未提交/推送，未创建 Issue/PR。等待人工审查。
