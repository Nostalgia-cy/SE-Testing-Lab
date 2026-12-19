# Sprint 2 后端接口、历史与迁移说明

本文对应同学 2 的 B2-a/B2-b（Issue #26），在 Sprint 1 的 `POST /api/simulation/run` 上增加负载倍率、历史落库、分页列表和详情。角色分配、运行鉴权和第一轮的内部客户端、错误映射规则保持兼容，基础约定见 [Sprint 1 后端说明](backend-sprint1.md)。本文描述当前分支，不代表依赖已经合并或组长已完成验收。

## 依赖与版本

- 真实倍率计算依赖同学 1 的 Issue #17 / 草稿 PR #18，本分支联调使用其提交 `2ead691` 的 `/simulate` 契约。PR #18 当时仍是草稿且与 `main` 有冲突；本分支不修改其源码、依赖锁文件或部署配置。
- core 的 Maven 版本由 `4.4.1-SNAPSHOT` 统一升到 `4.4.2-SNAPSHOT`，包内规范化版本因此由 `4.4.1.0` 变为 `4.4.2.0`。工程现有迁移选择区间是“旧库版本 < 迁移版本 ≤ 新包版本”；若沿用旧包版本，已记录 `4.4.1.0` 的 Sprint 1 库不会自动执行任何新迁移。仓库内 81 个 POM 同步修改以保持 core、connectivity、edgeruntime 的父版本及模块版本一致，没有外部依赖版本变化。
- 新布局由空环境安装脚本 `schema-entities.sql` / `schema-entities-idx.sql` 创建；升级由 `V4_4_2_0Migration` 和 `upgrade/lts/4.4.2.0/schema_update.sql` 创建。已发布的 `4.4.1.0` 迁移文件恢复原内容，避免通过改写历史槽位掩盖旧库不会升级的问题。

## 运行接口

`POST /api/simulation/run` 仍需 `SIMULATION_ENGINEER` 的真实登录令牌，只允许本租户工程师。请求必须是 `application/json`，正文不超过 4096 字节，只接受一个对象，不允许额外字段、重复键或尾随内容。可省略倍率：

```json
{"caseId":"two-bus-20kv-v1"}
```

也可以显式提交有限 JSON 数值 `loadFactor`，包含下界和上界 `[0.5, 1.5]`：

```json
{"caseId":"two-bus-20kv-v1","loadFactor":1.25}
```

省略时有效值为 `1.0`。布尔值、字符串、空值、对象、数组、非有限或溢出数值、越界值、重复键以及 `tenantId`、`userId`、`runId`、`endpoint` 等额外字段均返回 `400 INVALID_INPUT`，不会调用下游或写历史。未知算例在 core 入口返回 `404 UNKNOWN_CASE`，也不属于受理请求。

core 只向下游转发固定 `caseId` 和规范化后的可选 `loadFactor`。省略输入时内部正文仍为 `{"caseId":"two-bus-20kv-v1"}`，由下游默认；显式输入才带数值。身份、令牌、租户、`runId`、客户端地址和页面原文都不转发。下游返回 200 时 core 仍严格校验固定节点、线路、有限数值和 `converged=true`，成功响应增加实际生效的 `loadFactor`：

```json
{
  "runId": "875273ae-d5c2-45b2-8d09-a69fab2749c6",
  "caseId": "two-bus-20kv-v1",
  "loadFactor": 1.25,
  "converged": true,
  "buses": [
    {"id": "BUS-SLACK", "voltagePu": 1.0},
    {"id": "BUS-LOAD", "voltagePu": 0.998998431842}
  ],
  "lines": [
    {"id": "LINE-1", "loadingPercent": 37.710981201}
  ]
}
```

单位保持为电压标幺值 p.u. 和线路负载率百分比。原有状态与安全错误映射不变；倍率失败、下游 5xx、无效 200 和超时都不返回部分成功结果。真实数值对照由同学 1 的独立解析参考给出，电压绝对容差 `1e-8 p.u.`，线路负载率绝对容差 `1e-5` 个百分点。

## 受理、失败与重复提交

只有通过认证、角色、租户、媒体类型、正文大小、JSON 语法和全部输入校验的请求才被受理。受理时在调用下游前生成独立随机 UUID `runId`，并取得一次 UTC 接受时间；同一个 `runId` 贯穿日志、成功响应和记录。

| 情形 | 用户结果 | 是否新增历史 | 持久化内容 |
|---|---|---:|---|
| 成功，包括 200 的有效计算结果 | 200 | 是 | `SUCCESS`，完整安全成功响应 JSON |
| 下游报告不收敛或返回受控失败 | 对应 4xx/5xx | 是 | 最终枚举状态，安全 `errorCode`，无结果 JSON |
| 连接失败、请求超时或线程中断 | 503 / 504 / 503 | 是 | `SIMULATION_UNAVAILABLE`、`SIMULATION_TIMEOUT` 或安全错误码 |
| 下游 5xx、无效 200、状态与码不匹配 | 502 | 是 | `SIMULATION_BAD_RESPONSE`，不保留下游正文或诊断 |
| 未登录、无权限、错误媒体类型、过大正文、坏 JSON、非法参数 | 401/403/413/415/400 | 否 | 无记录 |
| 合法类型但未知算例，由 core 入口拒绝 | 404 | 否 | 无记录 |

当前不支持幂等键或去重。客户端重新提交同一逻辑输入只要再次被受理，就获得新的 `runId` 并新增一条记录；网络超时后自动重试还可能产生额外记录，页面不能凭输入相同认定是同一次运行。相反，同一个 `runId` 是主键，生成后不会被覆盖。

结果 JSON 上限为 **8192 UTF-8 字节**，失败只保留安全错误码，不保存异常栈、下游原文、地址或凭证。正常固定算例结果约 264 字节，远低于限制。若历史数据库不可用，core 不会把未落库的请求伪装成成功，也不会在持久化异常后再次调用求解器。服务层把 DAO 运行时异常统一包装，平台以 HTTP 500 `GENERAL` 和固定安全消息 `Simulation history storage failed` 响应，不把数据库约束误报成客户端 400，也不返回约束名、SQL、地址或驱动异常。此实现的写历史与响应同步，没有离线补偿队列；已经完成的计算在写入失败时不会返回，客户端重试会生成新的 `runId`，属于当前明确限制。

## 数据模型与迁移

`simulation_history` 字段：

| 字段 | 类型 | 约束与含义 |
|---|---|---|
| `run_id` | UUID | 主键，与当次响应、日志一致 |
| `tenant_id`, `user_id` | UUID NOT NULL | 仅由服务端认证身份取得，记录归属 |
| `case_id` | VARCHAR(128) NOT NULL | 当前固定 `two-bus-20kv-v1` |
| `load_factor` | DOUBLE PRECISION NOT NULL | 数据库检查闭区间 `[0.5, 1.5]` |
| `created_at` | BIGINT NOT NULL | UTC epoch 毫秒，取请求受理时间而非数据库本地时间 |
| `status` | VARCHAR(32) NOT NULL | 数据库只允许：`SUCCESS`、`INVALID_INPUT`、`UNKNOWN_CASE`、`PAYLOAD_TOO_LARGE`、`UNSUPPORTED_MEDIA_TYPE`、`NOT_CONVERGED`、`SIMULATION_BAD_RESPONSE`、`SIMULATION_UNAVAILABLE`、`SIMULATION_TIMEOUT` |
| `result_json` | VARCHAR(8192) | 成功时为完整公开响应 JSON，且 `octet_length(result_json) <= 8192`；失败必须为空 |
| `error_code` | VARCHAR(64) | 失败时数据库要求 `error_code = status`；成功必须为空 |

数据库检查约束保证倍率范围、状态白名单、结果/错误二选一、错误码与失败状态一致，以及结果按 UTF-8 字节而非仅字符计数限制在 8192 内。`idx_simulation_history_owner_page (tenant_id, user_id, created_at DESC, run_id DESC)` 服务归属过滤及稳定分页；`idx_simulation_history_owner_run (tenant_id, user_id, run_id)` 服务带归属条件的详情查询。主键自动提供 `run_id` 唯一索引。

升级只在启动时由既有 `SystemPatchApplier` / `MigrationService` 完成，不需要手工 SQL。空库由安装器直接创建完整布局；旧库的 `sc_schema_settings.schema_version` 若为 `4004001000`（4.4.1.0），新包会选中 `4.4.2.0`，执行幂等建表和索引后写入 `4004002000`。DDL 失败时版本不会提前标记，可供下一次启动安全重试。

## 历史列表与详情

仅 `SIMULATION_ENGINEER` 可访问，而且始终以认证上下文中的 `tenantId`、`userId` 同时过滤。`SYS_ADMIN`、`TENANT_ADMIN`、`CUSTOMER_USER` 均为 403；同租户另一工程师或其他租户工程师看不到、也无法按 ID 读出记录。管理员没有跨用户查询能力。

`GET /api/simulation/history?page=0&pageSize=20`：

- `page` 从 0 开始且不小于 0；`pageSize` 为 1–100；默认 `0` / `20`。不合法范围返回 `400 INVALID_INPUT`。
- 固定按 `createdAt` 降序、同一时刻再按 `runId` 降序（等价于数据库 UUID 排序），翻页期间顺序确定。超出末页返回空 `data`，总数和总页数保持实际值。
- `totalPages` 为空时为 0；`hasNext` 表示当前页之后是否至少还有一页。

`data` 中一条真实的失败摘要形如：

```json
{
  "runId": "37e29265-b32d-4039-9004-a95953190398",
  "caseId": "two-bus-20kv-v1",
  "loadFactor": 1.2,
  "createdAt": "2026-12-17T08:01:11.226Z",
  "status": "SIMULATION_UNAVAILABLE",
  "errorCode": "SIMULATION_UNAVAILABLE"
}
```

返回对象顶层由 `data` 数组以及 `totalElements`、`totalPages`、`hasNext` 三个分页字段组成；上面的单条示例不代表实际页长或总数。

列表只含摘要，不含 `result`；失败项带 `errorCode`，成功项省略 `errorCode`。

`GET /api/simulation/history/{runId}` 返回同一所有者的一条记录。`runId` 必须是规范的 8-4-4-4-12 十六进制 UUID（十六进制大小写均可），否则为 `400 INVALID_INPUT`；不存在、属于同租户其他用户或属于其他租户时，统一为 `404 HISTORY_NOT_FOUND` / “历史记录不存在”，调用方不能通过响应区分隐藏记录与不存在记录。成功详情包含与列表相同的字段和 `result`，`result` 与当次响应等价；失败详情无 `result`，只有安全 `errorCode`。时间由存储的 UTC 毫秒生成 ISO-8601 `Z` 表示。

记录由数据库保存完整公开结果，不依赖重新调用 S1 才能查询详情。列表摘要不返回大段结果；大小上限和 SQL 归属条件也由 DAO/Service 保留，避免仅依赖控制器检查。

## 配置与限制

S1 地址和超时沿用 Sprint 1：`simulation.endpoint=http://simulation:8080/simulate`、`simulation.connect-timeout-ms=2000`、`simulation.request-timeout-ms=5000`，不自动重试。角色、`runId`、结果和分页参数均不需要新增配置或生成客户端文件。

当前固定算例只演示一条两节点、单线路网络，`loadFactor` 同步缩放下游有功和无功；core 不自行重新计算潮流，只校验数值有限、结构和倍率，数值正确性由 S1 与独立参考负责。历史是单边同步写入，不提供删除、导出、跨用户审计或按字段搜索。以上范围需在 Sprint 3 回归和同学 4、5 的系统及非功能验证中继续检查。
