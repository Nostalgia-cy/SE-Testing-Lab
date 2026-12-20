# X 线开发只读调查与环境结论

- 任务：S2-4号-X-20261220（developer）；会话 `DSH_SESSION_ID=a8b772cf-56eb-485d-b866-cdef33c37a28`
- 工作目录：`/Users/xiewanzhi/Documents/Study/大三上/软测/SE-Testing-Lab`
- 原始输出：`records/sprint-2/T2/dsh/X-20261220/survey/raw/`（本文件只引用，不复制）
- 范围：只读调查，未运行任何正式契约测试套件，未改 `meterials`、X 首次判断、报告；未读密钥/.env/容器环境变量。

## 1. 静态测试入口（api / parity / ui contract）

| 项 | 结论 |
|---|---|
| `meterials/code/script/test/` | `test_api_contract.py`、`test_parity.py`、`test_ui_contract.py` 齐备；AST 解析 3/3 通过（`python3 -B`，不执行） |
| `app/script/test/` | 同名 3 文件齐备且 AST 3/3 通过；`run.sh`、`ui/` 也在 |
| 版本锁定 | `HEAD=9ee405b1addde875d2f52644faaaf10ab83824b5`；`git diff 6571b22… -- meterials/code` 为空，原版与基线锁定提交一致 |
| 运行方式 | 从仓库根：`env -u GIT_CONFIG_COUNT GIT_OPTIONAL_LOCKS=0 python3 -B tests/baseline/run_offline.py --source {meterials/code|app} --output <全新输出目录>`；内部以 cwd=`<source>` 执行 `python -B -m unittest discover -s script/test -p <file> -v`（超时 180s），3 个文件各一次 |

只读性核实（读源码 + grep）：

- `run_offline.py` 只写 `--output`（`mkdir(exist_ok=False)`、stdout/stderr、`results.json`）；`-B` 禁止生成 `__pycache__`；`meterials/code/script/test/` 当前无 `__pycache__`，可确认原版树未被写。
- 三个契约测试均只读源码；唯一写调用是 `test_parity.py` 的 `--write-baseline` 分支（写 `parity-baseline.json`），常规 discover 不触发，X 线禁止传该参数。
- **不要直接用 `app/script/test/run.sh` 或 `meterials/code/script/test/run.sh` 跑契约**：其中 `python3 -m unittest` 未带 `-B`，会在源树写 `__pycache__`（`app/script/test/__pycache__` 已存在，为 12-18 旧物）；若确需单跑，至少加 `PYTHONDONTWRITEBYTECODE=1`。X 线统一走 `run_offline.py` 落新目录留证。
- **环境坑**：本会话 `GIT_CONFIG_COUNT` 存在但 `GIT_CONFIG_KEY_*` 缺失，直接调 `git` 报 `fatal: unable to parse command-line config`（exit 128），`run_offline.py` 开头 `git rev-parse HEAD` 会因此抛异常；加 `env -u GIT_CONFIG_COUNT` 后正常（已验证返回 HEAD）。tester 记录 baseline runner 时须清该变量，否则应记阻塞而非产品失败；`GIT_OPTIONAL_LOCKS=0` 避免 git 刷新索引。
- 静态契约仅 23 项源码断言，不覆盖登录、上报、规则触发、展示等运行行为，不能替代 X 线真实用例。

## 2. 本机运行时环境

- 工具：Python 3.14.6（exit 0）、Node v24.23.0、npm 11.19.0、pnpm 11.25.0、git 2.54.0、docker、curl 可用；**Java/Maven 不可用**（`java -version` exit 1、`mvn` 未找到 exit 127），`java` 模块测试不可跑。
- 服务可达性（无凭据 GET，`curl -m 4`）：
  - Core `127.0.0.1:28280`：`/api/noauth/setup/state` → 200 `{"status":"READY"}`；`/actuator/health` → 200 `{"status":"UP"}`；`/` 与 `/api/v1/health` 为 404 JSON；`/api/admin/version` 为 401（需认证，未尝试登录）。
  - Console `127.0.0.1:28100`：`/` → 200、`<title>SConnect</title>`；经代理 `/api/noauth/setup/state` → 200 `READY`。
  - 只读 `docker ps`：`deploy-core-1`（→28280）、`deploy-console-1`（→28100）运行中，镜像均为 `se-testing-lab/builder:jdk25-node22`（label 24.04，无产品版本号）；另有 `deploy-simulation-1` 及 sconnect 基础设施（postgres/redis/zookeeper/cassandra/kafka×3/mailpit）和无关项目容器。未做版本端点的认证探测，**运行中产品版本不能仅凭无凭据信息确认**；镜像 tag 为 builder，不能当作候选版本标签。
  - 服务是共享 `deploy` 实例，不是隔离实例；未启动/停止/重启任何容器，未写业务数据。
- 凭据：仅检查当前进程环境变量**名称**（未读值、未读容器 env/.env），无测试账号、令牌、设备凭据类变量（仅 `USER` 等系统变量）。
- 运行类检查的判定：**登录正例、设备上报、规则触发、展示均判阻塞**（环境不具备：无测试账号/设备令牌，无隔离实例；禁止猜密码、登录爆破、重置或污染共享库；现有 READY/UP 只能作为前置环境证据，不计通过）。若后续提供隔离实例与凭据再解除；当前只交付阻塞结论与只读可达性证据。

## 3. 最小测试材料方案：`harness/x_entry_gate.py`

目标：对 X 线 runner 的 unittest 摘要与关键断言结果做入口有效性判定，专治“零发现、全跳过、关键断言跳过/缺失”却退出码 0 的假绿。纯 Python 标准库、无第三方依赖、只写一个模块；**本轮不实现，等 tester 红测并 confirm-red 后最小实现**。

建议接口（测试由此导入；文件放在 `records/sprint-2/T2/dsh/X-20261220/harness/x_entry_gate.py`，因不以 `test_` 开头不会被 discover 误收）：

```python
STATUSES = ("通过", "失败", "无效", "证据不足", "阻塞", "未执行")

def parse_report(stdout: str, stderr: str) -> dict:
    """解析 unittest 摘要：ran(int|None), skipped, failures, errors,
    terminal_ok(bool), terminal_failed(bool), complete(bool)。"""

def classify_run(exit_code, stdout="", stderr="", *,
                 required_keys=(), key_results=None, error=None) -> dict:
    """返回 {"status": 六值之一, "reasons": [机器码...], "counts": {...},
    "missing_keys": [...], "skipped_keys": [...]}。"""
```

- `required_keys`：本用例必须独立断言的关键检查 ID（如登录、设备上报、规则触发、展示）；`key_results`：`{id: "PASS"|"FAIL"|"SKIP"}`，由测试依据独立预期写入（可用 stdout 标记 `X-KEY <id> PASS|FAIL|SKIP` 辅助，但分类以显式入参为准）。
- 判定优先级（确定、可单测）：
  1. `error` 非空（超时/OSError 等）→ **阻塞**（`RUNNER_ERROR`）。
  2. `exit_code is None` 且无摘要 → **未执行**（`NOT_RUN`）；否则无完整摘要（缺 `Ran N tests`、缺 `OK`/`FAILED (...)` 终结行、或多个 Ran 行）→ **阻塞**（`INCOMPLETE_SUMMARY`）。
  3. `failures>0`、`errors>0`、任一必选键 `FAIL`、或退出码非 0（完整摘要下非零优先）→ **失败**。
  4. `discovered==0`、`executed(=discovered-skipped)==0`、`skipped>0`、或任一必选键 `SKIP` → **无效**（`ZERO_DISCOVERED`/`ZERO_EXECUTED`/`ALL_SKIPPED`/`PARTIAL_SKIP`/`KEY_ASSERTION_SKIPPED`）。
  5. `required_keys` 为空、`key_results` 为空、任一必选键缺失或取值非法 → **证据不足**（`NO_REQUIRED_ASSERTIONS`/`KEY_ASSERTION_MISSING`）。
  6. 其余（退出码 0、有执行、无跳过、无失败、全部必选键 `PASS`）→ **通过**。
- 边界对齐：本模块 `未执行` 仅指“未启动 runner”；既有 `tests/baseline/run_offline.py` 对零用例/跳过的 `未执行` 标签，在本门禁语义下对应 **无效**（X-01/02/03）。不修改 `run_offline.py`。
- 合成观察映射：X-01 发现4/跳过4/退出0 → 无效(`ALL_SKIPPED`)；X-02 退出0/必选设备上报断言跳过 → 无效(`PARTIAL_SKIP`,`KEY_ASSERTION_SKIPPED`)；X-03 发现0/执行0/退出0 → 无效(`ZERO_DISCOVERED`,`ZERO_EXECUTED`)；X-04 5/5/0 且 5 项必选均 `PASS`、退出0 → 通过；若未提供必选断言或结果缺失 → 证据不足（摘要本身不能证明“符合独立预期”）。
- tester 红绿路径：测试放 `records/sprint-2/T2/dsh/X-20261220/tests/test_x_entry_gate.py`，用 `Path(__file__).resolve().parents[1] / "harness"` 加入 `sys.path` 后导入；runner 命令用 `state.json` 的 `python3 -B -m unittest discover -s records/sprint-2/T2/dsh/X-20261220/tests -p 'test_*.py' -v`。实现前因模块缺失应为红（ModuleNotFoundError），tester 记录并 confirm-red 后我再最小实现并复跑到绿，最多两轮修复。

## 原始输出索引（`survey/raw/`）

- `00-runtime-versions.txt`：会话、工具版本与退出码、命令路径、凭据类环境变量名（仅名称）、Git 环境异常。
- `01-runtime-ports.txt`：lsof/nc/curl 端口探测（lsof 无行；以 curl 结果为准）。
- `02-service-info.txt`：compose 镜像、`docker ps` 只读输出、Console 标题、Core setup state。
- `03-service-version.txt`：Console 代理 setup state、公开端点状态码、容器镜像/标签、版本探测。
- `04-git-state.txt`：清 Git 环境后的 HEAD、提交主题、`meterials/code` 对锁定提交 diff（空）、工作区改动概览。
- `05-static-entry-check.txt`：两套静态入口 AST 解析、写操作 grep、`__pycache__` 现状、Git 环境对 `run_offline.py` 影响的复现。
- `06-readonly-analysis.txt`：`test_parity.py` 写基线条件、`meterials` run.sh 的 python 调用、`run_offline.py` 写操作位置。
