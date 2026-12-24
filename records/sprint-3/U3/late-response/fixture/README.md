# 隔离负控夹具（fixture only）

**这是夹具，不是真实页面缺陷，也不是 TDD 红灯。** 仅用于证明“最终 DOM 同口径断言”能识别
“迟到的 A 覆盖已显示的 B”这一错误形态；不证明当前产品存在该缺陷，也不替代 tester 的真实页面测试。

- `late-response-fixture.html`：纯本地静态小页面，不访问真实页面、真实 Core 或凭据。
  - `?mode=broken`（默认）：故意去掉取消与 aborted 守卫；点击 A 后 40ms 点击 B，
    B（延迟 120ms）先显示，A（延迟 500ms）随后落地并覆盖整个详情，最终 DOM 显示 A。
  - `?mode=guarded`：带 AbortController 与 aborted 守卫的对照实现，最终 DOM 保持 B。
- `check-negative-control.mjs`：用 Playwright 在本地 Chromium 打开上述页面，按与真实页面
  最终 DOM 断言相同的口径检查：运行详情 region 的 运行编号/算例/负载倍率 必须为 B，
  加载提示消失，且不出现 A 的 runId/算例/节点。负控应被识别（有违规项），对照应无违规。
- `check-output.txt`：运行原始输出（含命令与退出码）。

运行（仓库根目录）：

```bash
node records/sprint-3/U3/late-response/fixture/check-negative-control.mjs
```

退出码 0 表示“负控被识别且对照通过”，即夹具检查有效；**不是**产品请求测试的红灯/绿灯。
默认使用环境基线里的临时 Playwright 路径，可用 `PLAYWRIGHT_PACKAGE`、`PLAYWRIGHT_EXECUTABLE` 覆盖。

本次结果：负控显示 B 先出现、最终被 A 覆盖，识别到 7 项违规；guarded 对照 0 项违规；退出码 0。
