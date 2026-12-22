# E3 部署与验收记录

|任务|作者|依据与记录|状态|
|---|---|---|---|
|候选环境固定|同学 5|[#51](https://github.com/k0mondor/SE-Testing-Lab/issues/51) · [12 月 20 日预检](20261220-preflight/report.md) · [校验清单](20261220-preflight/SHA256SUMS.txt)|配置、合并及离线回归通过，归档有差异，当时尚未纳入 #53|
|主分支与完整前端候选复验|同学 5|[12 月 20 日晚报告](20261220-integration/report.md) · [测试输出](20261220-integration/tests.txt) · [归档差异](20261220-integration/audit.txt) · [校验清单](20261220-integration/SHA256SUMS.txt)|主分支与 #53 组合无冲突，离线 77 项通过，S3 两份会话待 #55 复核|
|B3 与 T2 候选归档复核|同学 5|[12 月 21 日报告](20261221-archive/report.md) · [核验结果](20261221-archive/results.txt) · [校验清单](20261221-archive/SHA256SUMS.txt)|#58 早期 B3 43/43 匹配。#57 的 T2 为 4 项部分通过、4 项未执行，索引待协调。#55 仍待验|
|合入主分支后复验|同学 5|[12 月 21 日晚报告](20261221-main/report.md) · [测试记录](20261221-main/tests.txt) · [归档输出](20261221-main/archive.txt) · [校验清单](20261221-main/SHA256SUMS.txt)|e8eed90 离线 77/77。8 份清单 95/95，另计 S3 会话 2/4，#55 待复核。尚未签收全栈|
|候选部署与升级|同学 5|[#51](https://github.com/k0mondor/SE-Testing-Lab/issues/51) · [12 月 22 日全栈实测报告](20261222-docker/report.md) · [双模型证据](20261222-docker/evidence/dual-model-upgrade.json) · [安全证据](20261222-docker/evidence/security.json) · [双节点性能](20261222-docker/evidence/perf-two-bus.json) · [三节点与历史性能](20261222-docker/evidence/perf-three-bus-and-history.json) · [恢复证据](20261222-docker/evidence/resilience.json) · [原清单](20261222-docker/evidence/SHA256SUMS.txt) · [组长复核](20261222-docker/review.md)|作者报告在 `e8eed90` 完成 4.4.2.0→4.4.3.0 保卷升级（515 条旧记录完整保留）、空库同构比对、25 项双模型安全检查、双模型与混合历史压测及单容器恢复；HA-01 单副本登记 BLOCKED|
