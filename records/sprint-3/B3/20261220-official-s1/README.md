# Sprint 3 后端：正式 S1 候选复验

执行日期：2026-12-20。范围：用同学 1 的正式三节点服务候选 [PR #50](https://github.com/k0mondor/SE-Testing-Lab/pull/50)复验同学 2 的 [PR #44](https://github.com/k0mondor/SE-Testing-Lab/pull/44) 后端。本轮没有修改产品源码、模块测试、迁移或部署配置，只新增验证脚本与运行证据。

## 结论

PR #44 的 Core 与正式 S1 候选兼容，原先“仅用临时参考服务联调”的缺口已补上。对 PR #50 的精确提交 `362b80a9835d71e9758d5149b92464ae2bf6ab04` 运行真实 Core、真实 PostgreSQL、真实账号与官方 Waitress/pandapower 服务，最终脚本 **exit 0**：**198 项逻辑检查全部通过，验证器统计 174 条逐项 PASS 输出，另有 1 条汇总行**。检查按子断言分组，因此逻辑检查数多于逐项 PASS 行数，二者均写入 `formal-s1-http-evidence.json`。

- 被测后端为 PR #44 当前提交 `f27e74b8b32a7739baae08e5fc74232b1ed108ca`，可启动包为 `sconnect-4.4.3-SNAPSHOT-boot.jar`。
- 正式 S1 从 `origin/pr50` 用 `git archive` 提取至隔离临时目录，以 `app.deliverable.productservices.simulation.service:app` 启动。没有导入或启动上一轮 `reference_service.py`。
- 证据记录的是 PR #50 **候选提交**；其合入状态、组长 review 和最终镜像版本以 GitHub/后续部署为准。本轮不等同于同学 4 的独立数值与系统验收，也不代替同学 5 的 Docker/非功能验收。

## 正式 S1 版本与独立测试

PR #50 提交信息：`feat(simulation): solve three-bus loads and verify #44 against radial sweep (#46)`。本次验证环境为 macOS arm64、Temurin JDK 25.0.2、CPython 3.13.2、pandapower 3.5.6、Flask 3.1.3、Waitress 3.0.2、PostgreSQL 16.16。完整版本与官方关键文件摘要见 `environment.txt`、`official-s1-source.sha256`。

在提取的正式候选上独立复跑其四组测试：case 2、http 10、factor 4、three 4，合计 **20/20 通过**，见 `official-s1-tests.txt`。随后正式服务仅作为 Core 的内部下游，由 `verify_official_s1.py` 启动、停止和恢复。`official-s1-service.txt` 两次 `Serving on http://127.0.0.1:18150` 分别对应首次启动与停服后的恢复。

## 真实账号、控制器与数据库结果

| 复验项 | 实测结果 | 证据 |
|---|---|---|
| 真实建号与登录 | 在全新 4.4.3 数据库通过真实 HTTP 创建两租户、管理员、客户及三名工程师并激活；`engineer_a1`、`engineer_a2` 同租户，`engineer_b1` 属另一租户。脚本用随机临时密码真实登录并核对 authority | `formal-s1-provision.txt`、`formal-s1-http-verification.txt`；临时账号文件未归档 |
| 旧记录兼容 | 新库预置一条 4.4.2 形态的双节点成功记录；真实列表/详情仍返回 `loadFactor=1.25`、省略 `loads`，详情结果与 runId 正确 | `formal-s1-http-verification.txt`、`formal-s1-stored-history.txt` |
| 双节点兼容 | 经正式 S1 运行默认倍率和 1.5 两组请求，均 200、公开六字段、`converged=true`、节点/线路 ID 正确；详情结果等于当次响应、历史省略 `loads`。默认 BUS-LOAD 为 `0.9991989968543008 p.u.`、LINE-1 为 `30.16272930776498%`；1.5 倍率为 `0.9987977407815526 p.u.` / `45.26227028175638%` | `formal-s1-http-verification.txt`、`formal-s1-http-evidence.json` |
| 三节点多场景 | 经正式 S1 完成默认、仅提高 B 有功、仅改变 B 无功、B 有功/无功同时变化、全零负荷、B/A 上界逆序六组；全部 200 且 `converged=true`，公开 `loads` 快照保持提交顺序和数值 | `formal-s1-http-verification.txt`、`formal-s1-http-evidence.json` |
| 三节点数值 | 脚本用文档参数的径向固定点独立计算，再与 Core 返回的正式 S1 结果按节点/线路 ID 比较；最大电压绝对误差 `2.22e-16 p.u.`、最大负载率误差 `4.65e-12` 个百分点，均远小于 `1e-8` / `1e-5` 容差。全零负荷为全 1 p.u.、两线路 0%。这是后端开发自测，不是同学 4 独立验收 | `formal-s1-http-verification.txt`、`verify_official_s1.py` |
| 成功历史与快照 | 每个双节点/三节点成功响应的详情均可按 `runId` 读取，`result` 与当次公开响应等价。三节点详情/列表返回提交时 `loads`、无 `loadFactor`；双节点保留 `loadFactor`、无 `loads` | `formal-s1-http-verification.txt`、`formal-s1-http-evidence.json` |
| 入口拒绝 | 缺 loads、混用倍率与 loads、双节点带 loads、重复 bus、P/Q 越上界、布尔 P、伪造 owner、未知模型携带 loads、重复 loads 键均返回 400 `INVALID_INPUT` 固定安全文案；普通未知 caseId 仍为 404 `UNKNOWN_CASE`。拒绝前后 A1 历史数不变 | `formal-s1-http-verification.txt` |
| 租户与用户隔离 | A2 看不到同租户 A1 的记录；B1 仅见自己一条三节点成功；A2/B1 读 A1 详情、A1 读 B1 详情均为统一 404 `HISTORY_NOT_FOUND`；伪造 tenantId/userId 查询参数不扩权 | `formal-s1-http-verification.txt`、`formal-s1-http-evidence.json` |
| 真实停服与恢复 | 停止正式 S1 后，A1 合法三节点请求返回 503 `SIMULATION_UNAVAILABLE`，同时新增失败历史：保留提交时 loads 快照和安全错误码，无 result/loadFactor。重新启动**同一个正式 S1 候选**后原请求成功并另存一条结果，失败与恢复记录均保留 | `formal-s1-http-verification.txt`、`formal-s1-http-evidence.json`、`formal-s1-core-trace.txt` |
| 分页与落盘 | 最终 A1 共 11 条（旧记录 1、双节点 2、三节点成功 6、失败 1、恢复 1），B1 1 条；pageSize 1/2/3/100 与末页遍历均稳定。数据库共 12 行：双节点 3 行均有 factor、loads 为 NULL；三节点 9 行均 factor 为 NULL、loads_json 为规范快照，失败行 result 字节数为 0 | `formal-s1-stored-history.txt`、`formal-s1-http-evidence.json` |

Core 应用日志同时记录每次受理与结束：11 次受理/完成，其中停服那次为 `CONNECTION_REFUSED`、HTTP 503、`SIMULATION_UNAVAILABLE`，随后恢复为 200。仅归档与仿真相关的脱敏日志行，见 `formal-s1-core-trace.txt`。

## 执行说明与失败尝试

最终运行的命令骨架如下；数据库口令、临时账号、令牌只存在于本机权限受限的临时文件，未写入仓库。

```sh
git archive origin/pr50 app/deliverable/productservices/simulation | tar -x -C "$S1_REPO_ROOT"

CORE_URL="$LOCAL_CORE" \
ACCOUNTS_FILE="$PRIVATE_ACCOUNTS_FILE" \
EVIDENCE_JSON="$OUT/formal-s1-http-evidence.json" \
S1_VENV="$PRIVATE_VENV/bin" \
S1_REPO_ROOT="$S1_REPO_ROOT" \
S1_LOG="$OUT/official-s1-service.txt" \
S1_PORT=18150 \
"$PRIVATE_VENV/bin/python" -B records/sprint-3/B3/20261220-official-s1/verify_official_s1.py \
  > "$OUT/formal-s1-http-verification.txt" 2>&1
```

运行前需在全新安装的 4.4.3 临时库通过真实 HTTP 建号，并预置一条属于 `engineer_a1` 的旧双节点记录（runId `10000000-0000-0000-0000-000000000099`、loadFactor 1.25），与原 Sprint 3 验证的前置条件一致。正式 Core 使用当前 boot JAR、独立临时 PostgreSQL、官方 S1 使用隔离提取源码；原始实现证据目录的临时参考服务保持不动。

保留的两次早期尝试均为验证环境准备问题，不是后端或正式 S1 产品行为失败：

- `attempt1-missing-legacy-fixture.*`：新库尚未预置旧记录，脚本在旧记录条数 0≠1 处停止；补上夹具后继续。登录与角色检查当时均通过。
- `attempt2-wrong-waitress-path.*`：启动变量指向虚拟环境根目录而非 `bin`，`waitress-serve` 路径不存在，正式服务尚未启动；修正环境变量后重跑。

两次错误输出与退出码均保留。最终 `formal-s1-http-verification.exit` 为 **0**，最终证据来自修正后的完整执行。

## 证据索引与边界

- `verify_official_s1.py`：本次正式 S1 验证脚本。
- `formal-s1-http-verification.txt` / `.exit`：最终逐项 PASS 输出与退出码 0。
- `formal-s1-http-evidence.json`：脱敏的实际双节点/三节点响应、失败详情、恢复结果、参考误差和检查名。
- `formal-s1-stored-history.txt`：最终临时库逐行查询（含初始旧记录及所有官方 S1 运行）。
- `formal-s1-core-trace.txt`：最终 Core 的仿真受理/完成/失败分类日志。
- `formal-s1-provision.txt`、`official-s1-service.txt`、`official-s1-tests.txt`：真实账号建号状态、正式服务两次启动与正式服务测试。
- `environment.txt`、`official-s1-source.sha256`、`SHA256SUMS.txt`：版本、正式候选源码摘要与本目录完整性清单。

本轮没有改变实现，也未开启新的 DSH 四角色开发任务；原实现阶段实际 DSH 会话、独立 34/34 复跑及报告完整保留在 [原 Sprint 3 证据目录](../20261219-sprint3/dsh/README.md)。本目录是候选接入后的真实联验增量，不覆盖或删除 12 月 19 日使用临时参考服务的原始记录，也不把开发自测写成最终验收。页面/浏览器、同学 4 独立功能与数值验收、同学 5 Docker/升级/非功能验证、组长对未知状态码和 PR 的最终确认仍由相应成员完成。
