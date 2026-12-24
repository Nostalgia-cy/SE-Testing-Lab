# HA-01 单机 Docker 双副本切换及非功能收尾 · 需求与可测契约

任务 E3-HA01-20261223｜Issue #67｜业务候选 8d740a1（已含于归档基线 77d23d4）｜当前分支 test/67-ha01-failover。
允许改动：`deploy/ha01/`、`tests/resilience/`、`records/sprint-3/E3/`、`records/sprint-3/README.md`。不改 app/、meterials/、既有 deploy 文件与测试；不提交、不推送、不删数据卷。

## 1. 需求（8 条）

- **R1 隔离环境**：独立 Compose 项目 `ha01`，含内网代理 proxy、两个相同仿真副本 simulation-1/simulation-2（零宿主端口）、隔离 Core（仅 `127.0.0.1:28282`、独立库 `sconnect_ha01`、独立测试账号），依赖仅项目内网络与自有卷；不触碰 deploy-* 容器与 sconnect 卷/网络。
- **R2 正常窗口**：两副本均实际经 Core 处理请求；经 Core 交替发送 `two-bus-20kv-v1` 与 `three-bus-20kv-v1`，校验收敛、数值、ID 集合及历史详情关联。
- **R3 切换与恢复**：先 `stop` 再 `start` simulation-1，反向再停启 simulation-2；存活副本自动接管，重启副本恢复后重新入流；禁止以单容器 restart 或重启整套栈冒充切换。
- **R4 三窗口统计**：每个场景采集正常/故障/恢复窗口的请求、成功、失败、超时、成功率、失败数、最长连续不可用时间、恢复耗时；保留首次失败原文与调整前后运行。
- **R5 历史一致**：每个窗口一次 Core 受理请求恰对应一条历史记录（成功或失败），总数增量等于受理数、runId 唯一、输入/结果一致、无重复写入。
- **R6 证据与脱敏**：输出脱敏证据 JSON、代理访问日志、摘要报告与 Git 原始字节 SHA256 清单；证据不含凭据、鉴权头、Cookie、`.local` 内容。
- **R7 结论与索引**：结论仅限仿真层，列明代理/Core/数据库/宿主机单点；更新 Sprint 3 README 与 E3 README，各自列出 PERF/SEC/REC/HA 的实际版本、证据与结论。
- **R8 TDD 边界**：tester 红阶段冻结 `tests/resilience/` 离线 unittest（compose 静态检查+代理/聚合纯逻辑，不访问 Docker 引擎）；developer 只写 `deploy/ha01/`；真实 Docker 采集由 tester 在实现后执行并归档，不修改既有测试与产品代码。

## 2. 验收映射

| 用户验收 | 需求 | 证据/判定 |
|---|---|---|
| 1 独立环境与隔离 | R1 | compose 静态检查 + 采集中隔离快照前后一致 |
| 2 双副本正常处理与双模型 | R2 | 正常窗口 `replicasServed` 两副本各≥2；数值与历史详情校验 |
| 3 双向停启接管与重新入流 | R3 | 两场景 fault/recovery；`replicasServed`、恢复耗时、代理日志 |
| 4 三窗口统计与历史一一对应 | R4/R5 | 证据 JSON 各窗口 summary 与 history 对账 `ok=true` |
| 5 结论边界、脱敏、清单、README | R6/R7 | check_evidence、SHA256SUMS.git.txt、两份 README 表 |

## 3. 可测契约

以下文件名、CLI、纯函数与 JSON 键为冻结契约；其余实现细节自由。

### 3.1 文件与命令

- `deploy/ha01/compose.ha01.yml`、`deploy/ha01/proxy.py`、`deploy/ha01/ha01lib.py`、`deploy/ha01/deploy_ha01.py`、`deploy/ha01/collect_ha01.py`，可加 `deploy/ha01/README.md`。
- 测试命令（仓库根）：
  - `docker compose -f deploy/ha01/compose.ha01.yml config --no-env-resolution -q`（退出 0）
  - `python -B -m unittest discover -s tests/resilience -v`（runner 命令，240s 内，离线）
  - `python -B tests/security/check_evidence.py`（退出 0）
  - 实机：`python -B deploy/ha01/deploy_ha01.py up` → `python -B deploy/ha01/deploy_ha01.py provision` → `python -B deploy/ha01/collect_ha01.py --label final`
- 采集前置：本机已有 `.local/core.env`、builder 与 simulation 镜像、Docker 引擎可用；采集只允许 `-p ha01 -f deploy/ha01/compose.ha01.yml` 范围的 stop/start/up，禁止 `down -v`、`rm`、prune、restart simulation 或操作其他项目容器。

### 3.2 Compose 静态契约（R1）

- 顶层 `name: ha01`；服务含 `proxy`、`simulation-1`、`simulation-2`、`core`，及项目内 `postgres`、`redis`（若 Core 启动必需 Kafka/Cassandra 等，也须在项目内提供）。
- 宿主端口仅 `core: 127.0.0.1:28282:28280`；proxy、simulation-1、simulation-2 及依赖服务无 `ports`。proxy 内部地址 `http://proxy:8080`。
- 镜像：两副本同为 `se-testing-lab/simulation:sprint3-e8eed90`（兼容三节点；本机标签）；core/安装器为 `se-testing-lab/builder:jdk25-node22`；proxy 使用本机已有镜像（simulation 或 builder）且不拉取/不新增外部镜像；不使用 nginx/haproxy。`--pull never`。
- 网络全部项目内，无 `external` 网络、不出现 `sconnect_net`；Core 指向 `SIMULATION_ENDPOINT=http://proxy:8080/simulate`（或等效 Spring 配置），请求超时默认 2000/5000ms 不变。
- 数据：项目内 PostgreSQL，库名 `sconnect_ha01`（附属库可 `sconnect_ha01_*`），Core 数据源指向它；项目内 Redis，`CACHE_KEY_PREFIX=sconnect_ha01:`；凭据仅由 compose 运行期从 `../.local/core.env` 引用，脚本/测试/证据不读取内容、不复制。
- 卷：可写卷均为项目自有（`ha01_` 前缀）；仅允许只读挂载既有 `deploy_backend-source` 构建产物（不写）；不得挂载/写入 sconnect 卷或 deploy 数据卷；不设置指向其他项目的 `container_name`。

### 3.3 代理行为与访问日志（R2/R3）

- `proxy.py` 仅用 Python 标准库，监听 8080；上游 `simulation-1:8080`、`simulation-2:8080`（环境变量 `HA01_UPSTREAMS` 可覆盖，默认两者）。
- 转发 `POST /simulate` 等请求：保留方法/路径/请求体；健康时按轮询在副本间交替；单副本连接失败/超时标记不健康并转向另一健康副本（最多重试一次，且仅在未收到上游响应时）；不重试已收到响应的请求。
- 健康检查 `GET /health` 期望 200 且 `status=ok`；每副本间隔≤1s、连接超时≤0.5s、上游请求超时≤2.5s，整体预算≤4.5s（小于 Core 5s）。全部不健康返回 503 JSON `SIMULATION_UNAVAILABLE`；上游超时返回 504 JSON `SIMULATION_TIMEOUT`。健康探测失败立即标记不健康，一次成功探测即恢复（默认阈值 1）。
- 每个客户端请求向 stdout 输出一行 JSON（健康探测不写此 schema），字段至少：`schema:"ha01-access/v1"`、`ts`（UTC ISO-8601 毫秒 Z）、`seq`（进程内严格递增整数）、`client`（来源 IP）、`method`、`path`、`upstream`（副本服务名或 null）、`status`、`outcome`（`success|upstream_error|no_healthy_upstream|timeout`）、`errorCode`、`durationMs`、`request`（`/simulate` 解析后的请求体对象，其他路径 null）。禁止记录任何请求头/鉴权信息/身份信息。

### 3.4 纯逻辑 API（`deploy/ha01/ha01lib.py`，unittest 冻结依赖）

导入不得启动服务或访问 Docker/网络。必须提供：

- `HealthRouter(upstreams, *, probe_interval=0.5, failure_threshold=1, success_threshold=1)`：初始全健康；`next_upstream()` 在健康副本间轮询，无健康返回 `None`；`report(upstream, ok)` 记录探测/请求结果，连续失败达阈值转不健康、连续成功达阈值转健康；`healthy()`；`snapshot()`。
- `build_probe_plan(count=8)`：偶数 count，偶数下标发 `two-bus-20kv-v1`（仅 `caseId`+`loadFactor`，值在 [0.5,1.5] 且互异），奇数下标发 `three-bus-20kv-v1`（仅 `caseId`+`loads`，两条 `{busId,pMw,qMvar}`，BUS-A/BUS-B，数值互异）；整个计划输入唯一，可直接经 Core 提交。
- `summarize_window(probes)`：probe 至少含 `t`（单调秒）、`ts`、`request`、`httpStatus`、`errorCode`、`clientError`、`timedOut`、`latencyMs`、`runId`、`replica`。返回 `requests`、`success`、`failures`（非超时失败）、`timeouts`、`successRate`、`startedAtT`、`endedAtT`、`maxContinuousUnavailableSec`、`unavailableSpans`、`firstFailure`、`replicasServed`；`requests=success+failures+timeouts`；成功=HTTP 200 且无传输错误；连续不可用跨度=首个失败 `t` 到其后首个成功 `t`（尾部取末 probe `t`）；`firstFailure` 为首个非成功 probe 原文（脱敏后）。
- `reconcile_history(probes, rows, *, total_before=None, total_after=None)`：按规范化输入（两节点 `loadFactor` 数值相等；三节点 `loads` 数值与顺序相等）一一匹配；返回 `requests`、`historyRows`、`matched`、`missing`、`extra`、`duplicates`、`mismatches`、`delta`、`ok`；`ok` 要求每 probe 恰一行、每行恰一 probe、无重复 runId、无重复输入、输入/状态一致，且提供总数时 `delta==requests`。
- `select_access_records(lines, client_ip, *, since=None, until=None)`：解析 JSONL，仅保留 `schema=="ha01-access/v1"`、`client==client_ip`、`path=="/simulate"`、`ts` 在时间区间内的记录；按 `seq` 去重排序；仅输出白名单字段（丢弃任何额外字段，如可能的头信息）。
- `attach_replicas(probes, records)`：以唯一 `request` 匹配 `outcome=="success"` 的代理记录，为成功 probe 写入 `replica`（副本服务名）；找不到或不唯一则该 probe `replica=None`，由统计/判定暴露。
- `evaluate_scenario(scenario, thresholds=None)`：`scenario` 含 `name`、`target`、`survivor`、`windows`（normal/fault/recovery，各含 summarize 输出与 `history`）、`recovery`（`secToFirstSuccess`、`secToRejoin`）、`isolationUnchanged`；返回失败项列表 `[{code,message}]`，空表示通过。默认阈值 `DEFAULT_THRESHOLDS`：正常窗口 ≥8 请求、成功率 1.0、两副本各≥2 次成功；故障窗口成功率≥0.9、最长连续不可用≤3s、目标副本零成功、首次失败距窗口开始≤3s；恢复窗口成功率 1.0、被恢复副本≥2 次成功、`secToFirstSuccess≤15`、`secToRejoin≤20`；三窗口 `history.ok` 且 `delta==requests`；`isolationUnchanged=true`。失败码至少覆盖：`NORMAL_SUCCESS_RATE`、`NORMAL_REPLICA_COVERAGE`、`NORMAL_HISTORY`、`FAULT_SUCCESS_RATE`、`FAULT_UNAVAILABLE`、`FAULT_TARGET_SERVED`、`FAULT_FIRST_FAILURE_LATE`、`FAULT_HISTORY`、`RECOVERY_FIRST_SUCCESS`、`RECOVERY_REJOIN`、`RECOVERY_REPLICA_COVERAGE`、`RECOVERY_HISTORY`、`ISOLATION_CHANGED`。

### 3.5 采集流程与证据（R2–R6）

`deploy_ha01.py provision`：`/api/noauth/setup/state` 为 `ACCOUNT_REQUIRED` 时调 `/api/noauth/setup/complete` 建初始管理员；随后按既有 R01 权限链经公开 API 建租户管理员与 `SIMULATION_ENGINEER` 工程师账号并激活；幂等，重复执行不重复建号。账号凭据只从环境变量读取（`HA01_ADMIN_*`、`HA01_TENANT_ADMIN_*`、`HA01_ENGINEER_*` 的邮箱/口令成对变量），不打印、不落盘、不写入证据；日志仅输出状态与角色。

`collect_ha01.py`：先快照隔离状态（项目 `deploy`、`sconnect`、`sconnect_dev`、`sconnect-stack` 的容器 ID/状态/StartedAt、卷名、网络名），再顺序执行两个场景 `stop-simulation-1`、`stop-simulation-2`（各含 normal→fault→recovery 三窗口，目标/存活角色互换）；每窗口前后读历史总数并向 Core 提交奇数窗口计划；故障窗口在 `stop` 命令返回后开始，恢复窗口在 `start` 命令返回后开始并轮询至被恢复副本 ≥2 次成功且两副本健康，再补 3 次成功探测；结束时再次快照并比较 `unchanged`。故障/恢复命令原文写入证据。异常时 finally 尽力 `start` 被停副本，写部分证据并非零退出。证据文件：`records/sprint-3/E3/20261223-ha01/evidence/ha01-failover-<label>.json`、`ha01-proxy-access-<label>.jsonl`（`label` 限 `[a-z0-9-]+`，默认 `run`；已存在则拒绝覆盖，调整前运行另取 label，如 `first-failure`、`final`）。退出 0 当且仅当两场景通过、隔离未变、历史对账通过；否则非零但证据照写。

顶层 JSON 至少：`schema:"ha01-failover/v1"`、`task`、`issue:67`、`label`、`baseline`（archive/businessCandidate/worktreeHead）、`startedAt`、`finishedAt`、`environment`（coreUrl、coreContainerIp、proxy 容器、两副本容器与镜像、thresholds、Docker 版本/主机信息）、`provisioning`、`isolation`（before/after/unchanged）、`scenarios`、`firstFailure`（首个失败原文脱敏副本或 null）、`adjustments`（`{at,reason,before,after,evidence}` 列表）、`singlePoints`、`passed`、`failures`。每个 scenario 至少：`name`、`target`、`survivor`、`faultCommand`、`windows`、`passed`、`failures`；每窗口含 3.4 的 summary 字段、`startedAt`、`endedAt`、`probes`、`history`（reconcile 输出 + totalBefore/totalAfter/delta），fault 另含 `stopCmdUtc`，recovery 另含 `startCmdUtc`、`secToFirstSuccess`、`secToRejoin`。

证明方式：`coreContainerIp` 与代理日志 `client` 相等证明请求来自 Core；成功 probe 经唯一请求体匹配代理 `outcome=success` 记录的 `upstream`，形成 `replicasServed`；失败/超时由 probe 的 `httpStatus!=200`、`errorCode`、`clientError`、`timedOut` 判定并保留原文；恢复由 `startCmdUtc` 至该副本首次/第 2 次成功的时间计算；历史由 `reconcile_history` 对账。每请求使用唯一输入，避免归属歧义。

### 3.6 脱敏、清单与索引（R6/R7）

- 证据/报告/README/代码不得含口令、令牌、鉴权头、Cookie、`.local` 内容；失败原文仅保留状态/错误码/脱敏消息。`check_evidence.py` 须退出 0；因该脚本只扫 HEAD 已跟踪文件，提交前须用同一规则自查新增文件。
- `records/sprint-3/E3/20261223-ha01/report.md`：简述环境、两场景三窗口表、历史对账、隔离结果、首次失败与调整（链接各 label 证据）、证据/清单链接、单点与未验证范围。
- `records/sprint-3/E3/20261223-ha01/SHA256SUMS.git.txt`：按路径排序，每行 `<sha256>  <相对记录目录路径>`，覆盖 requirements.md、report.md、全部 evidence 文件（不含清单自身）；sha256 为 `git cat-file blob <oid>` 的原始字节哈希，`<oid>=git hash-object --path=<仓库相对路径> <文件>`；不得用工作区字节或 Get-FileHash 代替。
- `records/sprint-3/README.md` 与 `records/sprint-3/E3/README.md` 各增一张表：列 `项目｜实际版本｜证据｜结论`，含 PERF、SEC、REC、HA 四行。版本为该结论证据对应的实际 commit+证据路径；PERF/SEC/REC 沿用既有证据与结论不改写，无法确认版本时写“待复核”，不得编造；HA 用 `77d23d4`+本次证据与实测结论。HA 结论只写仿真层切换结果，并注明代理/Core/数据库/宿主机单点；E3 README 的 HA-01 从 BLOCKED 改为实测结论并链到 report/evidence/manifest。

## 4. 边界与风险

- 单元测试边界：只测 3.2 静态契约与 3.4 纯逻辑（mock Docker/HTTP/时间），不启容器、不发真实请求、不读 `.local`、不依赖 Docker 引擎；不断言契约外细节（具体容器名、loadFactor 取值、错误消息文案、精确延迟）与实现内部函数；阈值从 `DEFAULT_THRESHOLDS` 读取，浮点用容差。冻结后不改测试；若发现契约缺口，停下上报而非改测试或产品代码。
- 实机边界：真实 Docker 部署/故障切换由 tester 在 developer 实现且离线测试通过后执行；需要 Docker 引擎权限与仓库外写权限；当前仅确认现有 `deploy/compose.core.yml` 为单副本 simulation、本机有 builder/simulation 镜像，隔离 Core 依赖（是否需 Kafka/Cassandra）、代理镜像运行方式、Core 安装脚本在自有库上的行为尚未实测。
- 结论边界：仅证明单机内仿真服务两副本的 stop/start 切换与恢复；代理、Core、PostgreSQL/Redis、Docker 宿主机均为单点，不构成端到端高可用；未验证 kill/崩溃、网络分区、代理/Core/DB/宿主机故障、跨机部署、滚动升级、零丢失零中断承诺。任一窗口不达标如实写失败与缺项，不用调整阈值或删失败数据的方式“通过”。

## 5. 实机校准注记（2026-12-24，不改判定阈值）

- 本机 Docker Desktop 的 `docker compose start` 命令在容器真正启动前可能排队 60–120 秒。恢复阈值（首次成功 ≤15 s、再次入流 ≤20 s）仍按服务恢复判定：`secToFirstSuccess`/`secToRejoin` 以被重启容器 `State.StartedAt` 至被恢复副本首次/第二次成功计；另存 `startCommandSec`、`containerStartedAtUtc` 及 `secToFirstSuccessFromStartCmd`/`secToRejoinFromStartCmd` 记录包含命令排队的耗时，报告中两者并列，不把控制面排队算作仿真恢复，也不隐藏它。
- 代理服务禁用从 `simulation` 镜像继承的 Docker `/health` 探针，避免其经代理转发时占用轮询配额并扭曲副本归属；代理自身的上游健康探测不变。`StartedAt` 查询放在恢复窗口探测之后，避免慢 Docker CLI 调用挤占观测。
- 以上为实机缺陷定位后的测量口径与部署修正，阈值、验收项与三窗口双向切换要求未放宽；调整前 `final`/`final2` 原始失败数据保留。
- 安全校验基线说明：`tests/security/check_evidence.py` 只扫描 HEAD 已跟踪文件；在 `77d23d4` 上运行有 208 项既有复核项（`deploy/prepare.py`、`records/sprint-1`、B3/U3 等），本次未越权修改。新增 HA 文件以同一规则自查 0 命中；不将基线失败声称为通过。
