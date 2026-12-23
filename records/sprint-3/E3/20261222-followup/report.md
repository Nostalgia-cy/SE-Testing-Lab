# E3 补证复验报告 · 原始证据、干净空库部署与新版性能复测

2026-12-22，5 号 VanadisssSSS，Sprint 3 [#51](https://github.com/k0mondor/SE-Testing-Lab/issues/51)。依据最新 `main`（[`218fd6e`](https://github.com/k0mondor/SE-Testing-Lab/commit/218fd6e)，含组长 `a877e44` 严格有限数值校验修订）逐项补齐 [组长复核](../20261222-docker/review.md) 指出的四项补证要求：

1. 升级库 515 条旧记录、3 条哨兵归属与 `4.4.2.0 -> 4.4.3.0` 原始迁移日志；
2. `deploy-core-1` 重启前后三节点乱序扰动快照原始响应；
3. 独立空库完整干净部署全流程（`SconnectInstallApplication` 安装 → 隔离 Core 启动 → `ACCOUNT_REQUIRED` → `setup/complete` → `READY` → R01 权限链建号 → 双模型实算与混合历史）；
4. 使用组长修复后的新版 `tests/performance/run_perf.py` 重跑双模型与混合历史在线性能复测。

## 1. 升级原始状态与迁移日志

- **原始数据库状态**：[evidence/upgrade-db-state.txt](evidence/upgrade-db-state.txt)
  - 保留 `sc_schema_settings`（`4004003000 / PE`）、`\d simulation_history` 完整表定义/索引/检查约束、Sprint 2 既有租户（`1b7d4520-fb86-11f1-b8da-436f9eb8e7f3`）完整保留的 **515 条**历史（`510 SUCCESS`、`3 SIMULATION_TIMEOUT`、`2 SIMULATION_UNAVAILABLE`）及 3 条哨兵记录（`394d1ec2-...`、`71633ad9-...`、`3e43dbf1-...`）的原始 `psql` 输出。
- **原始迁移日志**：[evidence/migration-logs.txt](evidence/migration-logs.txt)
  - 保留 `deploy-core-1` 在 `2026-12-22T05:09:07Z–05:09:10Z` 执行 `4.4.2.0 -> 4.4.3.0` 自动升级的完整 12 行 `MigrationService` / `SystemPatchApplier` 日志。

## 2. 重启后三节点乱序快照原始响应

- **证据**：[evidence/post-restart-3bus-snapshot.json](evidence/post-restart-3bus-snapshot.json)
- 提交乱序扰动请求 `[{"busId":"BUS-B","pMw":1.5,"qMvar":0.3},{"busId":"BUS-A","pMw":1.0,"qMvar":0.3}]`（`runId = f9639bee-423d-4285-b166-01b3d68f541b`，HTTP 200）。
- 执行 `docker restart deploy-core-1`，**46.95 s** 恢复 `READY` 后重新登录并查询 `GET /api/simulation/history/f9639bee-423d-4285-b166-01b3d68f541b`，返回 HTTP 200，`loads` 数组顺序与数值精确保持提交顺序，省略 `loadFactor`，`result` 与重启前原始运行响应完全一致（`orderAndResultPreserved = true`）。

## 3. 完整干净空库部署验证（`sconnect_e3_fresh`）

- **原始安装与比对日志**：[evidence/clean-deploy.txt](evidence/clean-deploy.txt)
- **端到端响应证据**：[evidence/clean-deploy-e2e.json](evidence/clean-deploy-e2e.json)
- **执行流程与结果**：
  1. 在 `sconnect-postgres-1` 创建全新空库 `sconnect_e3_fresh`，使用独立随机 `CACHE_KEY_PREFIX`，在 `se-testing-lab/builder:jdk25-node22` 容器内执行正式 `SconnectInstallApplication`（`script/deploy/install.sh`），退出码 `0`，`sc_schema_settings` 直接落库 `4004003000 / PE`。
  2. 将新库 `simulation_history` 与保卷升级后的 `sconnect` 库逐项比对：**`columns_match=True`、`indexes_match=True`、`constraints_match=True`**。
  3. 启动隔离容器 `deploy-core-clean-e3`（`127.0.0.1:28281`），首访 `/api/noauth/setup/state` 返回 `{"status":"ACCOUNT_REQUIRED"}`；调用 `/api/noauth/setup/complete` 后转为 `{"status":"READY"}`。
  4. 按 R01 权限链依次经 `SYS_ADMIN` 建租户与 `TENANT_ADMIN`、经 `TENANT_ADMIN` 建 `SIMULATION_ENGINEER` 并激活登录（期间同时实测确认 `SYS_ADMIN` 直接创建 `SIMULATION_ENGINEER` 会被拒绝返回 `403`）。
  5. 以新工程师身份经 `http://simulation:8080` 依次完成 `two-bus-20kv-v1` 与 `three-bus-20kv-v1` 真实求解（均 HTTP 200 收敛）并核对 `GET /api/simulation/history` 返回 `totalElements = 2`（`allPassed = true`）。验证完毕已移除临时容器与临时库，未影响既有 `sconnect` 库。

## 4. 新版 `run_perf.py` 双模型与混合历史在线性能复测

- **前置单测**：`python -B -m unittest discover -s tests/performance -v`（组长新增的 24 个非法测量反例 + 正例校验）全部通过（`Ran 1 test ... OK`）。
- **证据**：[evidence/perf-two-bus.json](evidence/perf-two-bus.json)、[evidence/perf-three-bus-and-history.json](evidence/perf-three-bus-and-history.json)
- **采样配置**：预热 `5 s`，每并发阶梯采样 `15 s`（受限于单机 15 s 采样窗口，仅作当前候选环境观测基线，不推断深层瓶颈）。

### 双节点 `two-bus-20kv-v1`（`loadFactor=1.25`）

| 并发 | 请求数 | 业务成功 | 错误率 | 吞吐 (RPS) | P50 (ms) | P95 (ms) | P99 (ms) | Max (ms) | `simulation` 内存 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 82 | 82 | 0.0% | 5.46 | 141.33 | 183.02 | 210.13 | 210.13 | 130.1 MiB |
| 2 | 88 | 88 | 0.0% | 5.84 | 284.19 | 341.67 | 379.61 | 379.61 | 131.3 MiB |
| 4 | 123 | 123 | 0.0% | 8.06 | 440.44 | 535.30 | 600.40 | 634.05 | 133.6 MiB |
| 8 | 130 | 130 | 0.0% | 8.17 | 920.49 | 1062.03 | 1099.88 | 1115.39 | 133.3 MiB |

### 三节点 `three-bus-20kv-v1`（默认负荷 `BUS-A/B = 1.0 MW, 0.3 Mvar`）

| 并发 | 请求数 | 业务成功 | 错误率 | 吞吐 (RPS) | P50 (ms) | P95 (ms) | P99 (ms) | Max (ms) | `simulation` 内存 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 85 | 85 | 0.0% | 5.66 | 140.23 | 169.23 | 224.69 | 224.69 | 133.5 MiB |
| 2 | 94 | 94 | 0.0% | 6.18 | 267.23 | 352.61 | 386.45 | 386.45 | 134.8 MiB |
| 4 | 119 | 119 | 0.0% | 7.70 | 466.72 | 564.65 | 600.48 | 618.58 | 133.4 MiB |
| 8 | 121 | 121 | 0.0% | 7.65 | 987.61 | 1079.59 | 1125.99 | 1131.94 | 135.5 MiB |

### 混合历史分页 `GET /api/simulation/history?page=0&pageSize=20`（固定 895 条记录）

| 并发 | 请求数 | 业务成功 | 错误率 | 吞吐 (RPS) | P50 (ms) | P95 (ms) | P99 (ms) | Max (ms) | `core` 内存 | `postgres` 内存 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| 1 | 239 | 239 | 0.0% | 15.91 | 28.81 | 37.79 | 50.60 | 69.09 | 1.674 GiB | 117.7 MiB |
| 2 | 359 | 359 | 0.0% | 23.86 | 33.27 | 58.59 | 72.78 | 142.29 | 1.837 GiB | 117.6 MiB |
| 4 | 465 | 465 | 0.0% | 30.85 | 53.16 | 105.61 | 136.63 | 172.26 | 1.941 GiB | 118.3 MiB |
| 8 | 534 | 534 | 0.0% | 35.51 | 108.55 | 224.50 | 293.28 | 362.68 | 1.614 GiB | 120.5 MiB |

## 5. Git 字节校验与边界

- 本目录使用 [SHA256SUMS.git.txt](SHA256SUMS.git.txt) 直接记录 Git blob（`git show HEAD:<path>`）的 SHA-256，避免 Windows 工作区换行转换差异。
- `HA-01` 仍为单副本阻塞（`BLOCKED`），`#54`（T2 INT 遗留）与 `#55`（S3 两份 DSH 会话校验）仍由对应成员跟进。
