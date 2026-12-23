# test(u3): 归档 #70 同账号历史 A/B 迟到响应回归

## 变化与原因

关联Issue：Closes #70

影响模块：前端测试 `app/script/test/ui/`、Sprint 3 U3 运行记录 `records/sprint-3/U3/late-response/`；**无生产源码、接口、权限或依赖改动**。

验收条件：同一账号先查看历史 A、再选择 B 时，A 的迟到响应不得覆盖/残留到 B 的最终页面；最终 DOM 同时断言 B 的 runId、模型、参数、加载/错误与选中态；正常、乱序各 3 次并区分 A 已取消/A 返回但被忽略/A 覆盖 B/时序未验证；1～2 张脱敏截图；不改业务代码。

本次仅补一个可复跑的 Playwright 时序测试（真实 28400 页面 + 真实 Core，暂扣 A 详情 200，不 mock 数据）和脱敏证据/角色记录。页面已有保护且直接通过，因此按 Issue 记回归、不制造红灯；生产修复 0 轮。

## 验证

实际执行命令、结果及证据路径：

- **tester 冻结命令（主证据，6 轮）**：`node app/script/test/ui/simulation-history-late-response.mjs`（等价入口 `repro.sh`，完整命令见 `state.json`）。正常对照 3/3、乱序 3/3 通过；乱序全部为“A 已取消”，A 返回但被忽略 0、A 覆盖 B 0、时序未验证 0；错误展示正常/乱序各 0/3。原始输出 `records/sprint-3/U3/late-response/outputs/rerun-5.stdout.txt`（exit 0），逐轮时间线与 DOM 在 `observations.json`。
- **复跑入口（PM 独立复验，不计入 tester 6 轮）**：`ACCOUNTS_FILE=<私有账号JSON> PLAYWRIGHT_PACKAGE=<playwright-core> PLAYWRIGHT_EXECUTABLE=<Chromium> bash records/sprint-3/U3/late-response/repro.sh`。exit 0，正常 3/3、乱序 3/3，`real 8.46 s`；证据 `checks/repro-entry.txt`。
- **负控夹具（单列，不是产品缺陷/TDD 红灯）**：`PLAYWRIGHT_PACKAGE=<playwright-core> PLAYWRIGHT_EXECUTABLE=<Chromium> node records/sprint-3/U3/late-response/fixture/check-negative-control.mjs`。broken 模式识别 7 项违规、guarded 模式 0 项；exit 0 仅表示检查有效；证据 `fixture/check-output.txt`。
- **GitHub Actions**：草稿 PR #73 的 `structure` 检查 pass（55 s），含 `pwsh` 语法步骤；与本地等价检查一致（`https://github.com/k0mondor/SE-Testing-Lab/actions/runs/51378423413`）。
- **仓库结构/静态检查**：`checks/structure.txt`（入口齐全、deploy 27 项（15 skipped）通过、`bash -n`、records 4 项通过、`node --check`、`bash -n repro.sh`、夹具 exit 0）；`checks/frontend-static.txt`（`naming.sh`、`scripts.sh` 通过）。
- **人工复核步骤（同学3 已确认完成）**：用私有账号登录 `http://127.0.0.1:28400` → 固定电网仿真 → 仿真历史；点 A 行（双节点 1.5 倍）等详情完整显示，再点 B 行（三节点 BUS-B 1.5/0.5），确认详情最终为 B 的编号、模型、参数与结果，且无加载/错误；可对照 `normal.png`、`out-of-order.png` 和 `observations.json` 时间线。
- **证据完整性**：`SHA256SUMS` 由最终文件字节生成，并用 `shasum -a 256 -c SHA256SUMS` 核对；提交后可用 `git show :<path>` 的原始字节复核同值；脱敏四角色导出、父子会话 ID、交接、首次/修订输出、改动清单见 `README.md`。

TDD失败→通过证据（适用时）：**不适用**。页面已有保护、直接通过，按 Issue 不制造红灯；`outputs/first-run.*`、`outputs/rerun-1..4.*` 保留的是测试夹具自身修订（非功能失败/截图邮箱屏蔽），最终 `outputs/rerun-5.*` exit 0。runner 仅记录 `init` → `requirements` → 5 次 `handoff` → `report`，`stage=requirements`；未调用 `red`/`confirm-red`/`green`/`deliver`/`finalize`，未伪造红灯或改 runner。

未执行检查及原因：

- `vue-tsc` / Vite 生产构建：无生产前端源码改动，且本工作区无 `node_modules`；不适用/条件不足，未声称已跑。
- 完整 `app/script/test/run.sh`（Java/API/parity/UI）及 `script/test/run.sh`：本次仅新增独立浏览器回归；未跑完整离线套件（Java 离线依赖/无 `node_modules` 条件不足）。PR CI 的 `structure.yml` 等价步骤已跑，除 `pwsh` 语法检查（本机无 `pwsh`，GitHub workflow 会执行）。
- 其它 U3 浏览器回归（`simulation-multicase-live.mjs` 等）：不在 #70 范围，未重跑；已有历史审查证据保留。
- **A 返回但被忽略**分支：真实网络下 0 次；A 在传输层已取消，`history.vue` 的 aborted 守卫是未命中但保留的防线，未声称覆盖。
- 只测同账号、同页既有双节点 A 与三节点 B；不覆盖换号、超时/重试、分页/刷新、失败记录、并发双击、多标签页、服务端停止计算；不独立复算潮流。

## 交付检查

- [x] 已人工审查Agent生成的改动（同学3 于 2026-12-24 确认）
- [x] 已补充适用的测试与文档（冻结浏览器测试、负控夹具、README 与角色记录）
- [x] 已核对权限、租户隔离和上下游接口影响（无生产/接口/权限改动；只读同账号历史；测试账号文件未入库）
- [x] 未提交密钥、个人配置或构建产物（未复制 `accounts.json`；会话导出脱敏；截图无邮箱/顶栏；新增脚本无本机绝对路径默认值）

已知限制：详见 `records/sprint-3/U3/late-response/README.md` 的“未验证与限制”；runner 停在 `requirements`，未 `finalize`（无真实红灯可走 `red→green` 通道）；本 PR #73 保持草稿：人工复核已完成，runner finalize 例外待组长确认后再转正式 PR/合并。
