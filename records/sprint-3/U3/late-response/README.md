# U3 #70 同账号 A/B 迟到响应（U3-70-LATE-RESPONSE）

**结论：现有页面直接通过，记真实回归，不改生产代码。** 同一账号先看 A、再点 B，乱序 3 次均为 **A 已取消、最终 DOM 为 B**；没有 A 覆盖 B，也没有 A 旧内容或错误/加载残留。生产修复 0 轮，未删守卫制造红灯。

| 记录字段 | 内容 |
| --- | --- |
| 任务 / 作者 / Sprint | `U3-70-LATE-RESPONSE` / 同学3（前端） / Sprint 3 |
| 日期 / Issue | 2026-12-23 23:39 至 2026-12-24 00:20（Asia/Shanghai） / [#70](https://github.com/k0mondor/SE-Testing-Lab/issues/70) |
| 版本与 PR | main `77d23d4`（12-24 用 `git ls-remote` 复核仍同）；分支 `test/70-history-late-response`，提交 `f0538e7`；已推送至 `Nostalgia-cy` fork 并创建 PR [#73](https://github.com/k0mondor/SE-Testing-Lab/pull/73)（已转正式可评审），最新 CI `structure` 通过（56 s）；仅新增浏览器测试与本记录目录，无生产源码/`meterials` 改动 |
| 环境 / 模型 | 现有 `sconnect-u3-console` 28400 + 真实 Core 28480 / PostgreSQL / 求解器；macOS 27.2.1、Node 24.23.0、Chromium headless build 1259；DSH 0.2.2-rc.5、`deepseek-flash`；详见 [environment.md](environment.md) |
| 验收条件 / 真实验收范围 | 正常与乱序各 3 次；最终 DOM 同时断言 B 的 runId、模型、参数、加载/错误、选中态与请求计数；仅暂扣 A 的详情 200，不伪造数据；同租户账号 `engineer_a1` |

- 分母与结果：正常对照 **3/3** 通过；乱序 **3/3** 通过；错误展示（A 覆盖 B / A 旧内容 / 错误 Alert）正常 **0/3**、乱序 **0/3**。
- 乱序分类：A 已取消 **3**，A 返回但被忽略 **0**，A 覆盖 B **0**，时序未验证 **0**。
- 独立测试与辅助：主证据是 tester 独立编写并实跑的冻结时序脚本（6 轮）；developer 的负控夹具是作者侧辅助、单列且不计入 6 轮；PM 的 `repro.sh` 复验只证明入口可复跑，不替代 tester 结果。
- 原始输出存 `outputs/`（不放会被 `.gitignore` 忽略的 `raw/`）；角色交接在 [handoffs/](handoffs/)，PR 模板文案见 [PR_BODY.md](PR_BODY.md)，关键文件校验值见 [SHA256SUMS](SHA256SUMS)。

## 原来可能漏什么 → 哪个角色 → 改了什么 → 结果 → 限制

| 原来可能漏什么 | 哪个角色发现 | 改了什么 | 同一组样本前后结果 | 仍有哪些限制 |
| --- | --- | --- | --- | --- |
| 请求层超时/取消与换号迟到证据，不能证明**同账号**先 A 后 B 时页面最终显示的是 B；只看 HTTP 状态会漏掉旧内容/加载残留或迟到 A 覆盖 | requirements 锁定 F1-F8 与四类判定；developer 静态核查取消/守卫并做单列负控夹具；tester 在真实页面实跑 | 仅新增时序测试、脱敏证据与报告；**未改** `history.vue`/`simulation.ts`/守卫 | 真实页面：正常 3/3、乱序 3/3，乱序均为 A 已取消、B 最终正确（无修复前后，因为无缺陷）；负控夹具：broken 识别 7 项违规，guarded 0 项 | “A 返回但被忽略”分支未真实命中（0）；只测同账号、同页既有双节点 A/三节点 B；A 取消仅证客户端，不证服务端停止；见下 |

## 场景与样本

- **正常对照 ×3**：归位后点 A，等 A 详情完整渲染，再点 B；等 B 渲染和稳定窗口后同时过 F5。
- **乱序 ×3**：暂扣 A 详情真实 200 → 点 A 见加载态 → 直接点 B → 等 B 渲染完成且 A 仍未释放 → 释放 A → 稳定窗口后同时过 F5；每轮 A/B 详情请求各恰好 1 次。
- **同一对记录复用 6 次**（第 1 页、同账号、`SUCCESS`+结果；不新造记录）：
  - A = `ff0aa82f-be26-4680-8575-c7d5189ace11`，双节点 `two-bus-20kv-v1`，倍率 `1.5`。
  - B = `f746c580-ffde-446a-81d4-4df656141f2a`，三节点 `three-bus-20kv-v1`，BUS-A `1/0.3`、BUS-B `1.5/0.5`。
- **F5 断言**：详情 `运行编号`/`算例`/参数/结果/受理时间与 B 的 Core 详情一致；B `aria-expanded=true`、A `false`；详情内 A 专属内容计数 0、全页加载与错误提示 0；A.runId 仍在列表（不拿“全页不含 A”当断言）。详见 [requirements.md](requirements.md) §2.4/§5。
- 四类判定按浏览器网络证据：见 [requirements.md](requirements.md) §3；A 已取消依据 `requestfailed`/CDP `loadingFailed canceled=true` 且无 A 完成事件，不凭 `route.fulfill` 是否抛错。

## 请求发出/完成/取消顺序（最终轮 outputs/rerun-5，单位 ms，单调时钟）

| 轮次 | 点 A | A 详情完成（正常）/暂扣 200（乱序） | 点 B | A 取消 | B 详情完成 | 释放 A | 稳定结束 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| normal-1 | 3197.0 | 3240.0 完成 | 3254.6 | — | 3304.4 | — | 3845.7 |
| normal-2 | 4428.0 | 4479.4 完成 | 4490.2 | — | 4535.1 | — | 5067.9 |
| normal-3 | 5127.8 | 5168.3 完成 | 5182.1 | — | 5241.5 | — | 5781.2 |
| out-of-order-1 | 5846.9 | 5916.7 (200) | 5929.9 | 5965.3 | 5967.7 | 5977.6 | 6523.0 |
| out-of-order-2 | 7076.4 | 7117.8 (200) | 7139.3 | 7181.6 | 7188.6 | 7198.2 | 7743.8 |
| out-of-order-3 | 7810.9 | 7853.6 (200) | 7871.6 | 7914.4 | 7917.1 | 7927.4 | 8473.4 |

三轮乱序都是：**A 200 已暂扣且加载态 → 点 B → A 在 B 完成前被取消（ERR_ABORTED）→ B 200 完成渲染 → 释放 A → 稳定窗口 B 不变**。完整每轮时间线、请求计数、DOM 快照与判定见 [observations.json](observations.json)。tester 最终轮场景观测段约 5.3 s（3.20→8.47 s，每轮约 0.67–0.71 s）；PM 用入口独立复验整轮 `real 8.46 s`，见 [checks/repro-entry.txt](checks/repro-entry.txt)（不计入 tester 6 轮）。

## 复跑与命令

```bash
# 仓库根目录：真实页面 + 真实 Core，正常与乱序各 3 次（当前机器已实跑，见 checks/repro-entry.txt）
ACCOUNTS_FILE=/private/tmp/sconnect-u3.l6X7xkip/accounts.json \
PLAYWRIGHT_PACKAGE=/private/tmp/u3-70-tools/node_modules/playwright-core \
PLAYWRIGHT_EXECUTABLE=/private/tmp/softtest-u1-playwright-browsers/chromium_headless_shell-1259/chrome-headless-shell-mac-arm64/chrome-headless-shell \
bash records/sprint-3/U3/late-response/repro.sh

# 单列负控夹具（离线，不是真实页面缺陷/TDD 红灯）
PLAYWRIGHT_PACKAGE=/private/tmp/u3-70-tools/node_modules/playwright-core \
PLAYWRIGHT_EXECUTABLE=/private/tmp/softtest-u1-playwright-browsers/chromium_headless_shell-1259/chrome-headless-shell-mac-arm64/chrome-headless-shell \
node records/sprint-3/U3/late-response/fixture/check-negative-control.mjs
```

`repro.sh` 必填私有 `ACCOUNTS_FILE` 与 `PLAYWRIGHT_PACKAGE`（不写死本机路径、不复制账号）；`PLAYWRIGHT_EXECUTABLE` 用于指定已有 Chromium，`U3_EVIDENCE_DIR` 可改输出目录。复跑会覆盖 `observations.json` 与两张截图，不改 `outputs/`；脚本不提交、不改生产源码。

## 首次与修订原始输出

| 执行 | exit | 原因/结果 | 原始输出 |
| --- | --- | --- | --- |
| first-run | 1 | 测试夹具 setup bug（登录自动跳转、列表监听过晚），非功能失败 | [stdout](outputs/first-run.stdout.txt) · [stderr](outputs/first-run.stderr.txt) · [exit](outputs/first-run.exit.txt) |
| rerun-1 | 1 | 夹具 `response.status` TypeError，非功能失败 | [stdout](outputs/rerun-1.stdout.txt) · [stderr](outputs/rerun-1.stderr.txt) · [exit](outputs/rerun-1.exit.txt) |
| rerun-2 | 1 | 夹具 normal-1 请求监听计数 0（N2/F5.8a），非功能失败 | [stdout](outputs/rerun-2.stdout.txt) · [stderr](outputs/rerun-2.stderr.txt) · [exit](outputs/rerun-2.exit.txt) |
| rerun-3 | 1 | 夹具乱序 slot 1 三次均“时序未验证”，未计通过/缺陷 | [stdout](outputs/rerun-3.stdout.txt) · [stderr](outputs/rerun-3.stderr.txt) · [exit](outputs/rerun-3.exit.txt) |
| rerun-4 | 0 | 6 轮通过，但截图含登录成功通知邮箱；删除图片并加屏蔽后重跑 | [stdout](outputs/rerun-4.stdout.txt) · [stderr](outputs/rerun-4.stderr.txt) · [exit](outputs/rerun-4.exit.txt) |
| **rerun-5** | **0** | **最终回归：正常 3/3、乱序 3/3；A 已取消 3，其余三类 0** | [stdout](outputs/rerun-5.stdout.txt) · [stderr](outputs/rerun-5.stderr.txt) · [exit](outputs/rerun-5.exit.txt) |

首次结果与每次修订均保留；测试/取证脚本修订 5 次，**生产修复 0 轮**。负控夹具单列在 [fixture/](fixture/README.md)，broken 模式故意让迟到 A 覆盖 B 并识别 7 项违规，guarded 对照 0 项；**不是产品缺陷、不是 TDD 红灯，不计入真实统计**。

## 仓库与 PR 检查（本次复核）

| 检查 | 命令 / 结果 | 证据 |
| --- | --- | --- |
| PR CI `structure.yml` 等价步骤（除 pwsh） | 入口齐全；deploy 单测 27 项（15 skipped）通过；`bash -n deploy/build-backend.sh` 通过；records 单测 4 项通过；测试脚本 `node --check`、`repro.sh` `bash -n` 通过；夹具 exit 0 | [checks/structure.txt](checks/structure.txt) |
| 前端静态检查 | `naming.sh` 无禁用名；`scripts.sh` 脚本配对一致，均 exit 0 | [checks/frontend-static.txt](checks/frontend-static.txt) |
| 复跑入口独立验证 | PM 用 `repro.sh`（真实页面/Core）跑 6 轮全过，`real 8.46 s`，exit 0；不替代 tester 结果 | [checks/repro-entry.txt](checks/repro-entry.txt) |
| GitHub Actions `structure` | PR #73 最新提交 `structure` 检查 pass（56 s）；与本地等价检查一致，含 `pwsh` 语法步骤 | [Actions run 51379942832](https://github.com/k0mondor/SE-Testing-Lab/actions/runs/51379942832) |
| 证据摘要核对 | 对最终工作区字节生成并执行 `shasum -a 256 -c SHA256SUMS` 全部 OK；提交后可按 Git 原始字节复核同值 | [SHA256SUMS](SHA256SUMS) |
| 未执行检查 | `vue-tsc`/Vite 构建未跑：无生产前端源码改动，工作区无 `node_modules`；完整 `script/test/run.sh`/Java/API/parity 未跑：本次仅新增独立浏览器回归；`pwsh` 语法步骤未跑：本机无 `pwsh`（GitHub workflow 会执行）；其它 U3 浏览器回归不在 #70 范围 | 见 [PR_BODY.md](PR_BODY.md) |

## 截图

![正常对照稳定态：列表含 A/B，详情只显示 B](normal.png)
![乱序释放 A 后稳定态：详情仍为 B](out-of-order.png)

两张均为稳定后的脱敏截图（只截历史 Card，无顶栏、通知、账号邮箱）；加载与 A 取消时刻见上表及 [observations.json](observations.json)。重复使用同一对记录，所以两张最终画面内容相同。

## 三角色、交接与 runner 边界

- 实际分派：requirements 使用 `requirements-analyst`（task-1），tester 使用 `test-engineer`（task-2），developer 使用 `developer`（task-3），共享任务均 completed；角色文件：[requirements.md](requirements.md)、[developer.md](developer.md)、[tester 冻结脚本](../../../../app/script/test/ui/simulation-history-late-response.mjs) 与 [outputs/](outputs/)、[observations.json](observations.json)。
- 父子会话与脱敏导出见 [sessions/session-index.json](sessions/session-index.json)：主会话 `session-ec81a576-6b54-48eb-a4cf-84ec13a4c267`；requirements `b8a07ad8-3dbf-4d3e-a6f2-bb44737625d0`、developer `ec27e818-4cd1-4805-b51d-93b46ce10e34`、tester `6fdbce7b-2054-460e-9217-3c7929187d1d`。导出方式为 DSH 0.2.2-rc.5 v4 会话日志解析（非 Web 菜单/ZIP）；可见范围为输入、工具调用/结果（截断）与可见回复，不含推理和附件；索引导出入口、脱敏规则、源/导出文件 SHA-256。会话是当时快照，文中 `raw/` 已统一迁至 `outputs/`。
- 最终交接正文在 [handoffs/](handoffs/)，已用 runner `handoff` 归档 5 条（四角色 + 路径修订）；`events.jsonl` 中早期交接仍写 `raw/`，以 [handoffs/path-note.md](handoffs/path-note.md) 与 README 为准，不改写历史事件。
- Issue 指定证据目录即本目录，runner 的 `state.json`/`events.jsonl` 与 `outputs/` 均由 Git 跟踪；未放进被 `.gitignore` 忽略的 `raw/tdd/`。
- runner 实际事件：`init` → `requirements` → 5 次 `handoff` → `report`，stage=`requirements`。**未调用** `red`/`confirm-red`/`green`/`deliver`/`finalize`：班级 runner 仅有“非零 red → green”通道，页面直接通过时 red 会为 0 并置 blocked；按 Issue“已有行为直接通过则记回归，不删实现造红灯”保留真实回归与四角色交接，未伪造红灯或改 runner。runner 的 deliver/finalize 门槛未达成，留人工复核（见 [state.json](state.json) / [events.jsonl](events.jsonl) / [report.md](report.md)）。
- 人工干预：测试夹具自身修订与截图邮箱屏蔽后重跑；复核仓库要求时把 `raw/` 移到 `outputs/`（避免被 `.gitignore` 忽略），并把 `repro.sh`/夹具脚本中的本机绝对路径默认值改为显式环境变量；无生产代码/断言放宽；宿主 Git 配置注入异常用 `env -u GIT_CONFIG_COUNT` 只读绕过，未改全局配置。

## 未验证与限制

- **A 返回但被忽略**：真实网络下 0 次；A 在传输层已被 abort 取消，`history.vue` 的 aborted 守卫是未命中但保留的防线，不能声称该分支已覆盖。
- 只覆盖同账号、同页既有双节点 A 与三节点 B、正常/乱序各 3 次；不覆盖换号、超时/重试、分页/刷新、失败记录、并发双击、多标签页、服务端停止计算。
- 页面为既有容器（未重建/重启）；仅核对 `history.vue` 与基线同哈希；只断言 DOM 与 Core 返回一致，不独立复算潮流。
- 改动文件：新增 `app/script/test/ui/simulation-history-late-response.mjs` 与 `records/sprint-3/U3/late-response/`；`meterials` 与生产源码未改。已提交 `f0538e7` 并推送 fork，[PR #73](https://github.com/k0mondor/SE-Testing-Lab/pull/73) 已转正式可评审；人工复核项已由同学3于 2026-12-24 完成并勾选；runner finalize 例外待组长确认后再合并。
