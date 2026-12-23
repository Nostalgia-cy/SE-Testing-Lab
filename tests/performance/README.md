# 性能测试（PERF-01 / PERF-02）

本目录按[测试规范](../../docs/testing.md)与[非功能测试方案](../nonfunctional-plan.md)提供可复跑的压测脚本 `run_perf.py`。

## 运行方式

仅在隔离的本地测试环境运行。测试账号通过环境变量传入，禁止写入仓库：

```powershell
$env:SC_SIM_USER = "<simulation-engineer-email>"
$env:SC_SIM_PASS = "<password>"
python -B tests/performance/run_perf.py --base-url http://127.0.0.1:28280 --load-factor 1.25 --warmup-sec 10 --stage-sec 20 --levels 1,2,4,8 --page-size 20
```

## 覆盖与判定

- **PERF-01 (`POST /api/simulation/run`)**：固定 `two-bus-20kv-v1` 与 `loadFactor`，逐级递增并发。业务成功同时校验 HTTP 200、有效 UUID `runId`、`converged=true` 及节点电压/线路负载率在 [G0 v2](../../docs/simulation-contract-v2.md) 容差内（`1e-8` p.u.、`1e-5` 个百分点）。
- **PERF-02 (`GET /api/simulation/history`)**：在固定历史条数下按 `page=0&pageSize=20` 递增并发查询。每次响应（含初始、阶段、末次，均为 `page=0`）经 `validate_history_response(status, text, expected_total, page=0)` 校验：HTTP 200、JSON 可解析且含 `totalElements`、`totalElements` 必须为非负 `int`（`bool`→`total_bool`、`str`→`total_string`、其它类型→`total_not_int`、负数→`total_negative`）、`data` 为数组（`bad_data`）、`page=0` 且 `total>0` 时首页 `data` 不得为空（`empty_first_page`）、任意页 `len(data)` 不得超过总数（`rows_exceed_total`）、阶段响应的 `totalElements` 须等于初始总数，不等→`total_changed`；末次响应调用 `validate_history_response(st1, txt1, None)`，只校验响应本身合法性，不要求 `totalElements` 等于初始值（合法但总数变化时 `historyAfterReason="ok"`，是否相等仅决定 `historyUnchanged`）。首页空页判定只适用于 `page=0`，越末空页（非首页 `data=[]`）合法、不误判。不校验 `totalPages`/`hasNext`/`pageSize` 一致性、排序、行字段与内容，也不要求 `len(data) == total`。
- **PERF-02 报告字段**：`perf02` 保留 `historyTotalBefore`、`historyTotalAfter`、`historyUnchanged`、`warmup`、`stages`，并新增 `historyAfterValid`（末次校验是否通过）、`historyAfterReason`（末次校验 reason，成功为 `ok`，否则保留原始码）；`historyUnchanged` 定义为 `historyAfterValid and historyTotalAfter == historyTotalBefore`，末次响应非法时不再仅因 totalElements 相等而记为 `true`。末次校验失败不抛异常、不改变退出码；初始校验失败仍抛 `RuntimeError`（消息含 `status=`、`reason=`、`err=`）且不写报告。
- **旧 PERF 记录与新离线样本**：`records/` 下既有 PERF 记录保留不改、不回填新字段；其 `historyUnchanged` 仅比较经强制转换的 `totalElements`，`totalElements` 类型合法性、首页 `data` 非空、行数不超总数、末次响应 `ok`/业务成功、末次丢弃的 reason、`totalPages`/`hasNext`/`pageSize`、行内容与排序等均为**未校验**。`tests/performance/history_quality/` 的新离线样本为合成反例，不代表当时线上存在坏数据。
- 每阶段结束自动采样 `deploy-core-1`、`deploy-simulation-1`、`sconnect-postgres-1`、`sconnect-redis-1` 的 CPU 与内存用量。
