# Sprint 1 固定算例页面原型

任务 U1-a。页面用模拟响应验证运行流程、结果表和异常提示。算例名称和表格数值均为测试数据，真实接口接入与权限入口由 U1-b 验证。

## 复跑页面测试

在 SConnect 前端工作区 `app/deliverable/webconsole/src` 准备项目依赖、Playwright 和 Chromium 后，启动开发服务器。浏览器测试的依赖准备见 [仓库测试说明](../../../app/script/test/README.md)。

```sh
pnpm dev:sconnect
```

浏览器打开 `http://localhost:3001/tests/simulation-preview.html` 可手动查看固定算例。另开终端，在同一工作区运行页面测试。

```sh
pnpm exec playwright test apps/console/tests/simulation.spec.mjs
```

若开发服务器使用其他端口，用 `PLAYWRIGHT_BASE_URL` 指定其地址。

## 已执行的验证

2026 年 12 月 14 日，基于 `6571b22` 创建的本地页面、模拟预览和测试在独立工作区验证。使用 Node 24.12.0、锁定的 Vue 3.5.41、antdv-next 1.5.2、Vite 8.2.2、TypeScript 6.0.3、vue-tsc 3.3.11，以及 Playwright 1.66.0 和本机 Edge。独立 Vite 配置启用 Vue 插件，以测试 HTML 为构建入口。

```sh
node node_modules/vue-tsc/bin/vue-tsc.js --noEmit -p tsconfig.json
node node_modules/vite/bin/vite.js build
PLAYWRIGHT_BASE_URL=http://127.0.0.1:4181 node node_modules/@playwright/test/cli.js test
```

- 组件严格类型检查和独立预览构建均退出 0。构建提示独立预览的 JS 分块超过 500 kB。
- 6 项功能测试通过，覆盖正常运行与防重复提交、开始新运行时清除旧结果及失败后恢复、无权限、超时、不收敛，以及键盘操作和 390 px 窄屏。另检查了 390 px 和 1280 px 两种宽度的运行结果截图。

## U1-b 联调确认项

- 与 2 号及组长确认 core 接口路径、方法、算例标识、请求和响应示例、错误状态、仿真工程师权限及联调环境。
- 与 1 号确认正式算例、单位、显示精度、参考结果和容差，再用测试账号验证菜单入口、拒绝路径和真实运行。
- 真实运行记录包含提交版本、环境、账号角色、输入、预期与实际结果、运行标识和证据位置。完整前端工作区构建与 SConnect 联调在该环境验证。
