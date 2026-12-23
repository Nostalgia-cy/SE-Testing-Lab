# #68 冻结样本表（P 版，先于校验实现保存）

> **修订历史：初稿 default 对称作废 → 本次 P 版修订。** 初稿使用对称 `default`（A/B 均 1 MW/0.3 Mvar，基响应 `http-extra.txt:27`、参考 `http-extra.txt:31-35`），外部人工复核判定“对称不合格”；本次统一改用归档非对称 P 样本（A=1/0.3，B=1.5/0.3；请求 `http-extra.txt:48`、响应 `http-extra.txt:9`、参考 `http-extra.txt:50-53`、`three_reference.reference(1,.3,1.5,.3)`）。初稿本地实跑观察：单测 11 过/1 错（`TemporaryDirectory` 新子目录被沙箱拒写，属测试临时文件写法问题，P 版改为 `SUITE_DIR` 下 `mkstemp` + `finally` 删除）；篡改 CLI 实跑退出码 1 且打印全部 7 个 ID；旧部署测试 7/7 过但仅 two-bus。首次阻塞记录见 `blocker.md`、`operator-status.md`。

- 样本数据：`tests/simulation-quality/tests/samples.json`（顶层 `provenance` + `samples` 6 条，随测试指纹冻结）。
- P 输入与基响应：`caseId=three-bus-20kv-v1`，`loads=[BUS-A(p=1,q=0.3), BUS-B(p=1.5,q=0.3)]`（归档请求 `http-extra.txt:48`，两负荷不对称）；基响应为 `records/sprint-3/S3/20261219/http-extra.txt:9`（HTTP 200，原序原值）。
- 独立预期：测试运行时由 S0 请求解析 A/B 的 P/Q 调 `three_reference.reference(pa,qa,pb,qb)`，并断言等于 `reference(1,.3,1.5,.3)`；归档参考 `http-extra.txt:50-53` 仅作交叉核对，不作 oracle。归档响应与变异响应只作输入。容差：电压 `1e-8 p.u.`、负载率 `1e-5` 个百分点。
- 判定口径：`validate(response, expected=None, voltage_tol=1e-8, loading_tol=1e-5)` 返回 findings（每条 `{field, id, code, reason}`）；按 `id` 匹配、顺序无关；允许附加 findings，不比对中文文案。每条 finding 的 `field`/`id`/`code`/`reason` 均为字符串且 `field`/`code`/`reason` 非空；**必需项 id 非空，附加项允许 id 为空**（如 M4 附加 `row_count`、畸形样本 schema finding）。

| 样本 ID | 仅改变字段/顺序（相对 P 请求与基响应） | 预期 | 预期定位（字段；ID；原因码） | 旧检查判定（实跑事实） | 基响应来源 |
|---|---|---|---|---|---|
| S0-original | 无（P 原序 `loads=[BUS-A(1,.3),BUS-B(1.5,.3)]`、原数组顺序） | 接受（findings=[]） | — | 不覆盖（旧 test_sweep 只发逆序请求；P 原序仅归档） | http-extra.txt:9 |
| S1-reordered | P 请求 `loads=[BUS-B(1.5,.3),BUS-A(1,.3)]`；响应仅 `buses` 逆序为 BUS-B,BUS-A,BUS-SLACK、`lines` 逆序为 LINE-2,LINE-1，数值不变 | 接受（findings=[]） | — | 仅请求逆序回归覆盖（旧 test_sweep 的 P 子测试实跑 Ran 4 tests OK）；响应数组重排不可比；check_result 仅 two-bus | http-extra.txt:9（同值重排） |
| M1-swap-voltage | 仅互换 `buses` 中 P 的 BUS-A 与 BUS-B 的 `voltagePu`（ID/行顺序不变） | 拒绝 | `buses[].voltagePu`；BUS-A、BUS-B；`value_tolerance` | 不可比（旧 test_sweep 只跑真实求解不能注入；check_result 仅 two-bus） | S0 基响应派生 |
| M2-loading-unit | 仅 P 的 LINE-1、LINE-2 的 `lines[].loadingPercent` 各 ÷100（74.405→0.744，44.288→0.443） | 拒绝 | `lines[].loadingPercent`；LINE-1、LINE-2；`value_tolerance` | 不可比（旧 test_sweep 只跑真实求解不能注入；check_result 仅 two-bus） | S0 基响应派生 |
| M3-duplicate-node | 仅将 `buses` 中 BUS-B 行的 `id` 改为 BUS-A（仍 3 行，其余值不变） | 拒绝 | `buses[].id`；BUS-A（`duplicate_id`）、BUS-B（`missing_id`） | 不可比（旧 test_sweep 只跑真实求解不能注入；check_result 仅 two-bus） | S0 基响应派生 |
| M4-drop-line | 仅删除 `lines` 中 LINE-2 整行（`buses` 与 LINE-1 不变） | 拒绝 | `lines[].id`；LINE-2；`missing_id` | 不可比（旧 test_sweep 只跑真实求解不能注入；check_result 仅 two-bus） | S0 基响应派生 |

## 独立参考与前提数值（P）

本会话已实际复跑 `python -B` 下 `three_reference.reference(1,.3,1.5,.3)`，结果与归档误差表 `http-extra.txt:50-53` 一致；测试运行时重新计算 oracle。

| 量 | 参考值（实跑） | P 归档响应（第 9 行） | 归档差 |
|---|---|---|---|
| BUS-SLACK.voltagePu | 1.0 | 1.0 | 0.0 |
| BUS-A.voltagePu | 0.99814117815702 | 0.9981411781570202 | 2.220446049250313e-16 |
| BUS-B.voltagePu | 0.9970871924852002 | 0.9970871924852005 | 3.3306690738754696e-16 |
| LINE-1.loadingPercent | 74.4053671238601 | 74.4053671238576 | 2.5011104298755527e-12 |
| LINE-2.loadingPercent | 44.287806186312714 | 44.28780618631737 | 4.654054919228656e-12 |

- 归档差最大约 `4.7e-12`，远小于容差 `1e-8`/`1e-5`，故 S0/S1 预期接受；S1 仅数组乱序，按 ID 取值与 S0 完全一致。
- 输入非对称：A=(1, .3) 与 B=(1.5, .3) 不同。
- 变异前提：`|ref(BUS-A) − ref(BUS-B)| = 1.0539856718198015e-3 p.u. > 1e-8`，故 M1 互换可检出；`ref(LINE-1)=74.4053671238601%`、`ref(LINE-2)=44.287806186312714%` 均非零，故 M2 ÷100 可检出。
- M1 互换后 BUS-A 偏离参考 `1.0539856718194685e-3`、BUS-B 偏离 `1.0539856718200236e-3` p.u.，均远超 `1e-8`。
- M2 ÷100 后为 `0.744053671238576%`、`0.4428780618631737%`，偏差约 `73.6613`、`43.8449` 个百分点，远超 `1e-5`。
- M3 须报 BUS-A 重复与 BUS-B 缺失（可能附加 BUS-A 值超差：0.9970871924852005 vs 0.99814117815702）；M4 行数 1≠2，须报 LINE-2 缺失（可附加行数不符）。

## 旧检查实跑结论（PM 在可用 shell 执行）

- 旧三节点：`.tmp/simulation-env/Scripts/python.exe -B -m unittest discover -s app/deliverable/productservices/simulation/tests/three -v` → `Ran 4 tests, OK`（4.174s），属真实求解回归；`test_sweep` 只发逆序请求、无响应注入入口，对冻结 P 与 M1–M4 **不可比/未测**。系统 `python` 缺 `pandapower`，无法运行旧三节点测试（环境区分）。
- 旧部署：`python -B -m unittest discover -s deploy/tests -p test_simulation.py -v` → `Ran 7 tests, OK`（0.603s）；`check_result` 可注入 `result` 字典，但仅 two-bus。将 P 归档响应传入实际报 `ValueError: Wrong case or solver failed to converge`，证明不覆盖三节点。
- 结论：回归通过 ≠ 注入检出；旧检查对冻结 P/M1–M4 的变异检出与正常误报记“未测（不可比）”，**不记 0/4**，不宣称检出率提高。

## 边界声明

- **M1–M4 为离线合成变异样本，不是线上缺陷**，也不证明求解器存在缺陷；仅用于验证离线校验的检出与字段/ID 定位能力。
- 测试冻结断言：S0/S1 `findings == []`；M1–M4 拒绝且 findings 含上表必需 `(field, id, code)`；单条不符/异常不中止其余样本；独立预期由运行时 P 输入计算且与归档响应误差在容差内。
- CLI 汇总稳定字面：`故障检出: 4/4`、`正常误报: 0/2`、`可定位: 4/4`、`旧检查: 不可比`（完整行 `旧检查: 不可比（变异不可注入，不记 0/4）`）；不得出现 `旧检查: 0/4`。
