# T1-a-review-9 复核报告：同学4 BASE/SIM/FINAL 材料与首轮证据

日期：2026-12-15（Asia/Shanghai）。对象：`records/sprint-1/T1-a/20261214-local/` 与 `tests/{baseline,e2e,final,fixtures}`。本目录记录由真实四角色（lead + requirements/developer/tester 子Agent）复核产生；详细角色记录见 [requirements.md](requirements.md)、[developer.md](developer.md)、[tester.md](tester.md)，结构化会话/命令/结果见 [sessions.json](sessions.json)。

## 角色与会话

|角色|name / preset|会话ID|任务|
|---|---|---|---|
|项目经理|lead / project-manager|`session-04ce88b4-d6ab-4f42-89d8-ccf11d785f52`|task-1/2/3 编排与集成|
|需求分析师|requirements / requirements-analyst|`4791ffc3-b39b-41e5-9401-e374443a2d53`|task-1|
|开发工程师|developer / developer|`b5fc22a2-d2ad-45fe-9232-68113f2ef092`|task-2|
|测试工程师|tester / test-engineer|`1478b494-5f09-4fe2-81bc-1f2378cc6aa7`|task-3|

会话ID取自各会话环境变量 `DSH_SESSION_ID`（lead 带 `session-` 前缀；子Agent 记录为裸 UUID，原样保留）。三角色任务均 completed。

## 实际执行命令与结果

1. `git rev-parse HEAD` → 退出码 128：宿主注入 `GIT_CONFIG_*` 且缺 `GIT_CONFIG_KEY_0`（`error: missing config key GIT_CONFIG_KEY_0` / `fatal: unable to parse command-line config`）。用 `env -u GIT_CONFIG_COUNT -u GIT_CONFIG_KEY_0 -u GIT_CONFIG_VALUE_0` 清除后 HEAD=`6571b22df72030b6defaa6fe4d2ed2ed72510346`，与 README 锁定提交一致。这是环境噪声，不是材料缺陷；原始输出见 [command-log.txt](command-log.txt)。
2. `env -u GIT_CONFIG_COUNT -u GIT_CONFIG_KEY_0 -u GIT_CONFIG_VALUE_0 python3 -B tests/baseline/run_offline.py --source meterials/code --output records/sprint-1/T1-a/20261215-dsh/baseline` → 退出码 0；`baseline/` 由入口首次创建。三项均 `status=通过`、`exit_code=0`、`error=null`：BASE-STATIC-API 10 tests、BASE-STATIC-PARITY 7 tests、BASE-STATIC-UI 6 tests（10+7+6=23 个测试方法，对应 3 个 BASE ID）。证据：[baseline/results.json](baseline/results.json)、`baseline/BASE-STATIC-*.{stdout,stderr}.txt`、[baseline-run.log](baseline-run.log)。
3. `python3 -B -m unittest discover -s tests/fixtures/simulation -p 'test_reference.py' -v` → 退出码 0，`Ran 3 tests ... OK`，0 失败/错误/跳过。原始输出：[simulation-unittest.txt](simulation-unittest.txt)。
4. 只读核对：requirements 用 Python 统计 ID/状态/证据引用并跑 `shasum -a 256 -c .../20261214-local/SHA256SUMS.txt`（73/73 OK）；developer 用 `shasum -a 256`、`diff -u` 对照首轮与 runner-check 产物并审查入口/检查器逻辑；lead 用 `env -u ... git status --short` 确认本轮只新增本目录。未重跑或覆盖首轮证据。

## 核对结论

1. **ID 与统计自洽**：BASE 27（27 唯一）+ SIM 24（24 唯一），互不相交；FINAL 51（51 唯一）与 BASE∪SIM 双向差集为空；cases.md 标题数 27/24 一致。首轮 results.json 51 条：通过 3 / 失败 0 / 阻塞 28 / 未执行 20，与 report.md 一致，逐 ID 集合与 FINAL 一致。
2. **首轮证据可信且可复现**：首轮 42 个 evidence 文件与 SHA256SUMS 列表一致（73/73 OK，含报告/测试/SHA 清单）；本轮 baseline 三项与首轮对应 stderr 除耗时行外逐项一致，`simulation-unittest.txt` 与首轮 `numeric-check-tests.stderr.txt` 逐字节一致；runner-check、本轮、首轮三者互证。支持“提交 6571b22 的 meterials/code 三套静态源码契约测试 23 项通过、3 个 BASE-STATIC ID”。
3. **边界表述诚实**：静态断言、PR #11 导出结果独立数值复核、真实集成三者分开；PR #11 核对仅针对导出 JSON 的 two-bus-20kv-v1 固定网络，非本机 pandapower、非 SIM-NUMERIC 真实 HTTP 通过；容差 1e-8 p.u./1e-5 百分点为候选值待组长批准；G0 占位、`candidate_commit=null`、`draft-not-release-acceptance` 保留；未把 23 静态断言与 51 域级 ID 混算。未发现夸大或伪造通过。
4. **遗留缺口（不阻断“静态基线+设计完成”结论，但阻断“完整回归/最终验收”）**：
   - 中：BASE-EXTENDED（队列、移动端、AI/Agent、导入导出、密钥、白标、IoT Hub、Git、Trendz 等）与 BASE-OTHER-PROTOCOL（CoAP/LwM2M/SNMP）聚合域过粗，拆分前应称“域级首批清单”；材料已标注待拆分。
   - 中：SIM 24 条 `module` 字段全部为 `core/webconsole/productservices`，无法按模块区分，统计上会高估 productservices 覆盖。
   - 低：productservices 无独立可执行用例，仅 scope 中“原适配器不适用”判定，尚待组长确认；五模块覆盖应写为“4 模块有设计 + productservices 待确认”。
   - 低：`run_offline.py` 仅以 `returncode==0` 判通过，未识别 unittest skip；且 git 失败时会留下已创建但无 results.json 的目录，后续拒绝覆盖，健壮性有限（本轮 23 项无 skip，未受影响）。
   - 低：`results.json` 只绑定 3 个静态 ID 与三份测试文件哈希，未锁被测源码树整体/未提交改动；app-*、check-*、vue-tsc、numeric-* 等证据仅靠 report 文本引用；`evidence/runner-overwrite-protection.txt` 未被首轮报告/缺陷/任务/results 引用。
   - 低：fixtures 与入口为未提交文件，当前“冻结”依赖 SHA256SUMS 快照而非 Git 提交。
5. **runner 限制**：本次是基线/材料复核，不适用功能红灯；未运行 evidence_runner 的 requirements/red/confirm-red/green/deliver/finalize，未为通过门槛制造失败或篡改状态。`deliver/finalize` 所需的 red→green 链不在本任务范围。

## 最终结论

- **支持**：原版及开发副本离线静态检查通过（原版 3 个 BASE-STATIC ID、23 个测试方法；开发副本单列不重复计数）；PR #11 导出数值结果已由独立方法复核且在候选容差内；BASE/SIM/FINAL 51 个域级 ID 与首轮统计、证据链自洽，测试设计已建立。
- **不支持**：Sprint 1 功能测试通过、最终完整回归通过、五模块真实执行通过、真实 API/协议/浏览器/仿真集成通过、候选版本验收。首轮真实状态为“3 通过（静态）+ 28 阻塞 + 20 未执行”。
- **总体**：未发现阻断性材料缺陷或虚假声明；首轮证据可信、范围限定诚实。后续应先细化聚合域与 SIM module 标注、确认 productservices 范围与 G0、冻结候选版本，再按轮执行真实链路并保留复测证据。

## 未验证范围

未执行真实 API/协议/浏览器/端到端集成，未启动 Docker/服务；未联网核验 PR #11 远程 URL/提交对象；未审阅全部 evidence 原始输出及 23 项静态断言源码正确性（仅核对退出码、Ran 数、哈希与报告一致性）；未验证 app 开发副本与上游提交关系及 `--source app`；未读取密钥/.env/agent-team/.runtime；未提交或推送 Git；未修改 meterials、tests 或首轮证据；未导出隐藏推理。
