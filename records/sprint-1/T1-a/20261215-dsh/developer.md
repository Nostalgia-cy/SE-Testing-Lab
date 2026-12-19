# T1-a-review-9 复核：执行入口与数值参考（developer）

- 角色：developer（agent_preset=developer）
- 会话 ID：`b5fc22a2-d2ad-45fe-9232-68113f2ef092`（`echo "$DSH_SESSION_ID"`）
- 范围：只读复核；未运行 run_offline.py，未修改 tests/meterials/已有证据，未提交 Git。

## 检查文件

- 入口：[run_offline.py](../../../../tests/baseline/run_offline.py) / [README.md](../../../../tests/baseline/README.md)
- 数值：[check_reference.py](../../../../tests/fixtures/simulation/check_reference.py)、[pr11-result.json](../../../../tests/fixtures/simulation/pr11-result.json)、[test_reference.py](../../../../tests/fixtures/simulation/test_reference.py)、[fixtures/README.md](../../../../tests/fixtures/README.md)
- 首轮证据：`records/sprint-1/T1-a/20261214-local/evidence/` 下 numeric-reference.*、numeric-check-tests.*、baseline-*.*、runner-overwrite-protection.txt；`20261214-local/SHA256SUMS.txt`
- 对照：`20261214-runner-check/results.json` 及 stdout/stderr；`20261215-dsh/baseline/`（tester 本轮运行结果，只读对照）

## 关键发现

1. **（环境噪声，非材料缺陷）git HEAD 读取失败**：本会话注入 `GIT_CONFIG_COUNT`/`GIT_CONFIG_VALUE_*` 却缺 `GIT_CONFIG_KEY_0`，`git rev-parse HEAD` 报 `fatal: unable to parse command-line config`（exit 128）。用 `env -u GIT_CONFIG_COUNT -u GIT_CONFIG_KEY_0 -u GIT_CONFIG_VALUE_0` 后正常，HEAD=`6571b22df72030b6defaa6fe4d2ed2ed72510346`，与 README 锁定提交一致；tester 日志也显示同样绕过并成功。脚本本身无回退：git 失败时输出目录已 `mkdir` 但无 results.json，且该目录后续被拒绝覆盖，属轻微健壮性边界。
2. **（轻微，材料逻辑缺口）跳过不会被识别**：`run_offline.py` 仅以 `returncode==0` 判“通过”，docstring 称不把 skip 当业务测试，但未解析 unittest 输出的 skipped；出现 skip 仍会记为“通过”并预期 exit 0。首轮 23 项均为 ok，不受影响。
3. **（轻微，用语）** README 称“23项静态断言”，实为 23 个测试方法（API 10 + PARITY 7 + UI 6，每个方法含多条断言），映射到 3 个 BASE ID：BASE-STATIC-API/PARITY/UI，与 `tests/baseline/cases.md` 标题一致；无未计入或跳过项。
4. **（轻微，可复现粒度）** `results.json` 记录 source、command、commit、起止时间、exit_code、status、error、环境/Python、三份测试文件 `test_sha256` 与 stdout/stderr 文件名，足以定位本次执行；但只锁 3 个测试文件，未锁被测源码树整体/工作区干净状态，`--source app` 与未提交改动仅靠 commit 不能证明内容一致。`test_sha256` 路径为 `<source>/script/test/<file>`。
5. **（轻微，证据格式）** `20261214-local/evidence/baseline-*.json` 字段（cwd/kind/start/end，无 status/error/test_sha256）并非现 `run_offline.py` 产物，应为早期手工采集；`20261214-runner-check/results.json` 与 `20261215-dsh/baseline/results.json` 才是入口产物，后两者除时间戳外一致，三套 stderr 除耗时外与首轮逐字一致，故首轮结果可由现有脚本复现（需干净 git 环境）。
6. **（数值来源，可追溯）** `pr11-result.json` 为同学1 PR #11 已提交导出结果（README 固定 URL，commit `1dcec3c…`），非本机 pandapower 运行；`check_reference.py` 不读该文件、不依赖 pandapower，按每相物理量迭代并与 S1-a 标幺二次方程实现分离。三项文件哈希与 `20261214-local/SHA256SUMS.txt` 一致（check_reference `e1ba42d5…`、test_reference `0080034b…`、pr11-result `464dc592…`），可证证据采集后未变。数值：电压 0.9991989968543008、负载率 30.162729307766934；对导出结果绝对差 BUS-SLACK 0、BUS-LOAD 0、LINE-1 1.95e-12；容差 1e-8 p.u./1e-5 百分点，宽松但已注明“candidate…leader approval pending”，确属导出结果独立核对而非真实集成。
7. **（检查器边界）** `test_reference.py` 3 项通过：接受参考值；拒绝负载率单位缩放（0.301627293）、NaN、Inf、布尔 True、超容差（30.17）；拒绝缺母线、重复 ID、不收敛、未知 caseId，与首轮 numeric-check-tests 3 tests OK 一致。未覆盖：母线电压的单位缩放/NaN/错误值、缺失键等结构异常（会抛 KeyError/TypeError 而非 AssertionError）、多余条目、字符串数值；且检查器用 `assert`，`python -O` 下失效。3 项通过仅说明这些指定错误会被拒、固定样例被接受，不能代表检查器一般正确性；`reference()` 残差自校验与测试硬编码期望值均来自同一实现，独立性限于算法与单位制分离，且只适用该固定网络。
8. **（不覆盖冻结文件）** `run_offline.py` 只执行 `<source>/script/test` 三套 unittest 并写入 `--output` 新目录，不触碰 `tests/fixtures/simulation`；本轮 baseline 运行后三个 fixture 哈希仍与 SHA256SUMS 一致。但 fixtures 与入口均为未提交文件（git status 为 `??`），“冻结”仅靠 SHA256SUMS 快照，而非 Git 提交。
9. 首轮证据自洽：baseline 三项 exit_code=0、OK、无 skip、stdout 为空、stderr 含完整用例输出，10+7+6=23；路径与 runner-check 一致；覆盖保护实测 `FileExistsError`、exit 1、原证据保留，与入口 `exist_ok=False` 行为相符。

## 结论

首轮 baseline 证据与 runner-check、本轮（20261215-dsh）重跑相互印证，**可信**，适用“提交 6571b22 的 meterials/code 下三套静态源码契约测试共 23 项通过、3 个 BASE-STATIC ID”，不能外推到 app 源码、真实 API/协议/浏览器执行或业务用例。数值参考**可追溯**为 PR #11 导出结果的独立物理单位复核，仅适用 two-bus-20kv-v1 固定网络；容差为候选值、组长批准未见记录，不代表 SIM-NUMERIC 真实 HTTP 集成通过或检查器对任意输入正确。无阻断性材料缺陷。

## 未验证范围

- 未联网核验 README 中 PR #11 远程 URL 内容是否与本地 pr11-result.json 一致（仅凭本地哈希与数值吻合）。
- 未执行 run_offline.py/数值检查器（由 tester 执行），未跑 `--source app`；未验证注入 git 环境异常下入口的端到端表现（仅只读诊断）。
- 未审阅 cases.md/scope.md 正文与另两条任务范围（requirements/tester 负责）；未读取密钥/.env/agent-team/.runtime。
