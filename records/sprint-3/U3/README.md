# U3 · 多算例仿真控制台

使用有仿真工程师权限的账号进入「固定电网仿真」。控制台通过 Core 执行仿真和读取本人历史。

1. 选择「双节点 · 固定算例」。倍率默认 1.0，支持 0.5 至 1.5。运行后核对节点电压、线路负载率和基准列。
2. 切换为「三节点 · 双负载」。BUS-A 和 BUS-B 各预填 1 MW 有功和 0.3 Mvar 无功。每个节点可独立设置 P（0–2 MW）和 Q（0–0.6 Mvar），含边界。
3. 先用默认值运行。拓扑按 BUS-SLACK、LINE-1、BUS-A、LINE-2、BUS-B 排列，节点显示 6 位小数的电压，线路显示 4 位小数的负载率。数值表保留相同单位和精度。
4. 保持 A 的输入不变，把 B 的 P 改为 1.5 MW，运行并对照两段线路和末端电压。再把 B 的 Q 从 0.3 改为 0.5 Mvar，核对 P 仍是 1.5 MW。
5. 在「仿真历史」打开两次运行详情。详情显示受理时的输入和结果。点击「载入本次记录」可在主表单恢复模型、输入和结果，页面不会自动提交。失败历史保留当时的输入与错误码，可载入参数后手动重试。
6. 运行超时后先刷新历史，按 UTC 时间、模型和输入确认本次运行是否已有记录。切换模型会取消正在等待的页面请求并清除旧结果，已受理的运行仍可出现在原账号历史。换号后只显示新账号自己的记录。
7. 历史列表或详情查询超过 10 秒时，可在当前页面点击「重试列表」或「重试详情」。

## 证据与复跑

- [前端请求测试红灯](evidence/request-red.txt) · [复测](evidence/request-green.txt) · [DSH 四角色审查与独立复测](dsh/README.md)
- [历史审查修复及最新回归](history-review/README.md)
- [真实 Chromium 结果](evidence/browser.txt) · [脱敏响应](evidence/browser-responses.json) · [拓扑截图](evidence/three-bus-topology.png) · [历史截图](evidence/three-bus-history.png)
- [真实停服与恢复](evidence/outage.txt) · [历史失败快照与成功重试](evidence/outage-responses.json)
- [API/UI 契约](evidence/contract.txt) · [OpenAPI 生成](evidence/openapi-generation.txt) · [生成文件校验](evidence/openapi-check.txt) · [类型检查](evidence/typecheck.txt) · [生产构建](evidence/build.txt)
- [可编辑汇报](presentation/SConnect-课程汇报.pptx) · [展示版](presentation/SConnect-课程汇报.pdf) · [汇报素材与彩排](demo.md)
- [R11/T11、R12/T12](https://github.com/k0mondor/SE-Testing-Lab/blob/main/docs/sprint-3-simulation.md) · [U3 #47](https://github.com/k0mondor/SE-Testing-Lab/issues/47)

12 月 20 日在本机隔离环境复跑，前端基于团队 `main` 的 `2e1db8d`，混合历史复用 #48 `eac6e32`，Core 取 #44 `581b1a5`，求解器取 #50 `362b80a`。Core、连接层和求解器三个范围内 93 个上游改动文件与 PR 提交字节一致。运行使用 PostgreSQL 16、JDK 25 与 Chromium，登录用同租户两名独立的临时仿真工程师。

首次新库安装时，仓库的仪表板种子数据含一处无效 Base64 图片。联调使用前轮已验证的小组件夹具，在另一个空测试库按相同安装脚本重试。源码仓库未改这个夹具，空库正式验收须由部署负责人复核。OpenAPI 从该候选的运行时获取，沿用 U2 控制台的范围，生成前排除九条设备 `/api/v1/` 路径，保留仿真运行和两条历史声明。完整设备路径不属于控制台契约。

请求测试初次为 15 项通过、3 项因缺少三节点运行适配失败，实现在场后 18 项通过。API/UI 契约 16 项通过，生成客户端校验、类型检查与 Vite 生产构建退出 0。Docker 内两次完整生产构建被系统终止，随后使用相同的锁定依赖版本及 macOS 原生包在宿主机通过。Chromium 实跑五组检查，其中页面超时为受控 504，求解容器暂停产生的真实 504 单独归档。真实停服时历史依然可读，失败详情保存原 P/Q 并且无成功结果，恢复后同输入得到新运行编号。

[DSH 四角色审查](dsh/README.md)已完成。测试工程师实跑 18 项请求测试全部通过，静态审查发现与验证边界已单独归档。同学 4 的统一候选独立 T11/T12、同学 5 的最终部署复验与组长签核仍待团队执行。

从仓库根目录运行请求单测。Node 需要支持 `registerHooks`。

```bash
node --experimental-strip-types --test app/deliverable/webconsole/src/apps/console/tests/simulation-request.test.mjs
```

真实浏览器复跑使用已启动的三节点候选控制台、同租户的两个测试工程师和独立数据。私有账号文件使用已有 U2 脚本格式，脚本只读取 `engineer_a1` 和 `engineer_a2`，输出固定的成功断言、脱敏仿真结果和截图。

```bash
node app/script/test/ui/simulation-multicase-live.mjs
```

运行时提供 `U3_CONSOLE_URL`、`ACCOUNTS_FILE` 和已建立的 `U3_EVIDENCE_DIR`。若 Playwright 安装在仓库之外，用 `PLAYWRIGHT_PACKAGE` 指定模块目录。实际求解、受控浏览器超时和团队独立验收使用各自的证据。
