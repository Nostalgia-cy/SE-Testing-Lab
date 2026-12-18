# SConnect Sprint 2 · U2 本地联调交接

2026-12-18，`feat/u2-simulation-history` 本地候选验证。前端基线 `c049f1fa7b187125f7f9f1f9151f46c0272ac376` 加本地 U2 改动，Core 取 #27 的 `8f13a3b00702da3e3259c0fd108c942911d6f0f6`，求解服务取 #18 的 `2ead691e0a9e18a2c215d24e988705a7a79230af`，契约取 #33 的 `b7d327a5e92367fea3bc26cc3f285df9238d2c7a`。用例 U2-01 至 U2-12 的期望与实际记录见下表。 [B2 后端](https://github.com/k0mondor/SE-Testing-Lab/pull/27) · [G0 v2](https://github.com/k0mondor/SE-Testing-Lab/pull/33)

Core `127.0.0.1:28380`，控制台 `127.0.0.1:28300`，独立 Docker 网络 `sconnect-u2-net` 和新装 PostgreSQL 数据库 `sconnect_u2`。Core 使用仓库现有安装器，运行时指定其数据目录，控制台用 `VITE_GLOB_API_URL=/api` 通过 Vite 代理访问 Core。7 个测试身份覆盖系统管理员、两租户管理员、普通客户以及 A1、A2、B1 工程师。账号文件仅放在权限受限的临时目录。镜像、运行时和产物校验值见 [versions.txt](evidence/versions.txt)。

从该 Core 的 `/v3/api-docs` 导出的 OpenAPI 共 721 路径，SHA-256 为 `b604614f3297dd7d6651784fb9fcd12d430d350a6a2be5fe17e7bcd0792e0516`。导出时关闭独立的设备 HTTP Transport，使控制台客户端沿用原有范围。生成结果增加两个历史路由，服务端的 `ResponseEntity<?>` 使 OpenAPI 将返回体声明为通用对象，前端按契约校验分页、摘要和详情。现有契约 10 项、请求 10 项和完整应用 TypeScript 检查通过。 [生成日志](evidence/openapi.txt) · [契约日志](evidence/api-contract.txt) · [请求日志](evidence/request-tests.txt) · [类型检查](evidence/typecheck.txt)

| 清单 | 输入与预期 | 实际及证据 |
| --- | --- | --- |
| U2-01、02、04 | 省略与传 1.0 应等价；0.5、1.25、1.5 使用本轮生效倍率，电压和负载率按 G0 容差核对 | **真实通过。** 原始 5 次运行和详情见 [api-responses.json](evidence/api-responses.json)。真实浏览器验证 100px 蓝色输入框、6 位电压和 4 位负载率。 |
| U2-03、10 | 页面拦清空及越界；Core 拒绝 0.4999、1.5001、null、false、字符串 1.0；拒绝前后历史总数相同 | **真实通过。** 5 次非法 POST 均为 400 `INVALID_INPUT`。合法运行用返回的编号查到原结果。 [api.log](evidence/api.txt) |
| U2-05 | 双击只提交一次；新运行显示新结果 | **真实通过。** 浏览器对比 0.5、1.5，双击只到达 Core 一次，第一次结果仅在历史中保留。 [browser.log](evidence/browser.txt) |
| U2-06 | 失败后清旧结果，超时时先刷新历史，合法输入可重跑 | **真实通过。** 暂停隔离求解容器后，浏览器在 5097 ms 收到 504 `SIMULATION_TIMEOUT` 并显示先查看历史的提示。容器恢复后用相同倍率 1.2 重跑，返回 200。 [真实故障复验日志](evidence/live-outage.txt) · [受控浏览器日志](evidence/browser.txt) |
| U2-07 | 加载、真空历史和查询失败分别反馈，失败可重试 | **通过。** A2 真空历史，以及浏览器受控延迟、500 和真实重试。 [browser.log](evidence/browser.txt) |
| U2-08 | 列表与详情编号、倍率、UTC、状态一致，失败只显示安全错误 | **真实通过。** 成功详情和运行响应一致；失败摘要与详情一致，保留 UTC 时间、倍率和安全错误码，省略结果字段。 [成功详情截图](evidence/history-success.png) · [真实失败详情截图](evidence/history-failure-live.png) · [受控失败详情截图](evidence/history-failure-controlled.png) |
| U2-09 | 0 起始页码，默认 20 条，上一页、下一页、末页和超末页；同毫秒按 UUID 降序 | **真实通过。** 基础批次 26 条分两页，无重复，超末页保留总数。12 次并发真实求解生成两组同毫秒记录，各 5 条。用每页 1 条复核组内顺序。 [分页原始响应](evidence/api-responses.json) · [同毫秒原始响应](evidence/live-ties.json) |
| U2-11、12 | 本人可读；同租户他人、跨租户及不存在详情统一 404；登录角色受限；换号后旧响应不得显示 | **真实通过。** 匿名 401，非工程师 403，A2/B1 得到与不存在相同的 404。在同一浏览器延迟 A1 的真实详情响应，退出并登录 A2 后释放响应；页面保持 A2 的空历史。 [api.log](evidence/api.txt) · [browser.log](evidence/browser.txt) |

## 真实故障留档复验

2026-12-18 18:32（北京时间），工程师 A1 通过完整控制台提交固定算例，倍率 1.2。短暂停顿本次独立求解容器时，已有历史仍返回 200，记录数为 50。Core 在 `2026-12-18T10:32:05.553Z` 受理运行 `bd30ec2c-5798-4ee6-b7a3-42fbbe9d5be5`，下游约 5 秒后超时。列表和详情如实显示 `SIMULATION_TIMEOUT`，历史增至 51 条。

恢复求解容器后，同一倍率得到 200，运行编号为 `11393e43-d196-41f4-863e-2e7030525673`，历史增至 52 条。原失败记录仍可查到。容器复核为健康运行。 [浏览器实测日志](evidence/live-outage.txt) · [Core 日志](evidence/live-outage-core.txt) · [原始响应](evidence/live-outage-responses.json) · [页面截图](evidence/history-failure-live.png)

## 复跑

保留相同候选版本，使用自己的隔离测试数据库和账号。空库可用 #27 的 `records/sprint-2/B2/20261217-sprint2/provision_sprint2.py` 初始化两租户账号；把私有账号文件设为 `ACCOUNTS_FILE`。以下命令在仓库根运行，浏览器命令需要 Playwright 1.66.0 与对应 Chromium。将 `PLAYWRIGHT_PACKAGE` 设置为已安装的 `playwright` 包目录，`U2_EVIDENCE_DIR` 指向新建的输出目录。正常页测试应先运行 `verify-api.py` 准备样本。

```sh
record="$PWD/records/sprint-2/U2/20261218-local-integration"
out="$(mktemp -d)"
export CORE_URL=http://127.0.0.1:28380
export U2_CONSOLE_URL=http://127.0.0.1:28300
export U2_EVIDENCE_DIR="$out"
export U2_EVIDENCE="$out/api-responses.json"
export TIE_EVIDENCE="$out/live-ties.json"

python3 "$record/verify-api.py"
python3 "$record/verify-live-ties.py"
node app/script/test/ui/simulation-history-live.mjs
node --experimental-strip-types --test app/deliverable/webconsole/src/apps/console/tests/simulation-request.test.mjs
# 用受认证的 Core /v3/api-docs 导出的文件作为 <spec.json>
# bash app/script/gen/openapi-client.sh --spec /absolute/path/to/spec.json
```

真实故障复验使用 `node "$record/verify-live-outage.mjs"`。脚本通过完整控制台运行，会短暂停顿并自动恢复 `sconnect-u2-simulation`，要求本机保留本轮隔离网络、容器及测试账号。

在同时包含 #27 Core 与本次生成客户端的候选工作树中，从 `app` 运行 `python -B -m unittest discover -s script/test -p test_api_contract.py -v`。完整前端类型检查使用 `pnpm -F webconsole typecheck`。本机 Docker 内首次类型检查因内存限制退出 137，随后在宿主机调用同一锁定依赖的 `vue-tsc --noEmit --skipLibCheck` 通过。首次及中间浏览器日志已保留，其中包含开发代理变量、主题颜色和浏览器断言的调整。组内统一候选环境仍需复跑。

## PR 前检查

| 检查 | 结果 |
| --- | --- |
| `pnpm -F webconsole build` | 生产构建退出 0。首次容器资源不足，释放隔离开发服务的占用后复跑成功。 [首次](evidence/production-build-initial.txt) · [复跑](evidence/production-build-retry.txt) |
| API、UI、parity 离线套件 | 对照 #27 候选分别通过 10、6、7 项。 [离线套件](evidence/offline-suites.txt) |
| naming、scripts、service-types、endpoints、widgets、OpenAPI | 各检查退出 0。端点检查使用 #27，OpenAPI 检查使用固定版本的实际导出。 [应用检查](evidence/app-checks.txt) |
| Java 离线模块套件 | #27 候选补齐 Surefire 与 JUnit 启动器后，`bash script/test/run.sh java` 通过。 [首测](evidence/java-suite-initial.txt) · [第一次复测](evidence/java-suite-retest-1.txt) · [通过结果](evidence/java-suite.txt) |
| 仓库结构相关检查 | 本机运行部署配置 17 项（6 项跳过）、运行记录采集 4 项和 Bash 构建脚本语法检查。Windows 专用检查交由仓库的 GitHub Actions。 [结构检查](evidence/structure-checks.txt) |

## DSH 四角色补审查

四个实际预设的脱敏会话、交接与测试输出已归档。测试工程师独立复跑 10 项请求测试通过。评审后的默认倍率回包、UUID 大小写与分页校验分别补了回归用例，作者复跑 13 项通过。 [四角色记录和复测](dsh/README.md)

## 原始结果与交付边界

倍率红测为在 Sprint 1 基线上执行新增的 U2 倍率断言后产生的有效失败，实际差异是请求遗漏倍率以及非法值进入请求。随后同组测试全部通过。历史请求验证增加至 10 项。浏览器和类型检查首测及复测分别保留，环境配置、资源和选择器问题没有计为功能 TDD 红灯。 [红灯](evidence/request-red.txt) · [对应绿灯](evidence/request-green.txt)

本记录覆盖前端、Core 与求解器的隔离联调。前端没有更改公共锁文件或部署配置。团队统一候选的独立系统回归、部署与非功能验收、三轮最终 PPT 仍需按各任务负责人和组长流程补齐。
