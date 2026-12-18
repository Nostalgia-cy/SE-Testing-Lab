# U1-b 提交前复验

2026 年 12 月 16 日在 macOS ARM 上复验。控制台从干净工作树 `f6113c532f377e1bd5d76184a94352b9cb6d0129` 构建，使用 Node 24.12.0、pnpm 11.16.0 和 Chromium（Playwright 1.66.0）。联调的 G0 基线为 `442ba2c`，core 为 [#10](https://github.com/k0mondor/SE-Testing-Lab/pull/10) 的 `2f7cdfe`，仿真镜像为 [#12](https://github.com/k0mondor/SE-Testing-Lab/pull/12) 的早期候选 `e76c589`，部署取自 [#14](https://github.com/k0mondor/SE-Testing-Lab/pull/14) 的早期候选 `df67396`，本机另外配置了独立 Docker 网络和安装数据目录。#12 和 #14 已合并。对照当前 `main`，已实测的 #12 仿真目录仅有 README 差异。

## 接口契约与页面回归

从本机 core 取得 OpenAPI 3.1 后，运行仓库生成脚本更新声明和 API 索引。控制台通过生成接口的认证请求封装调用 `POST /api/simulation/run`；调用保留原始 HTTP 状态，用于识别无效成功响应。登录范围和 #10 候选的角色声明一致。

| 检查 | 实际执行的命令及位置 | 结果 |
|---|---|---|
| 文档同步 | 仓库根目录运行 `python3 app/script/gen/openapi-client.py --spec "$U1B_OPENAPI_SPEC" --check` | 719 条路径，退出码 0。[记录](evidence/build-and-openapi.txt) |
| API 契约 TDD | 在项目 `app/` 目录的 Python 3.13 容器运行 `python -B -m unittest discover -s script/test -p test_api_contract.py -v` | 修复前 9/10，只有仿真端点未登记，退出码 1。修复后 10/10，退出码 0。[红灯](evidence/api-contract-red.txt) · [绿灯](evidence/api-contract-green.txt) |
| UI 契约 | 同一环境运行 `python -B -m unittest discover -s script/test -p test_ui_contract.py -v` | 6/6，退出码 0。[记录](evidence/ui-contract.txt) |
| 请求适配 | 仓库根目录运行 `node --test app/deliverable/webconsole/src/apps/console/tests/simulation-request.test.mjs` | 5/5，退出码 0。[记录](evidence/request-test.txt) |
| 独立预览 | 在 `records/sprint-1/U1-a/preview` 运行 `npm run verify` | 类型检查、预览构建和 6 项模拟响应浏览器测试通过，退出码 0。[记录](evidence/preview-final.txt) |
| 完整控制台 | 在 `app/deliverable/webconsole/src` 按锁文件安装后运行 `pnpm -F webconsole typecheck`、`pnpm build` | 均退出 0，构建给出包体积提示。[记录](evidence/build-and-openapi.txt) |

## 真实页面和角色

从仓库根目录设置 `U1B_ACCOUNTS` 后运行 `node records/sprint-1/U1-b/verify-browser.mjs`。脚本步骤及手工复跑方法见[使用说明](../README.md)。在 `http://127.0.0.1:28100` 以真实工程师登录并点击菜单，连续两次通过 core 运行 `two-bus-20kv-v1`，HTTP 均为 200，运行编号为 `d66baccc-0957-490b-93d9-95a3cf999405` 和 `9059f64c-ac96-4baf-a0b4-c16e1d7f9f47`。页面显示 BUS-SLACK `1.000000` p.u.、BUS-LOAD `0.999199` p.u.、LINE-1 `30.1627`%。同一浏览器退出并登录租户管理员后，入口隐藏，直接访问被拒绝，旧编号不再显示。脚本退出码 0。[原始输出](evidence/live-browser.txt) · [结果截图](evidence/browser-result.png)

同一 core 复跑 [B1 G0 HTTP 脚本](https://github.com/ruochen30-wq/SE-Testing-Lab/blob/2f7cdfe368a1352e9077ada59e75497d8afd0244/records/sprint-1/B1/20261215-pr-followup/verify_g0.py)，使用隔离测试账户与 [S1 数值参考](../../S1-a/20261214-fixed-case/reference.json)。44 条断言通过，退出码 0。包括匿名 401、默认非工程师角色 403、工程师 200，以及计算容差和参数边界。[真实 API 输出](evidence/live-api.txt)

## 依赖和待复验项

- [#10 的第二轮审查](https://github.com/k0mondor/SE-Testing-Lab/pull/10#pullrequestreview-6353784004)仍跟踪下游响应正文的总超时和纯空白算例 ID 的错误分类。后端修订到位后复测相关状态及权限。
- 本轮保留 12 月 15 日的 [DSH 四角色记录](../20261215-g0/report.md#deepseek-harness-四角色复核)。全组独立系统回归由 T1-b 跟踪，倍率与历史属于 U2。
- [SHA-256 清单](evidence/SHA256SUMS.txt)覆盖本轮输出与结果截图。
