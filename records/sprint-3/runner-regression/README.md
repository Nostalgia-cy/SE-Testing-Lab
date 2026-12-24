# RUNNER-REG-01 · 已有行为如何完成回归验收

#73 的 A/B 迟到响应测试直接通过，旧流程停在 requirements。保留原记录。本次开发使用旧 runner 管理新增回归模式的 TDD。组长在独立目录复跑 25/25。另用最小夹具对照，旧版拒绝回归初始化，新版显式回归经三角色交付后进入 ready-for-human，默认模式仍拒绝直接回归。夹具结果不计入 #73 实机复验。

## 如何核对
- 先看 metrics.md 与 report.md，再查 events.jsonl 中 confirm-red 与角色交付顺序。baseline.py 取自 77d23d4，与合并前主线 ddac71b 的 runner 字节一致。
- 从仓库根目录运行 python -B -m unittest discover -s tests/runner_regression -v。回归任务须另建目录，先读 agent-team/README.md。
- sessions/index.json 索引父子关系。四个独立 DSH 会话按实际分派分别承担项目经理、需求、测试、开发。父会话通过名称和任务提示分工，三个子会话头均继承 project-manager，未显式选择三个专职预设。不能把本次计作四种预设均生效的验证。
- 会话导出保留可见文本及工具调用与结果，省略系统消息、推理与内部事件。路径以 $WORKSPACE 和 $HOME 代替，状态与清单供审计，不作可续跑目录。原始交付文件和冻结测试的哈希已逐项核验。
- Codex 负责任务说明、调用本地 DSH、独立检查、脱敏与归档。实现和冻结测试来自上述 DSH 子会话。
