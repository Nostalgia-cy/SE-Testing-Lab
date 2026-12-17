# B2-DSH-20261217 测试独立回归交接

## 任务 A：独立复跑完成
- 命令：`GIT_CONFIG_COUNT=0 mvn -o -B -ntp -nsu -f app/deliverable/core/src/application/pom.xml -Dtest=SimulationControllerTest,SimulationHistoryControllerTest,SimulationHistoryServiceTest -Dsurefire.failIfNoSpecifiedTests=false test`
- cwd：仓库根目录 `/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab`
- 退出码 0；耗时 20.52 s（实际耗时），Maven Total time 19.401 s。
- 测试：**20 项，0 失败，0 错误，0 跳过**（stdout 与 surefire XML 一致）；分项 SimulationControllerTest 12、SimulationHistoryControllerTest 4、SimulationHistoryServiceTest 4。无测试被跳过。
- 产物（均在 `records/sprint-2/B2/20261217-sprint2/dsh/tester/`）：`command.txt`、`stdout.txt`、`stderr.txt`（仅 328B JDK Unsafe 弃用警告）、`result.txt`。surefire 报告在 `app/deliverable/core/src/application/target/surefire-reports/`（被忽略）。
- 基线：`app/deliverable/core/src/application/pom.xml` 原本就是 M（已修改）状态、记录目录未跟踪；未清理或还原，未改源码/测试。环境无 JDK/离线依赖问题；但系统环境 `GIT_CONFIG_*` 不完整导致 git 直接报错，需 `GIT_CONFIG_COUNT=0`。

## 任务 B：父证据对照
- 一致性自检：`http-verification.txt` 317 条检查全 PASS，与 `checks` 数量一致；`http-evidence.json` 的 SHA-256 与记录一致；7 个成功响应、tenantB、failure、recovery、A1 总数 8 与 `stored-history.txt` 13 行吻合。
- 倍率：**一致**。默认 1.0、0.5/0.75/1/1.25/1.5 均返回正确生效倍率；0.49/1.51 及非数值被拒。按 JSON 原始数值复核：BUS-LOAD 电压递减、LINE-1 负载率递增，解析误差 ≤2.17e-9；独立公式实现本身未复核。
- 两租户隔离：**基本一致，但有不足**。A2 看不到 A1（初始 0、插入受控数据后仅 4 条）、B1 仅 1 条、越权与不存在详情同为 404、伪造 owner 参数被忽略。但“租户 A 两名工程师互不可见”只测了 A2→A1；**未测 A1 看不到 A2 的 4 条同时间戳记录**，不能声称双向“互不可见”。
- 失败留档/拒绝不落库：**一致**。真实 503 后 A1 落 `37e29265…`（倍率 1.2、`SIMULATION_UNAVAILABLE`、无 result），恢复运行 `077aa09e…`，A1 最终 8 条；拒绝后 A1 历史为 0，库中无非法请求行。注意 `stored-history.txt` 的 NOT_CONVERGED/SIMULATION_TIMEOUT 是 A2 的 SQL 受控夹具（`PrepareTieFixtures.java`），不是 API 失败留档；真实联调只覆盖 503，超时/坏响应留档仅模块测试覆盖（README 已声明）。
- 4.4.2.0 迁移：**支持**。日志显示 4.4.1.0→4.4.2.0 并执行 `schema_update.sql`；空库/升级库版本均为 4004002000，索引约束一致，哨兵保留。不足：`upgrade-migration.txt` 仅 7 行摘录；升级前 4004001000、表数 0 仅 README 文字，无原始查询输出。小瑕疵：README:17 写“两个索引”，schema 记录 3 条索引（2 业务+主键唯一），README:69 写三个。
- 同时间戳分页：**一致**。4 条 A2 受控行 `created_at=1797494400456`，真实 HTTP 以 pageSize 1/2/3/20/100 稳定得到 runId 降序 `a004,a003,a002,a001`；成功/失败行反序列化保持原状态。属直接 SQL 插入夹具、仅一组数据。
- 父模块测试 7 类 29 项与我重跑的三类（12/4/4=20）一致；其余 4 类 9 项未重跑。

## 未独立验证范围
- HTTP/S1/pandapower/PostgreSQL/迁移/稳定排序仅审阅父证据，未独立复跑（未读账号文件或密钥）。
- 其余 4 个测试类 9 项、真实下游超时/坏响应、数据库故障、并发与多组同时间戳未覆盖。
- 未深入审查实现代码，仅基于测试与父证据核对；A1→A2 隔离为本轮唯一实质性证据缺口。
