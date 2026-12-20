# T2 review follow-up · 2026-12-20

## Scope

本次跟进 PR #43 的 reviewer 意见，扩展独立 Core 入口并核对当前本地候选环境。扩展检查包括：

- 正常历史页、`pageSize=1` 的首/末页和超末页空页；
- `createdAt`、`runId` 降序稳定性；
- 非法请求前后历史总数和 `runId` 集合不变；
- 交替倍率、重复运行和四路并发运行的数值与独立 `runId`；
- 原有倍率、非法输入、历史详情、UUID 和可选双账号隔离断言。

## Local verification

| 项目 | 实际结果 |
| --- | --- |
| 脚本编译 | 通过：`python3 -B -m py_compile tests/e2e/verify_t2_contract.py` |
| 帮助信息 | 通过：`python3 -B tests/e2e/verify_t2_contract.py --help` |
| JSON 记录格式 | 通过：`python3 -m json.tool records/sprint-2/T2/results.json` |
| 差异空白检查 | 通过：`git diff --check` |
| API 契约回归 | 10/10 通过 |
| upstream parity 回归 | 7/7 通过 |
| 本机 Core 健康检查 | `GET /actuator/health` 返回 200 / `UP` |
| 真实 T2 HTTP 执行 | 未执行：当前会话只有系统管理员页面登录态，没有可安全传入的工程师令牌 |

真实 T2 执行不能用系统管理员替代工程师角色，也不能从浏览器会话或数据库提取令牌。获得专用令牌后，运行 `README.md` 中的命令并把脱敏 stdout/stderr、退出码和候选 SHA 追加到本目录。

## 外部复核线索

组长在 [PR #43 review](https://github.com/k0mondor/SE-Testing-Lab/pull/43#pullrequestreview-6423251783) 说明已在候选 `537762a` 和三个工程师账号上复跑原脚本，倍率、非法输入、历史及用户/租户隔离通过。该信息保留为外部复核线索，不冒充本成员的原始执行记录；原始输出未随 review 提供。

## 未伪造的阻塞项

求解器异常、失败历史、停服分类和恢复后重试需要在统一候选版本上停止/恢复仿真服务并留存真实响应；X/Y/INT 三次 DSH 任务需要项目 DSH 入口产生实际任务 ID、会话导出和交接记录。当前环境与权限不足以生成这些证据，因此 results.json 仍保留未执行状态。
