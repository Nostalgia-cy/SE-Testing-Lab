# E2 首轮发现 · 凭据保护与采集异常

2026-12-16，5 号 VanadisssSSS，Sprint 2 [#23](https://github.com/k0mondor/SE-Testing-Lab/issues/23)。任务依据为[部署任务书](../../../../docs/team-plan/06-deployment-evidence.md)和[非功能方案](../../../../tests/nonfunctional-plan.md)。本轮只覆盖 SEC-02 的部分内容和采集失败路径。

## 版本与环境

Windows 11、Python 3.13.5、Git，主分支 [`7f7aeaa`](https://github.com/k0mondor/SE-Testing-Lab/commit/7f7aeaa8d511acfe3ab29e8a9af65a2a71328405)。测试时另有本次新增的 `tests/security` 脚本和记录，采集与交付程序沿用原版。文本检查读取已提交的 Git 对象，忽略规则来自当前工作目录。使用独立临时目录和合成样例，未读取本地凭据文件，也未调用外部模型。

## 首轮发现

**原始采集会保留未脱敏内容。** 含模拟密钥的命令正常退出，原始 stdout 仍含模拟值，检查脚本标记该行。命令成功和文件摘要匹配都不能证明内容适合共享。各作者应将原始输出保存在受控的 `raw/`，分享前另存脱敏副本，复查参数、两路输出及可见导出，再计算共享文件摘要。

**扫描命令返回 1，四处提示均已核对。** 预期本地文件不受版本控制，发布材料中不含真实凭据。主分支检查了 96 份 UTF-8 文本。另用相同脚本检查 [#22](https://github.com/k0mondor/SE-Testing-Lab/pull/22) 的 `6f34ce6`，共 99 份，包含主分支已有材料，两轮不得相加。六个样例路径均由 Git 排除，未发现受检路径中已跟踪的本地私有文件。两版命中位置和对应文件相同。

| 位置 | 规则与核对结果 | 处置 |
|---|---|---|
| [prepare.py 第 14–16 行](https://github.com/k0mondor/SE-Testing-Lab/blob/7f7aeaa8d511acfe3ab29e8a9af65a2a71328405/deploy/prepare.py#L14-L16) | 赋值规则命中三行。四个密码字段均在运行时调用 `secrets.token_hex(16)` 生成。 | 未发现硬编码密码，保留检查提示。 |
| [test_prepare.py 第 37 行](https://github.com/k0mondor/SE-Testing-Lab/blob/7f7aeaa8d511acfe3ab29e8a9af65a2a71328405/deploy/tests/test_prepare.py#L37) | URL 规则命中一行。合成输入用于断言带凭据的代理地址会被拒绝。 | 保留负向用例，不复制样例原文。 |

## 采集和异常处理

| 场景 | 预期与实测 |
|---|---|
| 合成仓库 | 7 项通过，覆盖误跟踪本地文件、忽略规则缺失、不可读导出、常见格式和仅提示位置。 |
| 真实子进程 | 退出 7 时记录 failed 和原退出码。超时时返回 124，记录 timeout 和空退出码。两种情况下均保留已刷新的 stdout 和 stderr。 |
| 交付失败 | 缺失文件、空文件及损坏的 JSON 清单均由现有 deliver 入口拒绝，退出 2，保留拒绝事件，状态文件逐字节不变。 |
| 脱敏遗漏 | 模拟未脱敏输出能被标记。与上述子进程和交付检查合计 6 项通过。 |
| 回归 | 现有 4 项采集测试通过。 |

[复跑说明](../../../../tests/security/README.md) · [命令、退出码与输出](evidence/commands.md) · [SHA-256](evidence/SHA256SUMS.txt)

## 仍待验证

- 这组规则只查指定 Git 快照中的部署文件、工作流、运行材料及非功能测试方案。PPT 提纲不代表最终演示文稿。未覆盖历史提交、未提交的本地资料、完整二进制内容、所有令牌格式或依赖与镜像风险。
- 用临时交付状态模拟导出异常，未执行真实 DSH 导出或新增四角色会话。原始记录由本机保存。未修改 Agent 采集工具、CI 或业务代码。
- 开始时本机可用内存约 838 MiB，未启动 Docker。真实账号与页面联调仍由 [#13](https://github.com/k0mondor/SE-Testing-Lab/issues/13) 跟踪。性能、故障恢复和高可用需要统一环境、测试数据和目标确认。后续分别统计单副本和多副本的可用性、消息连续性、恢复时间，并区分重启恢复与实际切换。
