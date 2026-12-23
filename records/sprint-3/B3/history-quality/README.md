# B3-HQ-DSH-20261223 历史契约离线校验改进（Issue #69）

状态：**ready-for-human（待人工复核）**；无阻塞；修复轮次 0（retries=0，一次实现即绿）。分支 `feat/69-history-quality`，起点 `77d23d4`，未 commit/push，未改 Core/线上数据/部署/凭据，未启动 Docker/重跑压力环境。

## 原来可能漏什么（谁发现）

- `requirements` 核对 `run_perf.validate_history_response`（旧 `int(data["totalElements"])` 强转）与 PERF-02 调用点：旧校验会把 bool/字符串/负数/小数当合法总数；HTTP 200 且 total>0 但首页 `data=[]`、首页行数>total 都返回 ok；压测末次响应丢弃 `ok/reason`，`historyUnchanged` 只比较 total，同 total 但内容矛盾的末次响应会被误记为 `true`；旧 3 参签名无法表达非首页空页范围。契约与旧 PERF 记录见 `run/requirements.md`。
- `tester` 将需求冻结为离线断言；PM 用 runner red 实测旧实现确实误判（见 `run/01-red.stderr.txt`）。
- `developer` 仅改实现与判定说明；`tester` 独立复跑，PM 用 runner green。

## 改了什么

- `tests/performance/run_perf.py`：`validate_history_response(status, text, expected_total, page=0)` 严格类型/负数/检查顺序、`page==0` 空首页、任意页行数超总数、原始 reason；`main` 初始失败消息含 `reason=`，末次保留 `ok/reason`，`perf02` 新增 `historyAfterValid`、`historyAfterReason`，`historyUnchanged = ok1 and history_after == history_before`。保留三元组返回与原字段。
- `tests/performance/README.md`：仅更新 PERF-02 校验范围、首页适用口径、报告字段与旧记录“未校验”说明。
- 新增 `tests/performance/history_quality/`（`__init__.py`、`test_history_quality.py`）：10 个冻结样本（2 正常、6 原错放、1 总数变化、1 越末空页边界）、4 项既有行为回归、4 项检查顺序/边界、集成 A–E。既有 `test_measurements.py` 未改且继续执行。

## 同一组样本修前/修后（24 例，含既有 1 例）

| 样本/场景 | 修前（red，旧实现） | 修后（green） |
|---|---|---|
| #1 合法空库、#2 total=3 首页仅 1 行、#9 total changed | 通过（回归） | 通过 |
| #3 bool true、#4 字符串、#5 负数、#6 小数 | 误判 `ok`（FAIL） | 通过（拒绝并给出对应 reason） |
| #7 total>0 首页空、#8 首页行数>total | 误判 `ok`（FAIL） | 通过（`empty_first_page` / `rows_exceed_total`） |
| #10 越末空页 `page=2`、非首页超总数 | 旧签名无 `page`（ERROR） | 通过（空页合法、行数超总数仍拒绝） |
| 集成 A 同 total 空首页末次响应 | 缺新字段/会误写 `historyUnchanged=true`（ERROR） | `historyAfterValid=false`、reason=`empty_first_page`、`historyUnchanged=false` |
| 集成 B/C 合法变化/不变、D 初始 bool、E 末次 http 失败 | 缺字段/未中止等（ERROR/FAIL） | 全部通过 |

red：`Ran 24 tests`，`failures=16`、`errors=6`（含子测试），退出码 1，无导入/语法/环境错误；8 个测试方法通过（样本1/2/9、4 项既有行为、`test_measurements`）。green：`Ran 24 tests`，`OK`（24/24），退出码 0。均用同一命令 `python3 -B -m unittest discover -s tests/performance -v`、同一冻结测试指纹（`tests/performance/history_quality` 两个文件哈希，见 `run/state.json`）。

## 实际执行与证据

- 唯一最终运行目录 `run/`：`state.json`、`events.jsonl`、`report.md`；red 原始输出 `run/01-red.stdout.txt`（空）/`run/01-red.stderr.txt`；green 原始输出 `run/02-green.stdout.txt`（空）/`run/02-green.stderr.txt`；tester 独立复跑 `run/tester-independent-green.txt`（exit 0，Ran 24 tests OK，24 通过/0 失败/0 跳过/0 错误）。runner 记录耗时：red 0.132s、green 0.132s；tester 独立复跑 0.008s。
- 首次 `init` 的 `--tests tests/performance` 会把待改实现 `run_perf.py` 一并纳入冻结指纹（改实现后 green 必被 `Frozen tests changed` 拒绝），该次记录保留在 `attempt1-runner-scope/`；最终 `run/` 改用仅含冻结测试的子目录作 `--tests`（命令不变），未改 runner/未手改 state。tester 写测试后先验证发现计数为 24（既有 1 + 新增 23）再进入 red。
- 角色交付：需求 `run/requirements.md`；实现 `tests/performance/run_perf.py`、`tests/performance/README.md`；测试 `tests/performance/history_quality/` 两文件及独立复跑输出。`handoff` 事件已归档最终交接。

## 旧 PERF 数据与不测范围

- 保留旧记录不改、不回填：`records/sprint-2/E2/20261219-nonfunctional/evidence/performance.json`（505/505）、`records/sprint-3/E3/20261222-docker/evidence/perf-three-bus-and-history.json`（798/798）、`records/sprint-3/E3/20261222-followup/evidence/perf-three-bus-and-history.json`（895/895），旧 `historyUnchanged` 均为 true。
- 旧调用仅证明 `totalElements`（经 `int()` 强转）前后相等；**未校验**：total 类型合法性（bool/字符串/负数/小数）、首页 `data` 非空、行数不超总数、末次 `ok`/业务成功与被丢弃的 reason、`totalPages`/`hasNext`/`pageSize`、行内容/排序、结果详情等。旧记录未回填新字段、未重跑压力环境。
- 本次样本均为离线合成反例，**不代表当时线上存在坏数据**；集成场景通过 patch `login/http_request/run_stage/sample_docker_stats` 离线调用 `main()`，无网络/Docker/真实压测/子进程。不校验 `totalPages`/`hasNext`/`pageSize`/行内容/排序，不要求当前页行数等于 total；非首页仅保证空页不误判，不做完整分页一致性校验。
- runner 只记录本会话显式 runner 操作与 handoff，非 DSH 硬隔离；测试通过不代表用例充分或需求正确，语义质量与最终验收仍需人工复核（`ready-for-human` 仅表示可交人工审查）。
