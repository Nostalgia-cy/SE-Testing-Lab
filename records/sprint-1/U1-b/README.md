# U1-b 固定算例使用说明

## 环境与账号

使用包含 [B1 后端](https://github.com/k0mondor/SE-Testing-Lab/pull/10)及 [S1 仿真服务](https://github.com/k0mondor/SE-Testing-Lab/pull/12)的联调环境。按[部署说明](../../../deploy/README.md)确认控制台、core 和仿真服务可用。按 [B1 账号说明](https://github.com/k0mondor/SE-Testing-Lab/blob/2f7cdfe/docs/backend-sprint1.md#准备工程师账号)由测试租户的管理员创建并激活专用仿真工程师账号。

## 页面操作

1. 使用仿真工程师账号登录控制台，进入「固定电网仿真」。
2. 选择「运行仿真」。页面在请求期间禁用运行按钮并清空上轮结果。
3. 成功后核对运行编号、电压和线路负载率。固定算例为 `two-bus-20kv-v1`，应显示 BUS-SLACK 为 `1.000000` p.u.、BUS-LOAD 为 `0.999199` p.u.、LINE-1 为 `30.1627`%。再次运行应收到不同的运行编号。
4. 未收敛时核对警告和空结果。无权限、会话失效、服务不可用及超时各有相应提示。失败时可以重试。
5. 使用测试租户管理员或普通账号登录，确认仿真入口隐藏，直接访问页面地址也无法打开仿真页面。退出再登录另一账号，确认上一账号的结果未保留。

记录控制台及后端提交、账号角色、输入、两次运行编号、显示值和独立权限检查结果。使用浏览器网络面板核对页面向 core 发出的请求和响应状态。公开材料中仅保留测试角色与已脱敏结果。

## 接口和状态

页面复用控制台认证客户端，向 core 发送 `POST /api/simulation/run` 和 JSON 请求体 `{"caseId":"two-bus-20kv-v1"}`，页面最多等待 10 秒。401 由平台认证流程处理，403 提示无权限，422 `NOT_CONVERGED` 显示未收敛，503 提示服务不可用，504 提示超时。受理成功后显示 core 返回的 UUID 运行编号。重跑和失败状态均清空旧数据。

## 独立复跑

在仓库根目录用 Node 24.12.0 运行 API 适配测试。

```sh
node --test app/deliverable/webconsole/src/apps/console/tests/simulation-request.test.mjs
```

按 [U1-a 独立预览步骤](../U1-a/README.md)安装锁定依赖并运行 `npm run verify`，复跑页面状态、数值格式和运行编号。预览使用模拟数据。

本地 Vite 联调使用 `VITE_GLOB_API_URL=/api`，并将 `VITE_XY_TARGET` 指向可调用的 core（例如本机课程部署的 `http://127.0.0.1:28280`）。完整控制台在 `app/deliverable/webconsole/src` 按锁文件安装依赖后运行 `pnpm -F webconsole typecheck` 与 `pnpm build`。G0 约定见 [接口文档](../../../docs/architecture.md)。


### 真实浏览器复跑

从仓库根目录运行以下命令。先按上方独立预览说明安装 Playwright 依赖和 Chromium，再连接已启动的真实控制台。

```sh
U1B_CONSOLE_URL=http://127.0.0.1:28100 U1B_ACCOUNTS="$PWD/deploy/.local/test-accounts.json" node records/sprint-1/U1-b/verify-browser.mjs
```

账号文件在本机提供 `engineer` 和 `tenant_admin` 两个测试身份，每个身份包含 `email`、`password` 和 `authority`。账号文件、构建输出与本机 Compose 覆盖放在各自的 Git 忽略目录。需要截取结果时，可设置 `U1B_SCREENSHOT` 为本机输出路径。

本轮复验的版本、命令、结果和待复验项见[提交前记录](20261216-submit/report.md)。
