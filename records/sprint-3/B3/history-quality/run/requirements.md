# B3-HQ-DSH-20261223 历史接口契约校验需求冻结

范围：只改 `tests/performance/run_perf.py` 的 `validate_history_response`（:153）与 `main` 的 PERF-02 流程（:291/:302/:316/:335 附近），新增离线测试，必要时更新 `tests/performance/README.md` 的 PERF-02 说明。只读依据：`tests/performance/run_perf.py`、`docs/architecture.md`、`docs/backend-sprint2.md`、`docs/simulation-contract-v2.md`、Core `SimulationHistoryController`/`SimulationHistoryService`/`JdbcSimulationHistoryDao`、`tests/e2e/verify_t2_contract.py`、`tests/e2e/test_history_order.py`、`tests/security/check_runtime_security.py`、旧 PERF 记录。真实契约要点：`page=0` 起、`pageSize` 1–100，返回 `data`/`totalElements`/`totalPages`/`hasNext`；空库与超末页均 `data=[]`，超末页保留真实总数和页数。

## 1. 签名、判定顺序与 reason 码

```python
def validate_history_response(
    status: int, text: str, expected_total: int | None, page: int = 0
) -> tuple[bool, str, int | None]:
```

- 前三个参数与三元组返回不变；`page` 为可选第 4 参数（默认 0），现有三参调用合法。初始/阶段/末次请求的都是 `page=0`，保持默认或显式传 `page=0` 均可。
- `page` 不校验，只有 `page == 0` 才判“空首页”；非首页（如 `page=2`）空页不得判坏。`rows_exceed_total` 对任意页生效（合法响应任意页都不会超总数）。
- 不校验 `totalPages`/`hasNext`/`pageSize` 一致性、排序、行字段/内容；不要求 `len(data) == total`，也不要求首页行数等于 total。
- 返回的 `total`：`http_`/`parse_`/`total_*` 失败为 `None`；`bad_data`/`empty_first_page`/`rows_exceed_total`/`total_changed` 返回已确认合法的总数 int；`ok` 返回总数 int。

**检查顺序（组合错误按此优先，命中即返回）**

| 序 | 条件 | 返回 `(ok, reason, total)` |
|---|---|---|
| 1 | `status != 200` | `(False, f"http_{status}", None)` |
| 2 | `json.loads` 失败，或取 `totalElements` 抛异常（响应非对象、缺字段） | `(False, f"parse_{type(exc).__name__}", None)`（沿用旧行为） |
| 3a | `totalElements` 为 bool（`true`/`false` 均含） | `(False, "total_bool", None)` |
| 3b | `totalElements` 为 str | `(False, "total_string", None)` |
| 3c | `totalElements` 非 int（float 3.0/3.5、null、对象、数组等） | `(False, "total_not_int", None)` |
| 3d | `totalElements` 为 int 且 `< 0` | `(False, "total_negative", None)` |
| 4 | `data` 不是 list（缺失/None/对象等） | `(False, "bad_data", total)`（沿用旧行为与顺序） |
| 5 | `page == 0` 且 `total > 0` 且 `len(data) == 0` | `(False, "empty_first_page", total)` |
| 6 | `len(data) > total` | `(False, "rows_exceed_total", total)` |
| 7 | `expected_total is not None` 且 `total != expected_total` | `(False, "total_changed", total)`（沿用） |
| 8 | 其余 | `(True, "ok", total)`（沿用） |

实现要点：先取原始值，再做严格类型判断（`isinstance(total, bool)` → bool；`isinstance(total, str)` → str；`type(total) is not int` → 非 int；之后才可比较 `< 0`）。禁止用 `int(...)` 强转后再判，否则 `int(True)=1`、`int("3")=3`、`int(3.5)=3`、`int(-1)=-1` 会漏判。组合优先级示例：bool+data 非数组→`total_bool`；合法 total+data 非数组+expected 不同→`bad_data`；首页空页+total 与 expected 不同→`empty_first_page`；首页行数超总数+total 与 expected 不同→`rows_exceed_total`；合法结构+总数不同→`total_changed`。

## 2. 离线样本（9 个必选 + 1 个边界；断言三元组精确相等）

行对象统一用最小合法成功摘要（`errorCode` 省略；校验函数不得检查行内容）：
`R1 = {"runId":"00000000-0000-4000-8000-000000000001","caseId":"two-bus-20kv-v1","loadFactor":1.25,"createdAt":"2026-12-18T08:00:00Z","status":"SUCCESS"}`；`R2` 仅 `runId` 末位为 `2`。以下 JSON 中 `R1`/`R2` 按此对象展开，`status` 均为 200。

| # | 场景 | 响应 JSON | expected_total | page | 预期 `(ok, reason, total)` | 旧实现 |
|---|---|---|---|---|---|---|
| 1 | 合法空库 | `{"data":[],"totalElements":0,"totalPages":0,"hasNext":false}` | 0 | 0 | `(True, "ok", 0)` | 已满足（回归） |
| 2 | 合法非空首页，total 3 只给 1 行（pageSize=1） | `{"data":[R1],"totalElements":3,"totalPages":3,"hasNext":true}` | 3 | 0 | `(True, "ok", 3)` | 已满足（回归） |
| 3 | total 为布尔 | `{"data":[R1],"totalElements":true,"totalPages":1,"hasNext":false}` | None | 0 | `(False, "total_bool", None)` | 误判 ok（红） |
| 4 | total 为字符串 | `{"data":[R1],"totalElements":"3","totalPages":1,"hasNext":false}` | None | 0 | `(False, "total_string", None)` | 误判 ok（红） |
| 5 | total 为负数 | `{"data":[],"totalElements":-1,"totalPages":0,"hasNext":false}` | None | 0 | `(False, "total_negative", None)` | 误判 ok（红） |
| 6 | total 为小数 | `{"data":[R1],"totalElements":3.5,"totalPages":1,"hasNext":false}` | None | 0 | `(False, "total_not_int", None)` | 误判 ok（红） |
| 7 | total>0 而首页空 | `{"data":[],"totalElements":3,"totalPages":1,"hasNext":false}` | 3 | 0 | `(False, "empty_first_page", 3)` | 误判 ok（红） |
| 8 | 首页行数大于总数 | `{"data":[R1,R2],"totalElements":1,"totalPages":1,"hasNext":false}` | 1 | 0 | `(False, "rows_exceed_total", 1)` | 误判 ok（红） |
| 9 | total 与 expected 不同（已有保护） | `{"data":[R1],"totalElements":4,"totalPages":4,"hasNext":true}` | 3 | 0 | `(False, "total_changed", 4)` | 已满足（回归） |
| 10 | 越末空页（边界） | `{"data":[],"totalElements":3,"totalPages":3,"hasNext":false}` | 3 | 2 | `(True, "ok", 3)` | 旧语义不传 page 时 ok；旧签名不接受 page |

保留的既有行为（建议补回归断言）：HTTP 500 且非 JSON→`(False,"http_500",None)`；坏 JSON→`parse_JSONDecodeError`；缺 `totalElements`→`parse_KeyError`；`{"data":{},"totalElements":3,...}`→`(False,"bad_data",3)`。不新增对 `totalPages` 等字段的校验。

## 3. 末次响应集成（离线）与报告字段

`main` 的改动：

- 初始（:`291` 附近）：仍用 `expected_total=None`、`page=0`；失败条件不变；错误信息改为 `Failed to read initial history count: status={st0} reason={reason0} err={err0}`，保留 `RuntimeError`（不写报告、非零退出）。
- 阶段（:`302` 附近）：`do_hist` 仍传 `history_before`；不新增逻辑，新 reason 照常计入 `errors`。
- 末次（:`316` 附近）：保留 `ok1, reason1, history_after = validate_history_response(st1, txt1, None)`（`page=0` 默认，不得丢弃 ok/reason）。
- 报告：其余结构、字段（含 `config.historyPage`、`config.historyPageSize`、`statsBefore`、`perf01`、`perf02.warmup/stages`）不变；`perf02` 仅新增：
  - `historyAfterValid`：bool，等于末次 `ok`。
  - `historyAfterReason`：str，等于末次 `reason`（成功为 `"ok"`，失败保留原始码，如 `empty_first_page`、`http_0`、`parse_...`、`total_bool`）。
  - `historyUnchanged`：bool，精确定义为 `historyAfterValid and history_after == history_before`。
  - 已有字段：`historyTotalBefore` 为初始合法总数；`historyTotalAfter` 为末次返回的 total（末次非法时可为 `None`）；`historyUnchanged` 名保留。
- 末次非法不抛异常、不改变退出码；报告照常写入 `--output` 并打印。

**离线验证方式（固定）**：测试 `import run_perf`，用 `unittest.mock.patch` monkeypatch `run_perf.login`、`run_perf.http_request`（按调用顺序返回初始、末次两个历史响应四元组）、`run_perf.run_stage`（每次返回新的假阶段 dict）、`run_perf.sample_docker_stats`（返回 `[]`），patch `sys.argv`（如 `["run_perf.py","--base-url","http://offline.invalid","--warmup-sec","0","--stage-sec","0","--levels","1","--output",临时文件]`，不带 `--skip-history`）与 `os.environ` 的 `SC_SIM_USER`/`SC_SIM_PASS`，调用 `run_perf.main()`，读取临时 `--output` 文件 JSON。不得真实联网、调用 Docker、真实压测或启动子进程。注意 mock 的 `http_request` 只应被调用两次（初始、末次），阶段函数由 mock 的 `run_stage` 替代。

**集成场景（均须覆盖）**

| 场景 | 初始历史响应 | 末次历史响应 | 报告断言 |
|---|---|---|---|
| A 同 total 内容矛盾（关键红灯） | `200`，total=3、data=[R1] | `200`，`{"data":[],"totalElements":3,"totalPages":1,"hasNext":false}` | `historyTotalBefore=3`、`historyTotalAfter=3`、`historyAfterValid=false`、`historyAfterReason="empty_first_page"`、`historyUnchanged=false`；`main()` 返回 0 |
| B 合法但 total 变化 | total=3、data=[R1] | `200`，total=4、data=[R1]（`totalPages=4,hasNext=true`） | `historyAfterValid=true`、`historyAfterReason="ok"`、`historyUnchanged=false`、`historyTotalAfter=4` |
| C 合法且不变（回归） | total=3、data=[R1] | `200`，total=3、data=[R1] | `historyAfterValid=true`、`historyAfterReason="ok"`、`historyUnchanged=true` |
| D 初始失败 | `200`，`{"data":[],"totalElements":true,"totalPages":0,"hasNext":false}` | 不应被调用 | `main()` 抛 `RuntimeError`，消息含 `status=200`、`reason=total_bool`；不生成报告 |

## 4. 旧 PERF 记录与既有覆盖

旧 PERF 记录保留不改、不回填新字段、不重跑压力环境（新离线样本是合成反例，不表示当时线上有坏数据）：

| 文件 | historyTotalBefore/After | historyUnchanged |
|---|---|---|
| `records/sprint-2/E2/20261219-nonfunctional/evidence/performance.json` | 505 / 505 | true |
| `records/sprint-3/E3/20261222-docker/evidence/perf-three-bus-and-history.json` | 798 / 798 | true |
| `records/sprint-3/E3/20261222-followup/evidence/perf-three-bus-and-history.json` | 895 / 895 | true |

旧记录只能证明：初始化通过、两次（强制转换后的）`totalElements` 相等。以下均属**未校验**：`totalElements` 类型合法性（bool/字符串/小数/负数）、首页 `data` 非空、行数不超总数、末次响应 `ok`/业务成功、末次调用丢弃的 reason、`totalPages`/`hasNext`/`pageSize`、行内容与排序、非首页分页一致性、`result` 等。`records/**/security.json` 中的 `historyUnchanged` 由 `check_runtime_security.py` 以自身 `historyBefore/After` 仅比较 total 得出（sprint-2 为 1/1，sprint-3 E3 为 3/3），不属 `run_perf` 报告，不改。

既有覆盖结论：当前无任何测试调用 `validate_history_response`；`tests/performance/test_measurements.py` 只覆盖 `validate_sim_response`，应保持通过。`tests/e2e/verify_t2_contract.py` 在真实系统层校验历史页字段、排序、`pageSize=1`、超末页空页、非法参数 400 与总数稳定；`tests/e2e/test_history_order.py` 只校验排序；以上均不覆盖 `run_perf` 校验器对畸形 total/空首页的接受，故需新增离线样本与 `main` 集成测试。不修改这些既有测试与安全脚本。

## 5. 不测/不改范围

不改 Core Java、线上数据、部署、其它模块、凭据；不启动 Docker、不访问网络、不真实压测、不提交/切分支；不改 `validate_sim_response`；不改 `records/` 旧证据；不改 `tests/e2e`、`tests/security`、`check_runtime_security.py`；不校验 `totalPages`/`hasNext`/`pageSize`/排序/行内容/`result`；不要求当前页行数等于 total；非首页只保证不误判空页，不做完整分页一致性校验。仅允许改 `tests/performance/run_perf.py`、`tests/performance/README.md`（仅 PERF-02 必要说明），新增 `tests/performance/history_quality/` 下测试。

## 6. 交付与验收

- 新测试全部放在 `tests/performance/history_quality/`（runner 冻结的 tests 路径）；该目录当前不存在，必须带 `__init__.py`，否则 `python3 -B -m unittest discover -s tests/performance -v` 不会递归发现（已验证 Python 3.15 行为）。`import run_perf` 在 discover 下可用；如直接运行测试文件，需把 `tests/performance` 加入 `sys.path`。
- 验收：
  1. 10 个样本逐项断言三元组精确相等；#3–#8 在旧实现上失败，#1/#2/#9 为回归通过，#10 验证 page 参数与非首页不误判。
  2. 既有 `http_`/`parse_`/`bad_data` 行为保留；`validate_sim_response` 未改；`test_measurements.py` 仍通过。
  3. `main` 末次流程写入 `historyAfterValid`/`historyAfterReason`，`historyUnchanged` 按精确定义计算；首读失败消息含 `reason=`；其它报告字段与 `--skip-history` 分支不变。
  4. 集成场景 A–D 全部由离线 patch 的 `main()` 覆盖，无网络/Docker/真实压测/子进程。
  5. 旧 PERF/security 记录与既有测试无改动；`README.md` 仅更新 PERF-02 说明（校验内容、新字段、`historyUnchanged` 定义）。
  6. RED 阶段不得删改实现或旧测试来制造失败；绿灯后测试文件冻结不再改动。
