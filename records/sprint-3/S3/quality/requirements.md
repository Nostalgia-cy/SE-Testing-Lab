# #68 需求：三节点仿真结果离线质量校验（S3）

## 修订记录

- 初稿（2026-12-23）：误用对称 `default`（A/B 均 1 MW/0.3 Mvar），不满足“同一份不对称输入”要求，外部人工复核判定不合格。
- 本次修订（2026-12-23）：改用归档非对称成功样本 `P`：请求 A=1 MW/0.3 Mvar、B=1.5 MW/0.3 Mvar（`http-extra.txt:48`），HTTP 200 响应 `http-extra.txt:9`，独立参考 `http-extra.txt:50-53` 与 `three_reference.reference(1,.3,1.5,.3)`；6 样本与全部前提/验收条件同步改为 P。首次观察及阻塞记录保留在 `blocker.md`、`operator-status.md`。
- 补正（2026-12-23）：PM 实跑旧检查——三节点旧测试 4 tests OK、部署旧测试 7 tests OK，均属真实求解/两节点回归通过；前者无响应注入、后者仅 two-bus，对冻结 P/M1–M4 记不可比（不记 0/4）。

范围：只做离线校验，不改求解器/生产代码/旧测试/部署/历史证据；写入仅 `records/sprint-3/S3/quality/` 与 `tests/simulation-quality/`。分支 `test/68-simulation-quality`，基线 `77d23d4`。问题：计算收敛时，线路单位错或节点对错，测试能否发现？用同一非对称输入 P 和同一独立参考冻结 6 个响应样本，对照旧检查与新增离线校验。

## 1. 场景与验收条件

1. **先冻结样本表**：6 样本（2 正常 + 4 单点变异）来自同一 P 输入与 P 归档响应，逐条记录样本 ID、仅改变的字段、预期接受/拒绝、预期定位字段/ID/原因；每个变异只改声明字段，样本表先于校验保存。
2. **6 样本判定**：P 原序与“P 请求 `loads=[BUS-B, BUS-A]` + 响应 `buses`/`lines` 数组逆序（仅顺序、数值不变）”应接受；4 个单点变异应拒绝（互换 P 的 A/B 电压、P 线路百分数 ÷100、重复 BUS-A 挤掉 BUS-B、删去 LINE-2）。单条不符或异常不中止其余样本，也不中止同一样本其余检查；有不符时退出码非 0。
3. **按 ID 匹配、顺序无关**：校验三节点响应顶层字段、`caseId="three-bus-20kv-v1"`、`converged is True`、行字段集合与有限数值；按 `id` 对比参考，重复/缺失/多余 ID 单独报出；电压容差 `1e-8 p.u.`，负载率容差 `1e-5` 个百分点。
4. **字段/ID 级定位**：每条拒绝给出具体原因（至少 `field` + `id` + 原因码/说明）；4 个变异均能定位到字段与 ID（4/4），不得只报“结果不符”。
5. **统计口径**：故障检出 = 被正确拒绝的变异样本数 / 4；正常误报 = 被错误拒绝的正常样本数 / 2。新检查预期 4/4、0/2；旧三节点回归已实跑 4/4 通过，但无响应注入，对冻结 P/M1–M4 变异写“不可比（不记 0/4）”，汇总字面 `旧检查: 不可比（变异不可注入，不记 0/4）`，不宣称检出率提高。
6. **独立预期与前提**：期望值只能由 `three_reference.reference(1, .3, 1.5, .3)` 计算，不得取自已归档响应或变异响应；P 归档响应（`http-extra.txt:9`）仅作输入数据。P 参考电压差 `|0.99814117815702 - 0.9970871924852002| = 1.0539856718198015e-3 p.u. > 1e-8`；两条参考负载率 `74.4053671238601%`、`44.287806186312714%` 均非零，满足 M1/M2 前提。
7. **一条离线命令验收**：验收命令定为 `python -B -m unittest discover -s tests/simulation-quality/tests -v`（测试内调用批量 CLI `python -B tests/simulation-quality/check_quality.py`，批量入口也可单独运行；仅标准库，不启动 Flask/HTTP/Docker/数据库/前端）。退出码 0 表示 6/6 符合预期，1 表示任一不符；输出逐样本判定、旧检查列、定位数量与故障/误报统计。shell 已恢复；该验收命令尚未执行（需求阶段不运行测试，由 tester 执行）。
8. **交付表与边界**：`records/sprint-3/S3/quality/` 交付记录含列：原校验覆盖、新增定位能力、故障检出 x/4、正常误报 x/2、未覆盖原因；逐样本列旧检查、新检查与具体原因；用 S1 与 M1–M4 对照展示“数组重排可接受、数值错配要拒绝”；4 个变异样本单列，不算线上缺陷。

## 2. 独立预期来源与参考差距

- **输入与样本**：P 请求 `{"caseId":"three-bus-20kv-v1","loads":[BUS-A(1,.3), BUS-B(1.5,.3)]}`（`http-extra.txt:48`）；P 归档 HTTP 200 响应见 `http-extra.txt:9`。S1 请求 `loads=[BUS-B, BUS-A]`，响应样本在同值 P 基响应上将 `buses`、`lines` 数组各逆序（仅数组顺序、不改数值）；S0 与 4 个变异均以 P 原序、原数组响应为基。
- **独立参考**：本轮实际运行 `three_reference.reference(1,.3,1.5,.3)`，得到 `BUS-SLACK=1.0`、`BUS-A=0.99814117815702`、`BUS-B=0.9970871924852002`、`LINE-1=74.4053671238601`、`LINE-2=44.287806186312714`，与归档误差表 `http-extra.txt:50-53` 一致；容差 1e-8 / 1e-5。
- **P 归档参考-响应差距**（`http-extra.txt:9` vs 参考）：BUS-A 电压差 `2.220446049250313e-16`，BUS-B `3.3306690738754696e-16`，LINE-1 负载率差 `2.5011104298755527e-12`，LINE-2 `4.654054919228656e-12`，均远小于容差，故 S0/S1 应接受。
- **P 变异前提数值**：BUS-A 与 BUS-B 参考电压差 `1.0539856718198015e-3 p.u.`（≈1.054e-3，>>1e-8）；M1 互换后 BUS-A 偏离参考 `1.0539856718194685e-3`、BUS-B 偏离 `1.0539856718200236e-3`，均远超 1e-8。参考负载率 LINE-1 `74.4053671238601%`、LINE-2 `44.287806186312714%` 均非零；M2 ÷100 后为 `0.744053671238576%`、`0.4428780618631737%`，偏差约 `73.6613`、`43.8449` 个百分点，远超 1e-5。
- **环境**：初稿时 `pwsh` 因 `windows-acl workspace grant failed (EPERM mkdir Temp\dsh-acl-locks)` 不可用；本轮 shell 已恢复（Python 3.13.5、HEAD `77d23d4`），已复跑 `three_reference`。旧检查已由 PM 实跑回归通过（见第 3 节）；验收命令尚未执行；首次阻塞记录保留在 `blocker.md`、`operator-status.md`。

## 3. 旧检查核对结论

- **旧三节点测试** `app/deliverable/productservices/simulation/tests/three/test_three.py`：源码核对确认 `test_sweep` 将 `SAMPLES` 各组（含 P=`(1,.3,1.5,.3)`）`loads.reverse()` 后直接 POST 真实 Flask 求解器，按 ID 与 `three_reference` 比对；无响应注入入口，不能喂入冻结/变异响应。另有 `test_invalid`、`test_duplicate_keys_and_tail`、`test_tail_off_matches_original`。
- **旧部署校验** `deploy/check_simulation.py::check_result`：可由 `deploy/tests/test_simulation.py` 注入 `result` 字典（两节点），但 `CASE` 固定 `two-bus-20kv-v1`、参考也是两节点固定值；喂入三节点 P 响应会先因 `caseId` 不符整体拒绝，不构成三节点覆盖，不计检出。
- **逐样本旧检查判定**：S0（P 原序）有效响应未被旧测试断言（不覆盖，仅归档）；S1 仅请求逆序由 `test_sweep` 的 P 子测试覆盖（回归实跑通过），响应数组重排无注入入口（不可比）；M1–M4 一律“不可比”（旧检查只跑真实求解，不能注入）。
- **实际运行结果（PM 在可用 shell 实跑）**：
  - 旧三节点：`.tmp/simulation-env/Scripts/python.exe -B -m unittest discover -s app/deliverable/productservices/simulation/tests/three -v` → `Ran 4 tests, OK`（4.174s；`test_sweep`/`test_invalid`/`test_duplicate_keys_and_tail`/`test_tail_off_matches_original`），属真实求解回归通过；仍无响应注入入口，对冻结 P 与 M1–M4 不可比，不记 0/4。系统 `python` 缺 `pandapower`，无法运行旧测试（环境区分）。
  - 旧部署：system python 实跑 `deploy/tests/test_simulation.py` → `Ran 7 tests, OK`（0.603s）；`check_result` 可注入 `result` dict 但仅 two-bus。将归档 P 三节点响应传入 `check_result` 实际报 `ValueError: Wrong case or solver failed to converge`，证明不覆盖三节点，不能把该拒绝当三节点检出。
  - 结论：**回归通过 ≠ 注入检出**；旧检查对冻结 P/M1–M4 的变异检出与正常误报记“不可比（变异不可注入，不记 0/4）”，不得记 0/4，也不宣称检出率提高。
- **代码审查附注（非实证）**：若真实求解器产出这 4 种故障，旧 `test_sweep` 按 ID 比对会失败（M1/M2 断言失败，M3 重复 BUS-A 触发 `KeyError`，M4 剩余 expected 触发 `assertFalse`）；但失败信息不定位字段/ID，且不能离线运行于冻结样本。故“两者均可检出”的实证交集为空，不报检出率提高。

| 检查 | 原校验覆盖 | 新增定位能力 | 故障检出 x/4 | 正常误报 x/2 | 未覆盖原因 |
|---|---|---|---|---|---|
| 旧三节点 `test_three.py` | 真实求解器逆序 POST + 按 ID 比对参考；回归 `Ran 4 tests, OK`（4/4 通过）；S1 仅请求逆序覆盖，S0 原序未断言 | 无（断言/`KeyError` 不定位字段/ID） | 不可比（不记 0/4） | 不可比（不记 0/4） | 无响应注入入口；对冻结 P/M1–M4 不可比 |
| 旧部署 `check_result` | 仅 two-bus 固定参考（可注入）；回归 `Ran 7 tests, OK`；传入 P 响应报 `ValueError: Wrong case...` | 无 | 不适用（不覆盖三节点） | 不适用（不覆盖三节点） | 不覆盖三节点；不能把其拒绝当三节点检出 |
| 新离线校验 | 冻结 6 样本（P 归档响应 + 4 变异） | 字段 + ID，4/4 | 4/4（预期） | 0/2（预期） | 不做真实求解/HTTP/输入校验等 |

## 4. 不测范围

不改求解器、生产代码、既有测试与部署文件、历史证据；不做 HTTP/容器/数据库/前端/性能/并发/真实服务故障注入，不重跑或改写历史证据，不重复验证 two-bus 已有覆盖与输入非法校验；不把 4 个变异样本当作线上缺陷或求解器缺陷；不证明 `three_reference` 物理建模正确，仅以其为独立 oracle 并核对它与 P 归档响应的差距。

## 5. 给 tester 的冻结断言与给 developer 的最小接口

**冻结断言（tester）**

- 样本表先落地，断言 6 行齐全；每条变异相对 P 基响应只改声明字段（字段级 diff）；S1 相对 S0 响应仅 `buses`/`lines` 数组顺序变化、按 ID 取值完全不变；M1 先断言 P 参考电压差 `1.0539856718198015e-3 > 1e-8`；M2 先断言 P 两条参考负载率均非零。
- S0/S1：`findings == []`，正常通过 2/2；M1–M4：`verdict == reject`，findings 至少覆盖第 6 节要求的 `(field, id, 原因码)`；允许附加 findings，不比对整段中文文案。S1（数组重排）与 M1–M4（数值/ID 错配）构成“重排接受、错配拒绝”对照。
- 整体断言：故障检出 4/4、正常误报 0/2、可定位 4/4；单样本人为失败时其余 5 条仍被评估、进程退出 1；旧三节点回归已实跑 4/4 通过但无响应注入；旧检查列 4 个变异写“不可比”，汇总字面 `旧检查: 不可比（变异不可注入，不记 0/4）`，交付记录不得出现旧检查“0/4”。
- 只用上述一条离线命令验收，不调用真实求解器/网络；runner `--tests` 指针目录为 `tests/simulation-quality/tests`，`tests/simulation-quality/check_quality.py` 在指针目录外，故 green 阶段改实现不改变测试指纹；shell 已恢复，验收命令尚未执行（需求阶段不运行测试）。

**最小实现接口（developer）**

- 位置：仅 `tests/simulation-quality/`；样本表 `tests/simulation-quality/tests/samples.json`（在 runner `--tests` 指针目录 `tests/simulation-quality/tests` 内，随测试指纹冻结；含 P 基响应及出处 `http-extra.txt:9`、6 样本、仅改字段、预期判定与必需定位器）；批量入口 `tests/simulation-quality/check_quality.py`（指针目录外，由 unittest 通过 `python -B tests/simulation-quality/check_quality.py` 调用，也可单独运行）。
- 纯函数 `validate(response: dict) -> list[dict]`：返回 findings，每项 `{field, id, code, reason}`；`field` 如 `buses[].voltagePu` / `lines[].loadingPercent` / `buses[].id` / `lines[].id`；`code` 如 `value_tolerance`、`duplicate_id`、`missing_id`、`row_count`、`schema`；内部不提前返回，收集全部问题。
- 期望值运行时由 `three_reference.reference(1, .3, 1.5, .3)` 计算，容差常量 `1e-8` / `1e-5`；不得从 P 基响应/归档值取期望。
- CLI：逐样本循环，捕获单样本异常并继续；输出每条样本的旧检查覆盖/不可比标注、预期 vs 实际、findings（字段 + ID + 原因）、汇总统计；退出码 0 仅当 6/6 符合预期，否则 1；不写生产代码，不依赖 Flask/Docker/网络，离线标准库即可运行。验收命令以第 1 节第 7 条为准；shell 已恢复，验收命令尚未执行。

## 6. 6 样本表初稿（基于 P）

P 基响应：`http-extra.txt:9`（BUS-SLACK 1.0；BUS-A 0.9981411781570202；BUS-B 0.9970871924852005；LINE-1 74.4053671238576%；LINE-2 44.28780618631737%）。S1 请求 `loads=[BUS-B, BUS-A]`，响应样本仅重排数组顺序（如 buses 逆序为 BUS-B、BUS-A、BUS-SLACK，lines 逆序为 LINE-2、LINE-1，数值不变）；4 个变异均从 S0 的 P 基响应派生，仅改声明字段。

| 样本 ID | 仅改变字段（相对 P 默认请求/基响应） | 预期 | 预期定位（字段；ID；原因） | 旧检查判定 |
|---|---|---|---|---|
| S0-original | 无（P 原序 `loads=[BUS-A(1,.3), BUS-B(1.5,.3)]`、原数组顺序） | 接受 | — | 回归通过（旧测试仅发逆序 P）；原序不覆盖，仅归档 |
| S1-reordered | P 请求 `loads` 顺序 `[BUS-B, BUS-A]`；响应样本仅 `buses`/`lines` 数组逆序（**仅改数组顺序、不改数值**） | 接受 | — | 回归通过（请求逆序覆盖，`test_sweep` 的 P 子测试）；响应数组重排不可比 |
| M1-swap-voltage | `buses` 中 P 的 BUS-A 与 BUS-B 的 `voltagePu` 互换 | 拒绝 | `buses[].voltagePu`；BUS-A、BUS-B；各偏离参考约 1.054e-3 > 1e-8（节点值互换） | 不可比（回归 4/4 通过，无注入） |
| M2-loading-unit | `lines` 中 P 的 LINE-1、LINE-2 的 `loadingPercent` 各 ÷100（74.405→0.744，44.288→0.443） | 拒绝 | `lines[].loadingPercent`；LINE-1、LINE-2；约为参考 1/100，偏差约 73.66/43.84 个百分点 >> 1e-5（单位错） | 不可比（回归 4/4 通过，无注入） |
| M3-duplicate-node | 将 `buses` 中 BUS-B 行的 `id` 改为 BUS-A（仅 1 个 id；仍 3 行） | 拒绝 | `buses[].id`；BUS-A（重复）、BUS-B（缺失）；ID 集合不符 | 不可比（回归 4/4 通过，无注入） |
| M4-drop-line | 删除 `lines` 中 LINE-2 整行（仅行集合；LINE-1 数值正确） | 拒绝 | `lines[].id`；LINE-2（缺失）；行数 1≠2 | 不可比（回归 4/4 通过，无注入） |

说明：S1 仅改数组顺序、不改数值，按 ID 匹配应无 findings，用来与 M1–M4 的数值/集合错配对照。M3 至少须报“BUS-A 重复 + BUS-B 缺失”；因 BUS-B 行被改名为 BUS-A，值校验可能附加报 BUS-A 电压不匹配（BUS-A 行值 0.9970871924852005 vs 参考 0.99814117815702），属允许的附加 finding（仍须拒绝）。M4 至少须报缺失 LINE-2（行数/行集合不符可合并或分开报）。
