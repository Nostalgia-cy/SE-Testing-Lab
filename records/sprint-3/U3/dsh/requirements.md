# U3 候选评审 · 需求符合性（R11/T11、R12/T12）

- 候选：c88442b（工作区无 Git 元数据，未核对提交号）；依据：docs/sprint-3-simulation.md:11-12、24-27。
- 方式：只读前端源码、测试与既有证据摘要；未执行测试、未启动服务、未联网。证据均为既有摘要，不是本次重跑。

## 逐条结论

1. **双模型兼容、双节点默认与倍率：满足（前端层）**
   - 模型与请求：src/types/simulation.ts:1-7；src/api/console/simulation.ts:241-258（倍率范围 types:9-16，越界/非数字本地拒绝 245-247）。
   - 默认 1.0、仅双节点显示倍率与基准列：fixed-case.vue:32-48、69-72、120-125、169-184。
   - 断言：tests/simulation-request.test.mjs:105-167（不取整、回显不一致拒绝、默认省略 loadFactor）。request-green.txt:19-22 为 18 通过；request-red.txt:1-3、21-22 为先失败 3 项（runThreeBus 未实现）。

2. **三节点默认、仅改 P、仅改 Q、同时改、边界、越界：部分**
   - 默认 1/0.3 与独立输入：fixed-case.vue:74-83、185-218；范围校验 110-112、127-137；快照校验 simulation.ts:75-94、260-271；单测 test:56-88。
   - 既有浏览器摘要 browser.txt:1-2；脚本 simulation-multicase-live.mjs:81-126 覆盖默认、仅改 P(100-105)、P+Q 相对默认同时改(106-109)、边界(121-125)、越界(114-120)。
   - 缺口：无“从默认出发仅改 Q”的单独运行（106-109 在 P=1.5 基础上改 Q）；三节点越界仅证前端拦截，Core 的 400 与不写历史不可在本工作区验证。

3. **按 ID 映射、固定拓扑、A/B 不互换：部分**
   - 结果按 ID 集合校验、顺序不限：simulation.ts:43-61、96-115；拓扑按 ID 取数并固定 BUS-SLACK→LINE-1→BUS-A→LINE-2→BUS-B：three-bus-topology.vue:10-29；显示 6/4 位：fixed-case.vue:88-105、three-bus-topology.vue:14、23、history.vue:239-249。
   - 乱序响应按 ID 通过：test:37-67、368-395；live:90-97 对固定期望值断言。
   - 未验证：独立参考值来源/误差（文档 37 行，同学 4 职责）不在工作区，不能据摘要确认“独立计算对照”。

4. **切换模型清空旧结果、在途响应：满足（代码与既有摘要）**
   - formVersion 重建并清恢复态：index.vue:20-33、51-60；销毁中止请求、忽略迟到结果：fixed-case.vue:107-108、140-160；拓扑仅三节点渲染 fixed-case.vue:279；live:85-86、150-186；browser.txt:5。
   - 备注：在途取消时不发 settled，历史不自动刷新（fixed-case.vue:159），需手动刷新。

5. **混合历史、刷新、按记录还原：满足（前端）**
   - 两模型形状严格校验：simulation.ts:117-178；混合分页 test:348-366；刷新重拉第 0 页 history.vue:129；详情输入/结果与“载入本次记录” history.vue:213-253；index.vue:25-33；还原不重新提交 live:128-148；browser.txt:3。
   - 刷新后为手动载入，非自动恢复；符合“从本人历史还原”的可用解释。

6. **旧记录与失败记录：部分**
   - 失败详情无 result、errorCode 等于 status 且限已知码：simulation.ts:117-135、159-178；显示输入+错误码并可还原：history.vue:214-233；test:307-323；失败输入回填 fixed-case.vue:69-86、253-258。
   - 旧双节点记录按 loadFactor 显示/还原：history.vue:174-177、223-225。
   - 风险：校验要求旧记录 item 必带 loadFactor、result.loadFactor 与之一致（simulation.ts:123、170-176），并要求 Core 省略而非置 null（simulation.ts:123、125）；若旧库数据缺 loadFactor 或输出 null，整页/详情判 failed。空库建表、升级、旧记录数量与归属不在工作区，未验证。

7. **越权、超时、失败重试、换号：部分**
   - 401/403/404/504 映射与安全文案：simulation.ts:180-206，history.vue:37-44、144-147、209-212（列表/详情重试，404 不重试）；运行错误映射：simulation.ts:28-37、310-329，fixed-case.vue:57-67、243-252；test:189-216、325-335。
   - 运行 10s 页面截止与中止：simulation.ts:26、280-292、309；test:218-248。
   - 超时后重试：browser.txt:4；live:150-157 为注入 504，不是真实网络挂起或 10s 截止。
   - 换号：index.vue:35-43 按会话版本重置模型/历史并重建组件；live:187-191、browser.txt:5 仅证“同浏览器换号”，脚本未体现同租户他人/跨租户关系（只断言 a2 无历史、无该 runId）。
   - 缺口：历史列表/详情无页面级截止，依赖共享客户端 timeout 与 504/网络码映射（simulation.ts:209-239），且历史超时/网络错误无单测（test:258-335 未含 504/超时）；租户隔离属 Core，未验证。

8. **本次证据边界与未验证范围：未验证（执行层）**
   - 证据仅为摘要：request-green/red 为 node:test 输出；browser.txt 仅 5 行 PASS，无命令、提交、时间戳、原始输出；live 依赖的截图与 browser-responses.json 不在 records（live:110-112、137、194）。
   - 工作区缺 Core、simulation-contract-v2.md、`#/api/request` 实现（client.ts:16 引用），故 Core 400/不写历史、快照持久化、迁移、租户隔离、真实浏览器渲染与独立数值对照均不可证明。
   - 选做项（越限提示、曲线对比）未实现，非 R11/R12 必做（文档 14 行）。

## 建议测试工程师补测

- 从默认出发“仅改 Q”；真实网络超时与 10s 页面截止；旧库升级后的旧记录、失败记录；同租户其他用户与跨租户；并保留原始输出、截图及账号租户关系说明。
