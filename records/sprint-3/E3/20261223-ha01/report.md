# HA-01 单机 Docker 双副本切换及非功能收尾（Issue #67）

2026-12-23 至 12-24，同学 5，任务 `E3-HA01-20261223`。业务候选 `8d740a1`，归档基线 `77d23d4`，分支 `test/67-ha01-failover`（HEAD `77d23d4`，本次 HA 改动未提交）。结论仅限单机仿真层两副本的 `stop`/`start` 切换；不提交、不推送。

## 1. 环境与隔离

- 独立 Compose 项目 `ha01`：`simulation-1`、`simulation-2` 同为 `se-testing-lab/simulation:sprint3-e8eed90`，内网 `proxy`（同一镜像挂载标准库代理，8080，无宿主端口）；`core` 用 `se-testing-lab/builder:jdk25-node22`，仅发布 `127.0.0.1:28282:28280`。
- 项目自有 `postgres:16-alpine`（仅内网 trust，库 `sconnect_ha01` 与 `sconnect_ha01_events`）、`redis:7-alpine`；Core 覆盖 `CACHE_KEY_PREFIX=sconnect_ha01:`、`SIMULATION_ENDPOINT=http://proxy:8080/simulate`，队列/时序改用 in-memory/SQL，不依赖 Kafka/Cassandra/Zookeeper。
- 卷均为 `ha01_*`：运行期只使用自有卷；一次性从 `deploy_backend-source`、`deploy_maven-cache` **只读复制**到自有卷。未挂载/写入 `sconnect_*` 卷，未启动或改动任何 `deploy-*`、`sconnect-*` 容器。`deploy/.local/core.env` 仅由 Compose 运行期引用，未读取、复制或打印内容。
- 独立测试账号：隔离 Core 内新建系统管理员、租户管理员、`SIMULATION_ENGINEER` 各一；仅用工程师账号经 `127.0.0.1:28282` 登录后采集，凭据未写入代码、证据或报告。采集前后 `deploy`/`sconnect` 等项目的容器、卷、网络快照一致（`isolation.unchanged=true`）。
- 实机：Docker `29.10.1`，Windows；正常窗口两副本均经代理处理，故障与恢复窗口交替提交 `two-bus-20kv-v1` 与 `three-bus-20kv-v1`，逐条校验业务结果、历史 `runId` 关联、输入/状态一致与总数增量。

## 2. 三窗口结果（最终采集 `final3`）

证据：[ha01-failover-final3.json](evidence/ha01-failover-final3.json)、[代理访问记录](evidence/ha01-proxy-access-final3.jsonl)；原始命令输出：[采集](evidence/collect-ha01-final3.txt)、[部署](evidence/deploy-ha01.txt)、[账号供给](evidence/provision-ha01.txt)、[冒烟](evidence/smoke-ha01-fixed.txt)。

两场景各 29 次，共 58 次请求。采样内未观察到失败。停机前最后一次与停机后首次请求的发起时间分别相隔约 71 秒和 52 秒，未连续覆盖切换瞬间，无法确定实际中断时长。

| 场景 | 窗口 | 请求 | 成功 | 失败 | 超时 | 成功率 | 采样内连续失败 | 处理副本（成功数） | 历史增量=请求 |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| 停 `simulation-1` | 正常 | 8 | 8 | 0 | 0 | 100% | 未观察到 | sim-1 4 / sim-2 4 | 8=8 |
| 停 `simulation-1` | 故障 | 12 | 12 | 0 | 0 | 100% | 未观察到 | sim-2 12 | 12=12 |
| 停 `simulation-1` | 恢复 | 9 | 9 | 0 | 0 | 100% | 未观察到 | sim-2 6 / sim-1 3 | 9=9 |
| 停 `simulation-2` | 正常 | 8 | 8 | 0 | 0 | 100% | 未观察到 | sim-1 4 / sim-2 4 | 8=8 |
| 停 `simulation-2` | 故障 | 12 | 12 | 0 | 0 | 100% | 未观察到 | sim-1 12 | 12=12 |
| 停 `simulation-2` | 恢复 | 9 | 9 | 0 | 0 | 100% | 未观察到 | sim-1 6 / sim-2 3 | 9=9 |

- 故障窗口目标副本成功数为 0，存活副本完成全部 12 次请求，代理访问记录与 Core 来源 IP 对上；正常窗口两副本各 4 次成功。最终采集无请求失败（`firstFailure=null`），因此未出现客户可见失败窗口与最长不可用时间。
- 恢复耗时以被重启容器实际 `StartedAt` 至被恢复副本首次/第二次成功计（避免把 Docker 引擎排队算作仿真恢复）：

| 场景 | 被恢复副本 | 首次成功 | 两次成功/重新入流 | `start` 命令耗时 | 从发出 start 命令计首次成功 |
|---|---|---:|---:|---:|---:|
| 停 `simulation-1` | sim-1 | 7.942 s | 9.282 s | 96.707 s | 104.376 s |
| 停 `simulation-2` | sim-2 | 11.489 s | 12.869 s | 119.720 s | 130.996 s |

  `start` 命令耗时包含本机 Docker Desktop 控制面排队（命令返回前容器才真正启动）；服务恢复以容器 `StartedAt` 计，两者均保留在证据 `startCmd.startCommandSec`、`containerStartedAtUtc` 与 `secToFirstSuccessFromStartCmd` 中。`stop`/`start` 只通过 `docker compose -p ha01 -f deploy/ha01/compose.ha01.yml` 操作目标副本；未用单容器 restart 冒充切换。
- 全部窗口 `history.ok=true`：一次 Core 受理恰一条历史（成功或失败），`totalAfter-totalBefore=requests`，runId 唯一、无重复写入；成功响应与历史详情输入/状态/数值对应，两节点与三节点算例均校验。三窗口均无超时。

## 3. 首次失败、调整与保留数据

1. 部署首次失败：脚本仓库根多上溯一级，`attempt1`；修正后安装器把 `/dev/null` 当常规 env 文件失败，`attempt2`；改挂载项目内空文件后 [部署成功](evidence/deploy-ha01.txt)。账号供给首次因租户 ID 结构、随后因角色可用的用户查询端点失败，均已修正；原始输出 [attempt1](evidence/provision-ha01-attempt1.txt)、[attempt2](evidence/provision-ha01-attempt2.txt)、[成功](evidence/provision-ha01.txt)。
2. **首次请求失败**：修复前冒烟经 Core 连续两次 503 `SIMULATION_UNAVAILABLE`（[smoke-ha01.txt](evidence/smoke-ha01.txt)，历史落两条失败记录）。原因：代理把 `HealthRouter.next_upstream()` 返回的副本名字符串当作 `Upstream` 对象使用，`AttributeError` 被外层兜底成 503，并连带使继承的 `/health` 探针反复将副本判为不健康。按名称取回 `Upstream` 对象后，同一冒烟两算例均 200、数值正确（[修复后冒烟](evidence/smoke-ha01-fixed.txt)：两节点 `BUS-LOAD` 0.999279，三节点 `BUS-A/B` 0.998395/0.997592）。
3. 调整前 HA 采集：`final` 仅恢复阈值失败（继承的镜像 `/health` 探针会经代理占用轮询配额，且当时把 Docker `start` 排队计为恢复）；`final2` 仅恢复阈值失败（在首个探针前调用 `docker inspect` 查询 `StartedAt`，把慢 CLI 耗时挤进恢复窗口）。原始失败数据保留：[final 证据](evidence/ha01-failover-final.json)、[final2 证据](evidence/ha01-failover-final2.json)及各自采集输出。
4. 调整：代理禁用从仿真镜像继承的 Docker 健康检查（仍显式探测上游）；恢复窗口内减少 `docker logs` 调用；把 `StartedAt` 查询移到探测之后，并分列命令耗时。`final3` 两场景全部通过。最终采集三窗口无失败，故不存在需保留的窗口内首次失败；首次请求失败与调整前后数据均在上述原始文件中，未覆盖或删除。

## 4. DSH 四角色过程与「前后变化」对照

- **DSH 会话与模型**：见脱敏索引 [runner/dsh-sessions.json](runner/dsh-sessions.json)（父会话 `session-aeade5c6-6e20-42b3-b1f9-612acd2d1794` `project-manager`，子会话 `1bfa2882-4a7e-4f3e-bac3-70acaaaddff7` `requirements-analyst`、`b1574d30-a95e-411b-897f-c101a2b0b6c7` `test-engineer`、`d5658c3c-9202-40ce-987e-554b80ec616e` `developer`；模型均为 `deepseek-flash`；交接与红绿日志见 [runner/events.jsonl](runner/events.jsonl) 与 [runner/state.json](runner/state.json)）。
- **人工干预**：仅在启动 DSH 时因 Windows 端口保留改用 `13080`、执行期审批安全命令，以及提交 PR 前将 PowerShell 重定向产生的 17 个非 UTF-8 `.txt` 日志转为 UTF-8（LF）并重算 `SHA256SUMS.git.txt`；未代写被评价的 HA-01 业务或测试实现。

| 原来可能漏什么 | 哪个角色发现 | 改了什么 | 同一组样本前后结果 | 仍有哪些限制 |
|---|---|---|---|---|
| 仅凭 `proxy` 路由单元测试，未覆盖 `Handler._handle()` 把 `next_upstream()` 返回的副本名字符串当 `Upstream` 对象访问的缺陷 | `project-manager` 实机冒烟（`smoke-ha01.txt`） | 修正 `deploy/ha01/proxy.py` 按名称取回 `Upstream` 对象；重跑 41 项冻结测试（`0.067s`）与冒烟 | 同一双算例冒烟：修前 2/2 次 503 `SIMULATION_UNAVAILABLE`（`smoke-ha01.txt`）→ 修后 2/2 次 200 且数值精确匹配（`smoke-ha01-fixed.txt`） | 代理仍为单实例，未覆盖代理自身宕机 |
| 代理容器继承仿真镜像 `/health` Docker 探针占用轮询配额，且恢复窗口把 Docker Desktop `start` 控制面排队与 `docker inspect` 慢调用计入服务恢复耗时 | `project-manager` / `tester` 实机采集（`final`、`final2`） | `compose.ha01.yml` 禁用代理继承健康检查；`collect_ha01.py` 将 `StartedAt` 查询移至探测后并分列 `startCommandSec` 与 `StartedAt` 恢复耗时（修复 2 轮，保留 `final`/`final2`） | 同一双场景三窗口（共 58 次请求）：`final`/`final2` 仅恢复耗时阈值失败 → `final3` 6/6 窗口 100% 通过，`sim-1` `7.942s/9.282s`、`sim-2` `11.489s/12.869s`，历史 1:1 无重复 | `start` 控制面排队约 96–120s 仍存在，已单独披露，不宣称端到端 SLA |
| 安装器路径上溯错误、`/dev/null` 环境变量文件异常及租户/用户查询接口不匹配 | `project-manager` / `developer` 实机部署与供给（`deploy-ha01-attempt1/2`、`provision-ha01-attempt1/2`） | 修正仓库根定位、改用 `deploy/ha01/empty.env`、修正租户 ID 与角色查询端点（部署 2 轮、供给 2 轮） | 同一隔离 `ha01` 拓扑：部署/供给由失败退出 → 全部幂等成功（`deploy-ha01.txt`、`provision-ha01.txt`），且既有 `deploy-*`/`sconnect-*` 零改动（`isolation.unchanged=true`） | 依赖本机已有 `deploy_backend-source`/`deploy_maven-cache` 卷只读复制 |
| PowerShell 5.1 重定向输出为 UTF-16LE/GBK，导致 `check_evidence.py` 报 17 项 `manual review required` | 提交前人工/审核复核 | 17 个 `.txt` 证据转为 UTF-8（LF）并重算 `SHA256SUMS.git.txt`（24/24） | `check_evidence.py` 对本次新增/修改文件：17 项编码阻断 → **0 命中**；`git diff --check` 0 告警 | 仓库基线仍有 208 项既有复核项，不在本任务允许修改范围 |

## 5. 验证命令与版本

- 冻结测试：`python -B -m unittest discover -s tests/resilience -v`，41 项通过（含既有 9 项与新增 32 项 HA 静态/纯逻辑测试）；[修复后重跑输出](evidence/post-fix-unittest.txt)。`docker compose -f deploy/ha01/compose.ha01.yml config --no-env-resolution -q` 退出 0（[输出](evidence/post-fix-compose-config.txt)）。
- `python -B tests/security/check_evidence.py` 对 HEAD `77d23d4` 运行退出 1：`checked_text=1095 review_items=208`，均为本次改动前基线内容（如 `deploy/prepare.py`、`records/sprint-1/B1` 旧脚本、U3/B3 图片），不在本任务允许修改范围，未越权改动；输出中无本次 HA 文件条目（[输出](evidence/check-evidence.txt)）。本次新增/修改的 25 个文件按同一规则自查 0 命中（[自查](evidence/redaction-selfcheck.txt)）。该项为既有基线缺项，不能声称安全校验通过。
- TDD：runner 红阶段 41 项中 32 项因实现缺失失败；`confirm-red` 后实现，runner 首次 green 因 lead 复制路径把 `deploy/ha01` 建成文件而失败，修正落盘后 green 通过（`retries=1`）。green 后为实机缺陷修复了部署脚本、代理、compose 与采集器，并重跑冻结测试（41/41）及实机采集；未改冻结测试或需求判定阈值。
- 既有非功能证据版本沿用：[PERF/SEC/REC/HA 版本与结论索引](../README.md)、[Sprint 3 总索引](../../README.md)。

## 6. 结论边界

- 通过项仅证明：单机 Docker 内，仿真层两副本经内网代理在正常窗口共同服务；停掉任一副本时存活副本接管，启动后被停副本重新入流；每窗口历史一一对应且无重复写入。
- 单点与未覆盖：代理单实例（自身故障无冗余）、Core 单实例、PostgreSQL/Redis 单实例、Docker 宿主机单机均为单点；未验证 kill/崩溃、网络分区、代理/Core/数据库/宿主机故障、跨机部署、滚动升级或零中断承诺。`start` 命令约 1–2 分钟的控制面排队是本次实测环境现象，已与仿真服务恢复耗时分开报告，不据此宣称任何端到端 SLA。
- 本报告为仿真层 HA 结论，不替代 PERF/SEC/REC 原有范围，也不改变其历史证据。
