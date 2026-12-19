# U1-b 固定算例接入记录

2026 年 12 月 15 日。基线为 G0 已合并的 `442ba2c18b914f6430c53e465cd13750881fae42`，后端联调候选为 PR #10 的 `2f7cdfe368a1352e9077ada59e75497d8afd0244`。页面以控制台共享客户端向 core 提交固定算例。工程师登录后进入仿真页，菜单按角色过滤，运行权限由 core 判断。

## 实际执行

环境为 macOS、Node 24.12.0、Playwright 1.66.0。源码路径见[使用说明](../README.md)。

| 对象 | 命令及结果 |
|---|---|
| U1-a 基线加入格式断言 | 在独立预览运行 `npm run verify`。2 项因旧版缺少六位电压格式失败，4 项通过。见[红灯输出](evidence/preview-red.txt)。 |
| U1-b 页面受影响回归 | 在独立预览运行同一命令，执行类型检查、构建和 6 项 Chromium 页面测试。全部通过，见[绿灯输出](evidence/preview-green.txt)。测试使用模拟数据。 |
| U1-b 请求适配 | 从仓库根目录运行 `node --test app/deliverable/webconsole/src/apps/console/tests/simulation-request.test.mjs`。5 项通过。覆盖 G0 请求、成功体、错误映射、10 秒期限及取消。见[原始输出](evidence/api-test.txt)。 |

首次复跑的[类型检查](evidence/preview-typecheck-first.txt)发现重复类型声明，已修正并通过上表的完整独立预览复跑。

## DeepSeek Harness 四角色复核

使用课程预设与 DeepSeek V4.1 Flash。项目经理发出实际子任务，需求分析师核对 G0，开发工程师审查接口、会话和 UI，测试工程师独立复跑请求适配测试，5 项通过。以下为持久会话的可见投影，带实际工具输入和返回。会话 ID、父子关系及原始来源校验见[会话索引](evidence/session-headers.json)。

- [项目经理](evidence/project-manager.md)
- [需求分析师](evidence/requirements-analyst.md)
- [开发工程师](evidence/developer.md)
- [测试工程师](evidence/test-engineer.md)

复核后补全使用说明中的请求、超时与状态码，按 G0 的通用 UUID 约定检查运行编号，并将 422 未收敛表示为无结果的状态。平台原有 401 处理负责刷新令牌或要求重新登录，页面保留安全提示。

## 真实环境验收

在 macOS ARM 的隔离 Docker 网络使用 #10 core、#12 pandapower 容器、#14 部署配置和 U1-b 控制台。为适配本机环境，配置隔离网络与 PostgreSQL 卷，使用 Nginx 托管前端生产包。完整控制台以锁定依赖通过 `pnpm -F webconsole typecheck` 和 `pnpm build`；core Maven 构建完成。[构建末尾](evidence/core-build-tail.txt)

首次建测试租户发现 core 容器运行目录无法定位安装数据。将 `INSTALL_DATA_DIR` 指向同一独立卷中由安装器生成的目录后，保留数据库并重跑通过。按 core 的角色规则关闭工程师用不到的系统参数请求和受限入口后，前端重新构建通过。

2026 年 12 月 15 日，通过本机控制台 `http://127.0.0.1:28100` 使用真实仿真工程师账号登录。菜单正常，真实浏览器运行两次均返回 HTTP 200，两次运行编号为 `92186e67-fd0e-4c95-b738-f9d342e1c5fc` 和 `75b2d3e1-b186-49e7-b557-ee84a2e24793`。页面显示 BUS-SLACK `1.000000` p.u.、BUS-LOAD `0.999199` p.u.、LINE-1 `30.1627`%。租户管理员无菜单，直接访问也不能打开仿真页。

真实 API 验证匿名 401、系统管理员／租户管理员／普通客户 403、工程师 200，并通过数值容差、请求边界及错误体校验。仿真镜像的 10 项 HTTP 测试同时通过。[真实 API 与浏览器原始输出](evidence/live-g0.txt) · [仿真 HTTP 回归](evidence/simulation-http.txt)

12 月 16 日新增的 OpenAPI 同步和同浏览器切换账号复跑见[提交前记录](../20261216-submit/report.md)。
