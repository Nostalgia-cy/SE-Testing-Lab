# HA-01 单机双副本切换采集

隔离的 Compose 项目 `ha01`：`proxy`、`simulation-1/2`（同一 `se-testing-lab/simulation:sprint3-e8eed90` 镜像，无宿主端口）、`core`（仅 `127.0.0.1:28282:28280`）、项目内 `postgres`/`redis`。凭据只在运行期引用 `deploy/.local/core.env`；本目录脚本与证据不读取、不打印、不保存其内容。

## 前置

- 本机已有 `.local/core.env`、`deploy_backend-source` 与 `deploy_maven-cache` 卷（来自既有 deploy 构建）、`se-testing-lab/builder:jdk25-node22`、`se-testing-lab/simulation:sprint3-e8eed90`、`postgres:16-alpine`、`redis:7-alpine`。若本机 postgres/redis 标签不同，用 `HA01_POSTGRES_IMAGE`、`HA01_REDIS_IMAGE` 覆盖（不拉镜像）。
- 设置账号环境变量（成对，缺任一项即失败）：`HA01_ADMIN_EMAIL/PASSWORD`、`HA01_TENANT_ADMIN_EMAIL/PASSWORD`、`HA01_ENGINEER_EMAIL/PASSWORD`；采集只用工程师账号。

## 命令（仓库根）

```powershell
python -B deploy/ha01/deploy_ha01.py up
python -B deploy/ha01/deploy_ha01.py provision
python -B deploy/ha01/collect_ha01.py --label final
```

- `up`：一次性只读复制 `deploy_backend-source` 与 `deploy_maven-cache` 到自有卷 `ha01_backend-source`/`ha01_maven-cache`（maven 缓存为空时才复制；安装器离线 `mvn -o` 与依赖解析需要它，运行期只用自有卷；如不接受可改为联网自举或预置自有缓存），启动 postgres/redis，空库时在项目内运行安装器（`SC_QUEUE_TYPE=in-memory`、`DATABASE_TS_TYPE=sql`、`ZOOKEEPER_ENABLED=false`、`SC_ENV_FILE=/dev/null` 保留数据源覆盖），再启动 core/proxy/两副本并等待 `/api/noauth/setup/state` 为 `READY` 或 `ACCOUNT_REQUIRED`。不删除卷、不拉镜像。
- `provision`：`ACCOUNT_REQUIRED` 时调用 `setup/complete` 建初始管理员；经 `POST /api/tenant`、`POST /api/user?sendActivationMail=false`、`GET /api/user/{id}/activationLink`、`POST /api/noauth/activate` 依次确保租户管理员与 `SIMULATION_ENGINEER`；以登录/租户标题查找实现幂等，日志只输出状态与角色。
- `collect_ha01.py`：快照 `deploy`/`sconnect`/`sconnect_dev`/`sconnect-stack` 的容器、卷、网络；顺序执行 `stop-simulation-1`、`stop-simulation-2` 两场景，各含 normal/fault/recovery 三窗口；故障窗口从 `stop` 返回后开始，恢复窗口从 `start` 返回后开始并轮询至被恢复副本 ≥2 次成功且两副本均在服务，再补 3 次成功探测。每窗口前后读历史总数并 `reconcile_history` 对账；成功探针经唯一请求体匹配代理 `outcome=success` 的 `upstream`。`label` 仅 `[a-z0-9-]+`，已有同名证据即拒绝；退出 0 当且仅当两场景通过、隔离未变、历史对账通过。异常时 `finally` 尽力 `start` 被停副本并写部分证据。

证据输出到 `records/sprint-3/E3/20261223-ha01/evidence/ha01-failover-<label>.json` 与 `ha01-proxy-access-<label>.jsonl`。调整阈值或运行方式后请换 label（如 `first-failure`、`final`），不要覆盖已有证据。

## 代理

`proxy.py` 仅标准库：监听 8080，`HA01_UPSTREAMS` 默认 `simulation-1:8080,simulation-2:8080`；每副本每 0.5s 探测 `GET /health`（200 且 `status=ok`），连接超时 0.5s、上游请求超时 2.5s、整体预算 4.5s；健康副本轮询，未收到响应时最多重试一次；全部不健康返回 503 `SIMULATION_UNAVAILABLE`，上游超时返回 504 `SIMULATION_TIMEOUT`。每个客户端请求向 stdout 写一行 `ha01-access/v1` JSON，健康探测不写；不记录请求头、鉴权、Cookie。

## 边界

仅验证单机内仿真层 `stop`/`start` 切换与恢复；代理、Core、PostgreSQL/Redis、Docker 宿主机均为单点，不构成端到端高可用。未覆盖 kill/崩溃、网络分区、代理/Core/DB/宿主机故障、跨机部署与滚动升级。
