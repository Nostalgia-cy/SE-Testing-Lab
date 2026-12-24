# #68 三节点仿真结果离线质量校验（S3 · Y 仿真侧）

**状态：runner `ready-for-human`（`finalized=true`），待人工复核。** 本轮在 shell 恢复后用 `evidence_runner.py` 真实完成 `init → requirements → red → confirm-red → green → deliver×3 → finalize`；新检查实跑 **故障检出 4/4、正常误报 0/2、可定位 4/4**，冻结测试 **15/15 通过**。初轮阻塞与操作记录按历史保留在 [blocker.md](blocker.md)、[operator-status.md](operator-status.md)（仅脱敏）；初稿 default 对称静态稿已被外部操作员复核打回，初稿本地留存于 `.tmp/q68`。

- 任务：GitHub #68（Y 仿真侧，离线校验，不改求解器）；分支 `test/68-simulation-quality`；实际 SHA `77d23d4bf939ea5a111ca667f55b61673a2d4786`（`git rev-parse HEAD` 实跑）；基线 77d23d4。
- 环境：Windows；系统 `python` 3.13.5（本轮离线验收/新检查）；旧三节点测试用 `.tmp/simulation-env/Scripts/python.exe`（pandapower 环境）；DSH Agent Teams。模型：DeepSeek（harness 标注 `deepseek-flash`）；任务 ID：#68。
- 耗时（实跑）：runner red 0.928s、green 0.930s；tester 独立同命令复跑 0.504s；旧三节点 4.174s、旧部署 0.603s；本轮恢复后约 7 分钟（21:17–21:24，粗估）。
- 修复轮次：runner `retries=0`；red→confirm-red 后 developer 最小修订 1 次（仅 `check_quality.py` 3 处）再 green；green 后未改交付物。DSH 未执行 Git 提交。

## 提交复核

- 初次静态稿先于有效红灯。Codex 操作员指出对称样本不符合 #68，调整本地 Node 启动路径并恢复原会话。需求与测试角色重新冻结非对称 P，随后开发角色修订旧静态实现。首次有效 red 与 green 使用同一测试指纹。DSH 任务描述中的“人工”指外部操作员反馈，组长人工验收另计。
- 同一批六例中，初稿和修订稿均拒绝 4/4 变异，正常误报由 2/2 降至 0/2。旧仓库校验器另列，不参与该比较。只看 stdout 首段，第二段 tampered 是故意篡改预期并附加异常项的隔离测试，2/7 不符正是此负向测试的预期。
- 操作员独立复跑同命令 15/15（0.494 秒），核对 S0 与归档 P 响应一致。未代写测试或实现，未执行成员 4 独立系统验收。会话见 [索引](sessions/index.json)，过滤私有推理、账号、邮箱与无关 Git 元数据，部分首次终端输出存在编码乱码，以冻结运行的 UTF-8 文件为准。仅上传脱敏可见记录。
- 归档于 2026-12-23。下文为 DSH 执行情况，未提交指 DSH 本身未操作 Git。

## 首次观察与修订

1. 初轮静态稿（session `session-445feae5-6c7f-4d7e-8a92-9ad63b71bee8`）因 `windows-acl` EPERM 全命令未启动，未执行 runner；阻塞原样保留在 `blocker.md`、`operator-status.md`。初稿误用对称 `default`（A/B 均 1/0.3），**Codex 复核判定不合格**。
2. 恢复后用默认初稿实跑：12 测 11 过/1 错（`TemporaryDirectory` 新子目录被沙箱拒写，属测试临时文件问题）；篡改 CLI rc=1 且 7 个 ID 全出；旧部署 7/7；初次系统 Python 缺 pandapower，随后改用项目虚拟环境 4/4 通过。
3. 需求角色修订为归档非对称 **P**（请求 A=1/0.3、B=1.5/0.3，`http-extra.txt:48`；结果 `:9`；参考 `:50-53` / `three_reference.reference(1,.3,1.5,.3)`）；tester 重新冻结 P 样本表与断言（含 `mkstemp` 直写、mock 异常隔离、旧 `check_result` 只读测试）；developer 先只读独立检查。
4. **真实 red**（`evidence/01-red.*`）：15 测 8 失败，S0/S1 被硬编码 default 参考误拒，false_rejects=2/2、CLI rc=1、旧检查汇总仍写“未测”；确认属真实功能失败（非环境/编译）后 `confirm-red`。
5. developer 最小修订：`P_INPUT=(1,.3,1.5,.3)`、`_reference()` 调 `reference(*P_INPUT)`、汇总行改“旧检查: 不可比（变异不可注入，不记 0/4）”。**green**（`evidence/02-green.*`）：15/15 OK（0.930s），tester 同命令独立复跑 15/15 OK 并核对 stdout 一致。

## 一张小表：角色/人工复核改变了什么

| 原来可能漏什么 | 哪个角色发现 | 改了什么 | 同一组样本前后结果 | 仍有哪些限制 |
|---|---|---|---|---|
| 初稿用对称 default 冒充“非对称输入”，两负荷相同 | 外部操作员复核发现；requirements/tester 修订 | 改用归档非对称 P；6 样本、前提、oracle 与断言全部换 P；保留初稿修订记录 | 初稿 default 静态 12 测 11 过/1 临时文件错；P 版 red 15 测 8 失败（误报 2/2）→ 修后 green 15/15，故障 4/4、误报 0/2、定位 4/4 | 仅 P 一个非对称输入、6 个离线样本；不外推全部单位/节点错配 |
| 旧三节点只跑真实求解、不能注入冻结响应；旧部署校验仅 two-bus | requirements 核对；tester 实跑并加只读测试 | 新增离线 `check_quality.py`（按 ID 对照独立 P 参考、字段+ID 定位、批量统计）；不改旧检查/求解器 | 旧三节点回归实跑 4/4 OK、旧部署 7/7 OK；P 传入 `check_result` 报 `ValueError: Wrong case...`；旧检查对变异仍不可比/未测，不记 0/4；新检查 green 4/4、0/2、4/4 | 回归通过≠注入检出；不宣称检出率提高；旧检查无法离线判变异 |
| 初稿批量/定位/临时文件未经真实执行验证 | tester 实跑并补断言；developer 保持隔离与定位 | 临时文件改 `SUITE_DIR` 下 `mkstemp`+`finally`；新增单条异常隔离 mock 测试、篡改不中止测试、旧注入校验测试；修正 P oracle | red 时篡改 CLI rc=1 仍打印全部 6 样本+X-malformed；异常隔离 ok；green 时 M1–M4 各给出 `field/id/code/reason`（4/4），S0/S1 findings=[] | M1–M4 为离线合成变异，不是线上缺陷；未做真实求解/HTTP/Core 下游校验 |

## 交付表（原校验覆盖 / 新增定位 / 检出 / 误报 / 未覆盖原因）

| 检查 | 原校验覆盖 | 新增定位能力 | 故障检出 x/4 | 正常误报 x/2 | 未覆盖原因 |
|---|---|---|---|---|---|
| 旧三节点 `app/deliverable/productservices/simulation/tests/three/test_three.py` | 真实求解器逆序 POST + 按 ID 比对参考；实跑 `Ran 4 tests, OK`（4.174s，回归） | 无（断言/`KeyError`，不定位字段/ID） | **不可比/未测** | **不可比/未测** | 无响应注入入口；P 原序未断言；对冻结 P/M1–M4 不可比，**不记 0/4** |
| 旧部署 `deploy/check_simulation.py::check_result` | 可注入 result dict，但仅 two-bus；实跑 `Ran 7 tests, OK`（0.603s） | 无 | 不适用/未测 | 不适用/未测 | P 响应传入实际报 `ValueError: Wrong case or solver failed to converge`；不覆盖三节点 |
| 新离线 `tests/simulation-quality/check_quality.py` | P 6 样本（归档基响应 + 4 单点变异） | 字段 + ID，实测 **4/4** | **4/4（green 实测）** | **0/2（green 实测）** | 不覆盖真实求解/HTTP/Core 下游/输入非法校验 |

旧检查对 4 个变异记“不可比”，旧三节点回归虽实跑 4/4 通过但不等于注入检出；实证交集为空，**不宣称检出率提高**。4 个变异样本单列，**不是线上缺陷**。

## 6 样本逐条：旧检查、新检查与具体原因（green 实跑）

样本表 [sample-table.md](sample-table.md)；机器数据 `tests/simulation-quality/tests/samples.json`。基响应为归档 P `http-extra.txt:9`，请求 `:48`；独立期望运行时按冻结的 P 输入常量计算，即 `reference(1,.3,1.5,.3)`，与归档参考 `:50-53` 差最大约 `4.7e-12`；容差电压 `1e-8 p.u.`、负载率 `1e-5` 个百分点。

| 样本 | 仅改变 | 旧检查 | 新检查（green 实测） | 具体原因/定位 |
|---|---|---|---|---|
| S0-original | 无（P 原序） | 不覆盖（旧测试只发逆序；P 原序仅归档） | 接受，findings=[] | 按 ID 与 P 参考一致（归档差≤4.7e-12） |
| S1-reordered | P 请求 `[B,A]`；响应 `buses`/`lines` 逆序，数值不变 | 仅请求逆序回归覆盖（旧 `test_sweep` P 子测试实跑 4/4 OK）；响应重排不可比 | 接受，findings=[] | 按 ID 匹配通过（“数组重排可接受”） |
| M1-swap-voltage | 仅互换 BUS-A/BUS-B `voltagePu` | 不可比 | 拒绝 | `buses[].voltagePu`；BUS-A、BUS-B；`value_tolerance`；各偏差 `0.00105399 p.u. > 1e-8` |
| M2-loading-unit | 仅 LINE-1、LINE-2 `loadingPercent` ÷100 | 不可比 | 拒绝 | `lines[].loadingPercent`；LINE-1、LINE-2；`value_tolerance`；偏差 `73.6613`/`43.8449 > 1e-5`（参考值均非零） |
| M3-duplicate-node | 仅 BUS-B 行 id 改 BUS-A（仍 3 行） | 不可比 | 拒绝 | `buses[].id`；BUS-A `duplicate_id`、BUS-B `missing_id`（附加 BUS-A 值超差） |
| M4-drop-line | 仅删除 LINE-2 整行 | 不可比 | 拒绝 | `lines[].id`；LINE-2 `missing_id`（附加 `lines` `row_count` 1≠2） |

旧检查实跑命令与结果：旧三节点 `.tmp/simulation-env/Scripts/python.exe -B -m unittest discover -s app/deliverable/productservices/simulation/tests/three -v` → `Ran 4 tests, OK`（4.174s；系统 python 缺 pandapower 不能跑）；旧部署 `python -B -m unittest discover -s deploy/tests -p test_simulation.py -v` → `Ran 7 tests, OK`（0.603s）。

## 验收与复跑入口

一条离线验收命令（与 runner 命令相同；**green 实测通过**）：

```powershell
python -X utf8 -B -m unittest discover -s tests/simulation-quality/tests -v
```

unittest 结果写 stderr（`Ran 15 tests in 0.511s / OK，runner 总计 0.930s`）；测试内把批量入口 stdout 回显到 stdout（逐样本判定、旧检查列、findings、汇总）。批量入口可单独运行（退出 0 仅当 6/6 符合预期）：

```powershell
python -X utf8 -B tests/simulation-quality/check_quality.py
```

实测输出汇总：`故障检出: 4/4`、`正常误报: 0/2`、`可定位: 4/4`、`旧检查: 不可比（变异不可注入，不记 0/4）`、`不符样本: 0/6`；篡改样本时 rc=1 且继续打印全部样本（含 X-malformed）。runner 命令即上面的 unittest 命令；`--tests tests/simulation-quality/tests`，`check_quality.py` 在指针目录外，green 改实现不改变测试指纹。

## Runner 证据与角色交接

- 证据目录 `records/sprint-3/S3/quality/evidence/`：`state.json`（stage=`ready-for-human`，finalized=true，runs=2，retries=0）、`events.jsonl`、`report.md`、`01-red.{stdout,stderr}.txt`、`02-green.{stdout,stderr}.txt`；`init`/`requirements`/`red`/`confirm-red`/`green`/`deliver`/`finalize` 均真实执行，无拒绝事件。
- 测试指纹（red=green）：`samples.json` `018c713a…`、`test_quality.py` `e2ed2dcc…`；交付哈希：requirements `b51c776c…`、tester 3 文件、developer `check_quality.py` `3451fcca…`（详见 `state.json`）。
- 角色（原子会话；恢复后经 `send_message` 续接）：requirements（`review_requirements`，修订 P/旧检查结论/对齐汇总字面）→ `requirements.md`；tester（`review_tests`，冻结 P 断言/样本表/临时文件修复/异常隔离/旧检查只读测试/独立 green 确认）→ `sample-table.md` + `samples.json` + `test_quality.py`；developer（`review_code`，先只读检查，confirm-red 后最小修订 3 处）→ `check_quality.py`。父子会话 ID 与脱敏导出由外部操作员从 DSH 会话归档提供；本项目目录不保存会话导出。
- 交付清单：`records/sprint-3/S3/quality/manifests/{requirements,tester,developer}.json`（已用于 deliver，哈希一致）。

## 改动文件与范围

- 写入仅 `tests/simulation-quality/`（`check_quality.py`、`tests/samples.json`、`tests/test_quality.py`）与 `records/sprint-3/S3/quality/`（`requirements.md`、`sample-table.md`、`README.md`、`blocker.md`、`operator-status.md`、`manifests/*`、`evidence/*`）。
- 未改生产代码、旧测试、deploy、历史证据；DSH 未执行 Git 提交；`blocker.md`、`operator-status.md` 作为历史保留（账号路径脱敏）。
- **清理提示**：`tests/simulation-quality/` 下有两个空探针目录 `q68probe_epk_opap`、`tmpvuih1u9w`（沙箱 ACL 使会话内无法删除），不在测试指纹/交付清单中，请主机清理；无 `q68_*.json` 临时文件残留。
- 人工复核：确认 P 非对称、旧检查不可比不为 0、red/green 原始输出与交付哈希；会话导出、Git 字节校验、PR 由外部操作员收尾。

## 仍有哪些限制

- 仅验证一个归档非对称输入 P 的 6 个离线样本；M1–M4 为合成变异，不是线上缺陷，不穷尽所有单位/节点错配形式。
- 旧三节点回归 4/4 通过，但不能注入冻结响应，变异检出记不可比/未测（不记 0/4）；旧部署校验仅 two-bus，传入 P 报 wrong case；不宣称检出率提高。
- 新检查不启动真实求解器、HTTP、Docker、数据库、前端，也不检查 Core 下游响应校验；`three_reference` 仅作独立 oracle，未证明其物理建模正确。
- 初轮静态稿/阻塞历史见 `blocker.md`、`operator-status.md`；初稿文件本身由操作员另存 `.tmp/q68`；本目录保留修订记录与实跑证据。
