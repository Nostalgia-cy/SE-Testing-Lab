# E3 部署与验收记录

|任务|作者|依据与记录|状态|
|---|---|---|---|
|候选环境固定|同学 5|[#51](https://github.com/k0mondor/SE-Testing-Lab/issues/51) · [12 月 20 日预检](20261220-preflight/report.md) · [校验清单](20261220-preflight/SHA256SUMS.txt)|配置、合并及离线回归通过，归档有差异，当时尚未纳入 #53|
|主分支与完整前端候选复验|同学 5|[12 月 20 日晚报告](20261220-integration/report.md) · [测试输出](20261220-integration/tests.txt) · [归档差异](20261220-integration/audit.txt) · [校验清单](20261220-integration/SHA256SUMS.txt)|主分支与 #53 组合无冲突，离线 77 项通过，S3 两份会话待 #55 复核|
|B3 与 T2 候选归档复核|同学 5|[12 月 21 日报告](20261221-archive/report.md) · [核验结果](20261221-archive/results.txt) · [校验清单](20261221-archive/SHA256SUMS.txt)|#58 早期 B3 43/43 匹配。#57 的 T2 为 4 项部分通过、4 项未执行，索引待协调。#55 仍待验|
|合入主分支后复验|同学 5|[12 月 21 日晚报告](20261221-main/report.md) · [测试记录](20261221-main/tests.txt) · [归档输出](20261221-main/archive.txt) · [校验清单](20261221-main/SHA256SUMS.txt)|e8eed90 离线 77/77。8 份清单 95/95，另计 S3 会话 2/4，#55 待复核。尚未签收全栈|
|候选部署与升级|同学 5|[#51](https://github.com/k0mondor/SE-Testing-Lab/issues/51) · [12 月 22 日全栈实测报告](20261222-docker/report.md) · [双模型证据](20261222-docker/evidence/dual-model-upgrade.json) · [安全证据](20261222-docker/evidence/security.json) · [双节点性能](20261222-docker/evidence/perf-two-bus.json) · [三节点与历史性能](20261222-docker/evidence/perf-three-bus-and-history.json) · [恢复证据](20261222-docker/evidence/resilience.json) · [原清单](20261222-docker/evidence/SHA256SUMS.txt) · [组长复核](20261222-docker/review.md)|作者报告在 `e8eed90` 完成 4.4.2.0→4.4.3.0 保卷升级（515 条旧记录完整保留）、空库同构比对、25 项双模型安全检查、双模型与混合历史压测及单容器恢复；HA-01 当时单副本登记 BLOCKED，现由 2026-12-23 双副本实测替代|
|复核补证与干净部署|同学 5|[#51](https://github.com/k0mondor/SE-Testing-Lab/issues/51) · [12 月 22 日晚补证报告](20261222-followup/report.md) · [升级库原始状态](20261222-followup/evidence/upgrade-db-state.txt) · [迁移日志](20261222-followup/evidence/migration-logs.txt) · [重启快照](20261222-followup/evidence/post-restart-3bus-snapshot.json) · [干净部署日志](20261222-followup/evidence/clean-deploy.txt) · [干净部署实测](20261222-followup/evidence/clean-deploy-e2e.json) · [新版双节点性能](20261222-followup/evidence/perf-two-bus.json) · [新版三节点与历史性能](20261222-followup/evidence/perf-three-bus-and-history.json) · [Git 字节清单](20261222-followup/SHA256SUMS.git.txt)|按组长复核在 `218fd6e` 补齐 515 条旧记录/哨兵/迁移日志原文、重启后三节点乱序快照原文、全新空库完整安装启动实测（`allPassed=true`）及新版 `run_perf.py` 双模型与混合历史复测（0% 错误）；HA-01 当时仍为 BLOCKED，现由 2026-12-23 实测替代|
|HA-01 双副本切换与非功能收尾|同学 5|[#67](https://github.com/k0mondor/SE-Testing-Lab/issues/67) · [实测报告](20261223-ha01/report.md) · [最终采集](20261223-ha01/evidence/ha01-failover-final3.json) · [代理访问记录](20261223-ha01/evidence/ha01-proxy-access-final3.jsonl) · [需求](20261223-ha01/requirements.md) · [DSH 会话索引](20261223-ha01/runner/dsh-sessions.json) · [Git 字节清单](20261223-ha01/SHA256SUMS.git.txt)|在独立 `ha01` 项目部署内网代理+两副本+隔离 Core（127.0.0.1:28282、`sconnect_ha01`、独立账号）；先停启 simulation-1、再停启 simulation-2，两场景三窗口均通过、历史一一对应无重复；结论仅仿真层，代理/Core/数据库/宿主机为单点；首次失败与调整前后原始数据保留|
|Issue #55 归档复验|同学 5|[#51](https://github.com/k0mondor/SE-Testing-Lab/issues/51) · [#55](https://github.com/k0mondor/SE-Testing-Lab/issues/55) · [复验报告](20261224-audit55/report.md) · [原始输出](20261224-audit55/verify-77d23d4.txt)|在包含 PR `#65` 的主分支候选 `77d23d4` 执行 `verify.py 77d23d4`，4/4 PASS（exit 0）；原 `#52` 预检归档保留未改|

## 非功能实测版本与结论

| 项目 | 实际版本 | 证据 | 结论 |
|---|---|---|---|
| PERF | `218fd6e`（证据提交 `92d3fd6`） | [双模型性能](20261222-followup/evidence/perf-two-bus.json) · [三节点与混合历史](20261222-followup/evidence/perf-three-bus-and-history.json) | 新版 `run_perf.py` 复测双模型与混合历史，错误率 0%；沿用 `20261222-followup` 报告，不重写原数据 |
| SEC | `e8eed90`（证据提交 `b866936`） | [安全证据](20261222-docker/evidence/security.json) | 25/25 双模型校验通过，响应无堆栈/SQL/内网地址/路径泄漏；沿用 `20261222-docker` 报告范围 |
| REC | `e8eed90`（证据提交 `b866936`） | [恢复证据](20261222-docker/evidence/resilience.json) | 单副本停启与 Core 重启恢复（REC-01/02）通过；HA-01 当时为 BLOCKED，以 HA 行替代 |
| HA | `77d23d4` + 本次未提交工作区改动（`test/67-ha01-failover`） | [最终采集](20261223-ha01/evidence/ha01-failover-final3.json) · [报告](20261223-ha01/report.md) · [Git 字节清单](20261223-ha01/SHA256SUMS.git.txt) | 两场景三窗口均通过：正常双副本服务、停任一副本另一副本接管、恢复后重新入流；历史一一对应无重复；仅仿真层，代理/Core/数据库/宿主机均为单点 |

注：HA-01 结论仅覆盖单机仿真层两副本 `stop`/`start` 切换与恢复；20261222 及更早记录中的 HA-01 BLOCKED 为当时部署状态，未改动历史报告。
