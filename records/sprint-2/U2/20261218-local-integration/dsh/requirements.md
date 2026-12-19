# U2-DSH-20261218-CANDIDATE-REVIEW · 需求验收对照

角色 requirements ｜ 预设 requirements-analyst ｜ 审查对象：候选 171086f 补审查复测（非重新开发）
依据：contract-v2.md 第 2–5 节与 R09/T09、R10/T10；records/sprint-2/U2/README.md、20261218-local-integration/report.md。

> 证据范围：全部为本地隔离联调（report：前端基线 c049f1f+本地 U2 改动、Core 8f13a3b、求解 2ead691），不是对统一候选 171086f 的验收。下表"已覆盖"仅指该本地范围。

| # | 验收点 | 可观察判据 | 现有证据状态 | 证据缺口 / 待核对 |
|---|---|---|---|---|
| 1 | 倍率数值与精度 | 省略与 1.0 等价；0.5/1.25/1.5 与契约表比：BUS-LOAD ≤1e-8、LINE-1 ≤1e-5、BUS-SLACK=1.0；不截断、不夹取；页面电压 6 位、负载率 4 位，历史保留原精度 | 部分覆盖（本地） | 已有：api-responses.json 五次运行与详情（省略/1.0 数值一致，0.5/1.25/1.5 均在容差内），live-outage-responses.json recoveredRun；request-green.txt 页面 0.50001 不取整。缺：统一候选复核；API 级"不夹取"极值无原始记录；6/4 位显示与原精度仅 browser.txt 汇总 PASS，本快照无截图 |
| 2 | 入口拒绝与边界 | 0.49999/1.50001、null、布尔、字符串、非有限、未知 case；4096/4097 字节、重复键、尾随与额外字段；413/415；下游调用与历史增量均为 0 | 部分覆盖（本地） | 已有：api-responses.json rejected 中 0.4999/1.5001/null/false/"1.0" 均 400 INVALID_INPUT，report 称拒绝前后总数相同。缺：契约点名的 0.49999/1.50001 未实测；4096/4097、重复键、尾随/额外字段、未知 case 404、413/415 无快照证据；历史增量 0 与"未调用下游"只有文字，无原始前后总数或调用计数 |
| 3 | 真实故障、受控注入与落库 | 真实 504 SIMULATION_TIMEOUT 存失败记录（安全码、无 result），故障中历史可读，恢复后可成功；注入 422/502/503/504 各存失败；明确拒绝 503 与慢正文另测 | 部分覆盖（本地） | 已有：live-outage.txt、live-outage-responses.json——暂停求解容器后 5097ms 返回 504，失败摘要/详情仅安全码无 result，历史 50→51，暂停期间列表 200；恢复后 200、总数 52。缺：该真实故障属超时形态，非明确拒绝 503 或慢正文（契约 #30 要求另测）；注入 422/502/503/504、502 无效成功体、持久化失败 500 均无证据；该 504 不可由受控注入替代 |
| 4 | 本人历史与 404 等价 | A 成功/失败详情仅 A 可读；失败详情只安全错误码无 result；B（同租户）、C（异租户）、不存在 ID 三者响应等价（404 HISTORY_NOT_FOUND 同文案）；401/403；UUID 格式错误 400；结果损坏 500 | 部分覆盖（本地） | 已有：api-responses.json 成功详情内外 runId 一致；hidden 中 same_tenant/other_tenant 均 404 HISTORY_NOT_FOUND"历史记录不存在"；live-outage-responses.json persistedDetail 无 result。缺：不存在 ID 的 404 原始响应未入快照（仅 report）；B/C 与不存在三者逐一对照未留原始体；格式错误 UUID 400、HISTORY_RESULT_INVALID 500、三人列表总数比较无原始证据；report 引用的 api.log 不在快照；401/403 仅 report 文字 |
| 5 | 服务端分页与排序 | page 0 起、默认 20、pageSize 1–100、非法 400 INVALID_INPUT；createdAt 降序+runId 降序；空页/越界页保留真实总数；列表无 result；查询不新增记录 | 部分覆盖（本地） | 已有：api-responses.json pages 为 20+6 条、totalElements 26、pastEnd 空数组且保留 26/2/hasNext=false；live-ties.txt 有同毫秒两组各 5 条。缺：不传参默认值、pageSize=1/100/101、负页码、非整数的 400 无证据；同毫秒排序仅 report 称用 pageSize=1 复核，live-ties.txt 未含顺序；空历史计数 0 无原始响应；查询不写库未单独留证 |
| 6 | UTC 与时间展示 | 列表/详情 createdAt 为 UTC 毫秒的 ISO 8601 UTC（Z）；页面标明显示时区；详情显示当次倍率而非当前输入 | 部分覆盖（本地） | 已有：快照内 createdAt 均带 Z 且为毫秒；详情倍率与运行一致。缺：页面时区标注、详情倍率取值的原始断言不在快照；统一候选复核 |
| 7 | 页面行为与换号 | 提交清旧表并禁重复；失败/超时清旧结果、恢复按钮；10s 等待上限；超时先刷新历史；换号清缓存/详情/结果、取消或忽略迟到响应；受控异常与真实故障分开留证 | 部分覆盖（本地） | 已有：browser.txt 汇总 PASS（受控超时清结果并真实恢复、同浏览器延迟真实详情后换号仍空历史、双击仅一次、详情与分页）。缺：只有汇总行，无逐条原始输出；10s 截止、失败后恢复按钮、各路径清理、详情显示当次倍率需在统一候选复跑原始留证；report 引用的 browser.log 与截图不在快照 |
| 8 | 统一候选验收归属 | 组内统一候选（#27+前端）复跑契约测试通过；同学 4 独立回归；组长核对签核；本地通过不作为候选验收 | 未覆盖 | api-contract.txt 10 项仅为本机通过；report 明说统一候选独立系统回归、部署与最终验收仍待补齐；171086f 上两个历史路由是否已声明、契约测试是否复跑、独立回归结果均无记录 |

## 证据边界

- 红灯保留：request-red.txt 为 Sprint 1 基线上两条有效失败（请求遗漏 loadFactor、非法值进入请求），request-green.txt 为同组 7 项全过；本次补审查不复现红灯，也不以本地绿灯代替候选验收。
- 真实与受控不可互替：真实 504 与真实失败详情来自暂停求解容器（live-outage.txt、live-outage-responses.json）；真实成功/失败详情见 api-responses.json、live-outage-responses.json；受控仅为浏览器注入超时/500/延迟（仅 browser.txt 汇总）与页面单测（request-green.txt）。browser.txt 的受控超时不是真实 504。
- 快照缺口：report 引用的 history-success.png、history-failure-live.png、history-failure-controlled.png、api.log、browser.log、live-outage-core.txt、versions.txt、openapi.txt 等不在本快照；本文件只依据在场文件下结论，其余交由测试角色在统一候选上复跑核实。
- 候选 171086f 在本快照中没有任何验证记录；本地证据的版本与本任务审查对象不同，不能外推。

## 交接要点

- 开发：补 4096/4097、重复键、0.49999/1.50001、413/415、注入 422/502/503/504、明确拒绝 503、非法分页与 404 等价的原始证据；统一候选补路由并复跑契约。
- 测试：独立库复跑 171086f，区分真实/受控、浏览器/直连，核对同毫秒排序、三人 404 等价与换号迟到响应。

仅只读对照，未执行测试命令。

角色会话 ID：b64817c5-737e-42ee-acfc-1da2e8ab5293
