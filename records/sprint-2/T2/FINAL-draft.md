# Sprint 2 FINAL 初稿（仅第二阶段）

本稿只引用已有证据，不执行第三阶段 T11/T12/FINAL 全量回归。

| 用例域 | 唯一 ID/来源 | 脚本或记录版本 | 当前状态 | 待补项 |
|---|---|---|---|---|
| BASE 原版静态回归 | `BASE-STATIC-API/PARITY/UI`；`tests/baseline/run_offline.py` | X DSH 实际 HEAD `2da00ec`；原版源码锚点按 X 报告记录 | 通过：23 项静态断言 | 登录、设备上报、规则触发、展示需隔离原版运行环境 |
| SIM 浏览器实测 | `SIM-DEFAULT`、`SIM-BOUNDARY`、`SIM-RANGE`、`SIM-HISTORY`；`browser-20261220.md` | 本地 Console/Core；B 浏览器记录 | 部分通过：B 实际完成 1.0/0.5/1.5、详情和 1.51 前端拒绝 | 后端非法输入、不落库、分页、并发、A/B/C 隔离 |
| SIM API 契约 | `SIM-TYPE`、`SIM-PAGING`、`SIM-TENANT-LIST`、`SIM-TENANT-DETAIL`；`results.json` | `tests/e2e/verify_t2_contract.py` | 未执行：缺工程师 Token，未计 8/8 | 组长协调 A/B/C 后在 `be66b19`/独立测试库补跑 |
| X 原平台回归 | `X-R-01`~`X-R-08`；`dsh/X-20261220/X-report.md` | X DSH `ready-for-human`；红/绿门禁均留档 | 静态 23 项通过；运行项 X-R-03~06 阻塞 | 原版实例、专用账号/设备凭据、HTTP transport |
| INT/故障恢复参考 | `B2-20261218-review-fixes` Issue30 记录 | 父证据，非同学4本轮独立复跑 | 可引用为参考，不计本轮独立通过 | 需组长确认是否可作为阶段签收依据；本轮未重跑停服 |

## 阶段统计口径

- T2 原 8 组接口检查：4 组浏览器部分通过，4 组未执行；本次不写“8/8 独立通过”。
- X DSH 合成盲判 4 条：X-01 无效、X-02 证据不足、X-03 无效、X-04 通过；不计系统测试通过数。
- X 真实/静态用例：2 组静态通过，4 组运行项阻塞，2 组入口自检通过但不计系统通过数。
- 当前未发现已确认的产品缺陷；主要剩余风险是版本不可追溯、账号/隔离环境缺失及故障恢复未由同学4本轮独立复测。
