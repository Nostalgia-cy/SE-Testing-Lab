# Sprint 2 汇报材料与演示步骤

## 第二轮目标和调用链

4.4.3 增量覆盖 R09 负载倍率和结果对照、R10 本人仿真历史。沿用工程师入口，在控制台发起请求。Core 鉴权、校验并保存运行记录，通过隔离网络调用 pandapower 求解服务。展示时将 [逻辑架构](../../../docs/architecture.md) 与本轮实际 Docker 拓扑并排，版本和环境来自 [联调报告](20261218-local-integration/report.md)。

## 用一次操作串起需求与验证

| 演示步骤 | 可展示结果 | 证据 |
| --- | --- | --- |
| 工程师登录，检查固定算例，使用默认倍率运行 | `1.0`，成功结果及运行编号。线路负载率显示 `30.1627%` | [真实运行响应](20261218-local-integration/evidence/api-responses.json) |
| 运行倍率 `0.5` 与 `1.5`，输入一次越界值 | 对照基准。BUS-LOAD 显示约 `0.999600`、`0.998798` p.u.，LINE-1 显示约 `15.0753`、`45.2623`%。非法项禁止提交 | [真实浏览器日志](20261218-local-integration/evidence/browser.txt) |
| 在历史翻页，按运行编号打开详情 | UTC 时间、倍率与状态可核对。同毫秒记录按运行编号降序 | [成功截图](20261218-local-integration/evidence/history-success.png) · [真实同毫秒响应](20261218-local-integration/evidence/live-ties.json) |
| 打开预先保存的真实超时记录，演示按提示刷新后运行合法倍率 | 受理后下游超时返回 `504`，详情保留安全错误码。恢复后同倍率新运行返回 `200` | [真实失败截图](20261218-local-integration/evidence/history-failure-live.png) · [真实故障日志](20261218-local-integration/evidence/live-outage-core.txt) |
| 退出并登录同租户另一名工程师 | 第二账号的空历史与原账号记录隔离 | [浏览器换号及权限日志](20261218-local-integration/evidence/browser.txt) |

现场开始前确认控制台目标地址、候选版本、求解器健康状态、工程师账号和样例历史。停顿实验的固定版本截图可直接作为备用材料。正式彩排与备用录屏在 Sprint 3 与同学 5 协调。

## 开发过程和材料索引

- 展示倍率红测中的请求遗漏 `loadFactor` 和参数校验失败，随后同组测试转绿。再展示扩展到历史后的 10 项请求测试、10 项 API 契约检查与真实浏览器回归。 [倍率红灯](20261218-local-integration/evidence/request-red.txt) · [对应绿灯](20261218-local-integration/evidence/request-green.txt) · [本轮记录](20261218-local-integration/report.md)
- Sprint 1 的四角色交接用既有真实记录举例。Sprint 2 已归档四角色补审查，含独立复测和三项审查后回归。 [Sprint 2 四角色记录](20261218-local-integration/dsh/README.md)三轮汇报中的独立系统回归数字由同学 4 提供，非功能、部署和恢复数据由同学 5 提供，组长确认后纳入最终 PPT。 [Sprint 1 四角色记录](../../sprint-1/U1-b/20261215-g0/report.md) · [分工和三轮计划](../../../docs/team-plan/01-overall-plan.md)
- 本轮隔离环境的真实求解、受理留档和会话隔离用于说明前端及接口行为。故障截图对应真 `504`，列表查询失败、部分延迟和未收敛显示使用受控响应。
