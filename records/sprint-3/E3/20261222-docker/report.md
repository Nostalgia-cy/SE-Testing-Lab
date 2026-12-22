# E3 全栈 Docker 部署、4.4.3.0 升级与双模型非功能复验报告

2026-12-22，5 号 VanadisssSSS，Sprint 3 [#51](https://github.com/k0mondor/SE-Testing-Lab/issues/51)。依据最新 `main`（[`e8eed90`](https://github.com/k0mondor/SE-Testing-Lab/commit/e8eed90)，已合入 `#50` 三节点仿真、`#44` 多算例后端与 4.4.3 迁移、`#53` 多算例控制台）、[Sprint 3 多算例验收计划](../../../../docs/sprint-3-simulation.md)、[部署任务书](../../../../docs/team-plan/06-deployment-evidence.md) 与 [Sprint 3 后端说明](../../../../docs/backend-sprint3.md) 在单机 Docker 全栈环境执行。

## 1. 环境与构建版本

- **代码基线**：`main` `e8eed90`（工作分支 `test/51-e3-docker-verification`）
- **宿主机与 Docker**：Windows 11，Docker Engine `29.10.1`（Linux 容器模式，20 vCPU，约 7.62 GiB / 8,179,585,024 B 可用内存）
- **后端构建**：使用 `se-testing-lab/builder:jdk25-node22` 清空 `deploy_backend-source` 后全量同步编译 `sconnect-4.4.3-SNAPSHOT-boot.jar`（`BUILD SUCCESS`，01:41 min）；`repair-widget-images.mjs` 仅修补构建卷内 `dashboards.json`
- **仿真镜像**：`se-testing-lab/simulation:sprint3-e8eed90`（`sha256:a1781444fb1f94ae63a759fe8388aab514af45b7574a5abd1b4644c38269157c`，运行用户 `10001:10001`，Waitress 2 线程，`OPENBLAS_NUM_THREADS=1`）。构建时 Docker Hub 元数据查询超时；经 `git diff 2e1db8d..e8eed90` 确认 `requirements.txt` 无变更，基于本机已缓存的 `se-testing-lab/simulation:sprint2-2e1db8d` 基础层更新 `case.py`/`service.py` 并通过 `pip check`。
- **测试账号与数据**：隔离创建专用 E3 测试租户与 `SIMULATION_ENGINEER` 账号（密码随机生成，运行结束后已删除，不写入仓库或报告）；原有 `4.4.2.0` 数据库与数据卷全程保留。

## 2. 4.4.2.0 → 4.4.3.0 保卷升级、空库同构与双模型快照

证据：[evidence/dual-model-upgrade.json](evidence/dual-model-upgrade.json)

- **升级前初态（`4.4.2.0`）**：`sc_schema_settings.schema_version = 4004002000`（`PE`），`simulation_history` 共 `515` 条既有双节点记录（`510 SUCCESS`、`3 SIMULATION_TIMEOUT`、`2 SIMULATION_UNAVAILABLE`），抽样核对 3 条哨兵记录（`394d1ec2-...`、`71633ad9-...`、`3e43dbf1-...`）的 `tenant_id`、`user_id`、`load_factor`（`1.25 / 1 / 1`）与状态。
- **自动升级结果（`4.4.3.0`）**：启动 `4.4.3-SNAPSHOT` Core（带 `--install.data_dir=/workspace/deliverable/core/src/application/src/main/data`）后，`MigrationService` 发现 10 个迁移，日志输出 `Version increased from 4.4.2.0 to 4.4.3.0`、`Applied SQL schema update from .../4.4.3.0/schema_update.sql` 与 `System data patch update completed successfully`。
  - 升级后 `schema_version = 4004003000`，新增 `loads_json VARCHAR(512)`、`load_factor` 改为可空、新增双模型互斥约束 `simulation_history_case_input_check`。
  - 原有 `515` 条双节点记录及 3 条哨兵记录的数量、归属、`load_factor` 与状态完整保留且 `loads_json` 为空。
- **空库同构核对**：在同实例创建隔离临时库 `sconnect_e3_clean` 执行仓库 `schema-entities.sql` + `schema-entities-idx.sql`，与升级后的 `sconnect` 库逐项比对 `simulation_history`：**列定义一致（`True`）、索引一致（`True`）、检查约束一致（`True`）**，比对完成后已清理临时库。
- **双模型与混合历史快照（8/8 通过）**：
  - `two-bus-20kv-v1`（`loadFactor=1.25`）与 `three-bus-20kv-v1`（默认及 `BUS-B=1.5 MW` 乱序扰动）均返回 HTTP 200 且收敛；`BUS-B` 增载后 `LINE-2` 负载率升高、`BUS-B` 电压下降，符合潮流物理方向。
  - 混合历史列表返回 3 条记录；双节点详情保留 `loadFactor=1.25` 且省略 `loads`，三节点详情完整还原提交时的 `loads` 数组顺序与数值且省略 `loadFactor`。
- **控制台代理就绪**：`http://127.0.0.1:28100/api/noauth/setup/state` 返回 `HTTP 200 {"status":"READY"}`。

## 3. 双模型安全与依赖检查（SEC-01 / SEC-02 / SEC-03）

脚本：[tests/security/check_runtime_security.py](../../../../tests/security/check_runtime_security.py)（`--include-three-bus`） · 证据：[evidence/security.json](evidence/security.json)

| 检查项 | 结果 | 关键观测 |
|---|---|---|
| SEC-01 端口与网络 | **PASS** | `deploy-simulation-1` 位于 `sconnect_net`，宿主机发布端口数 `0`；`core`(28280)、`console`(28100) 及 8 个基础设施容器均仅绑定 `127.0.0.1`；从 `deploy-core-1` 访问 `http://simulation:8080/health` 返回 `200`。 |
| SEC-02 镜像与依赖 | **PASS** | `deploy-simulation-1` 以非 root `10001:10001` 运行，`pip check` 返回 `No broken requirements found.`，共 32 个锁定依赖包。 |
| SEC-03 双模型校验与防泄漏 | **PASS** | **25/25 用例全部通过**（原 16 项双节点与通用校验 + 新增 9 项三节点校验：缺 `loads`、`loadFactor`/`loads` 混用、双节点带 `loads`、重复 `BUS-A`、`pMw=2.01`/`qMvar=0.61` 越界、未知 `BUS-C`、负荷项额外字段、携带 `loads` 的未知模型均返回 `400 INVALID_INPUT`）；全部响应 0 堆栈/SQL/内网地址/路径泄漏，入口拒绝前后历史总数不变。 |

## 4. 双模型性能复测（PERF-01 / PERF-02）

脚本：[tests/performance/run_perf.py](../../../../tests/performance/run_perf.py) · 证据：[evidence/perf-two-bus.json](evidence/perf-two-bus.json)、[evidence/perf-three-bus-and-history.json](evidence/perf-three-bus-and-history.json)

- **配置**：并发阶梯 `1 / 2 / 4 / 8`，预热 `5 s`，每阶段采样 `15 s`；业务成功均严格校验 HTTP 200、UUID `runId`、`converged=true` 及节点电压/线路负载率在绝对容差内（`1e-8` p.u.、`1e-5` 个百分点）。

### PERF-01A：`two-bus-20kv-v1`（`loadFactor=1.25`）

| 并发 | 请求数 | 业务成功 | 错误率 | 吞吐 (RPS) | P50 (ms) | P95 (ms) | P99 (ms) | Max (ms) | `simulation` 内存 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 77 | 77 | 0.0% | 5.12 | 157.66 | 215.30 | 245.79 | 245.79 | 189.3 MiB |
| 2 | 86 | 86 | 0.0% | 5.70 | 299.43 | 369.68 | 436.90 | 436.90 | 186.3 MiB |
| 4 | 105 | 105 | 0.0% | 6.84 | 541.31 | 640.67 | 679.79 | 727.91 | 187.9 MiB |
| 8 | 94 | 94 | 0.0% | 5.75 | 1312.69 | 1516.80 | 1641.55 | 1641.55 | 180.5 MiB |

### PERF-01B：`three-bus-20kv-v1`（默认负荷 `BUS-A/B = 1.0 MW, 0.3 Mvar`）

| 并发 | 请求数 | 业务成功 | 错误率 | 吞吐 (RPS) | P50 (ms) | P95 (ms) | P99 (ms) | Max (ms) | `simulation` 内存 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 81 | 81 | 0.0% | 5.38 | 153.78 | 188.06 | 228.96 | 228.96 | 184.8 MiB |
| 2 | 88 | 88 | 0.0% | 5.76 | 302.39 | 372.83 | 431.45 | 431.45 | 185.1 MiB |
| 4 | 103 | 103 | 0.0% | 6.68 | 544.44 | 712.53 | 781.39 | 784.66 | 184.1 MiB |
| 8 | 108 | 108 | 0.0% | 6.78 | 1103.53 | 1279.80 | 1336.79 | 1374.05 | 182.3 MiB |

### PERF-02：混合历史分页 `GET /api/simulation/history?page=0&pageSize=20`（固定 798 条混合记录）

| 并发 | 请求数 | 业务成功 | 错误率 | 吞吐 (RPS) | P50 (ms) | P95 (ms) | P99 (ms) | Max (ms) | `core` 内存 | `postgres` 内存 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| 1 | 240 | 240 | 0.0% | 15.95 | 28.17 | 43.00 | 48.03 | 53.52 | 1.778 GiB | 98.59 MiB |
| 2 | 405 | 405 | 0.0% | 26.97 | 32.63 | 56.19 | 72.66 | 109.21 | 2.126 GiB | 93.82 MiB |
| 4 | 539 | 539 | 0.0% | 35.83 | 48.11 | 94.22 | 131.00 | 240.76 | 1.804 GiB | 94.09 MiB |
| 8 | 581 | 581 | 0.0% | 38.53 | 104.87 | 201.04 | 267.60 | 380.17 | 1.815 GiB | 94.69 MiB |

**对比结论**：新增三节点算例未引入明显求解性能退化，双节点与三节点在 4–8 并发下均饱和于 `~6.7–6.8 RPS`（瓶颈仍为单副本 Waitress 2 线程 + Python GIL + 每次新建 pandapower 网络），容器内存稳定在 `180–189 MiB`；混合历史查询（798 条记录）测试前后条数一致，8 并发达 `38.53 RPS`、P95 `201.04 ms`。

## 5. 故障恢复与高可用复测（REC-01 / REC-02 / HA-01）

脚本：[tests/resilience/run_resilience.py](../../../../tests/resilience/run_resilience.py) · 证据：[evidence/resilience.json](evidence/resilience.json)

- **REC-01（停启 `deploy-simulation-1`，保卷）**：
  - 停服时间 `2026-12-22T05:16:12.715Z`，故障窗口连续 3 次返回 `504 SIMULATION_TIMEOUT`（2015–2028 ms，且全部正确落库，历史 `799 -> 802`）；期间 `GET /api/auth/user`（27.8 ms）与既有历史详情（37.1 ms）均保持 `200`。
  - 启动时间 `05:16:23.003Z`，启动初期 1 次探测返回 `503 SIMULATION_UNAVAILABLE`（32.1 ms）；**3.69 s** 首次求解成功，**7.80 s** 健康检查转 `healthy`，**7.98 s** 连续 3 次成功，`passed=true`。
- **REC-02（保卷重启 `deploy-core-1`）**：
  - `05:16:31.295Z` 重启至 `05:17:16.310Z` 恢复 `READY`，耗时 **45.02 s**（19 次探测不可用）。
  - 历史总数保持 `806 -> 806`，重启前最新记录详情返回 `200`；另核对重启前写入的乱序三节点记录（`BUS-B=1.5 MW, BUS-A=1.0 MW`），重启后详情仍精确返回原顺序 `loads` 快照与 `converged=true`。重启后新仿真成功（284.9 ms，历史增至 `807`）。
- **HA-01（多副本切换）**：登记为 **BLOCKED**（当前 Compose 为单副本 `deploy-simulation-1` 与单副本 `deploy-core-1`，未配置内部负载均衡与多副本切换；单容器重启结果仅证明恢复能力，不代表高可用）。

## 6. 限制与跨成员待结项

- 单机 Docker 环境无多副本冗余（HA-01 阻塞），且压测每阶梯采样 15 秒；如需多节点或更长稳态压测需另行安排。
- 外部未结项继续跟踪：`#55`（S3 两份 DSH 会话归档校验不一致）、`#54`/`#57`（同学 4 Sprint 2/3 独立功能回归待合入）、`#59`（此前离线 77 项与归档核验 PR 待合入）。
