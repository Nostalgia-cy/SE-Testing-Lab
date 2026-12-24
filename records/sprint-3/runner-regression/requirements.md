# RUNNER-REG-01 需求（显式回归模式）

1. `init` 新增可选 `--mode tdd|regression`，默认 `tdd`；非法值拒绝且不建运行；`mode` 存入 state。旧 state 无 `mode` 按 `tdd`，不改旧文件；已有运行 init 仍拒绝。
2. 模式不可变：非 init 传 `--mode` 一律拒绝（含 status/report/handoff），不得静默忽略。拒绝=退出码2、state 不变；runner 校验的拒绝记 rejection 事件。
3. `tdd`（含旧 state）拒绝 `regression`；`regression` 拒绝 `red`/`confirm-red`/`green`/`retry`。`deliver` 仍需 `stage=human-review`；`finalize` 仍需三角色交付、产物哈希与 `test_hashes` 一致。
4. `regression` 仅 `mode=regression` 且 `stage=requirements` 可用；每个运行目录只执行一次，重新复验须新建目录；回归不支持 retry，`failed`/`blocked` 后不可 deliver/finalize。
5. 执行 `init` 冻结命令（`cwd=state.workspace`、`timeout=state.timeout`、`shell=False`）；证据沿用现有格式：`NN-regression.stdout.txt`/`.stderr.txt`，事件 `kind=test, phase=regression`，`runs` 递增。
6. 运行前快照测试目录（`Path(state.workspace)/state.tests`，默认 `workspace/tests`）：无文件拒绝（`No test files found`，不执行）；已有 `test_hashes` 不一致拒绝（消息含 `Frozen tests changed`）；运行后被改→`blocked`；未改则写入 `state.test_hashes`。
7. 退出码0且测试未改→`stage=human-review`；非0且未改→`stage=failed`；超时/启动失败/测试被改→`stage=blocked`。
8. `report.md` 含独立行 `Mode: tdd`（tdd 及旧 state）或 `Mode: regression (explicit regression gate; not TDD)`。README 小改：说明 `--mode`、`regression`、模式不可变、旧状态兼容、回归仅复验、回归不是TDD（含字面 `不是TDD`）、失败或超时不可签收，不暗示回归可替代TDD开发。范围仅 agent-team/evidence_runner.py、agent-team/README.md、tests/runner_regression/、records/sprint-3/runner-regression/，不动历史记录与 meterials。
