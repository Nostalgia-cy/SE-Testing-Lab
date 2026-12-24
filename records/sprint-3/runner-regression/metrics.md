# RUNNER-REG-01 度量与范围

- 基线 77d23d4；外层门禁 `baseline.py` 为未改 runner 副本（SHA256 1FFF4D12…82099E，与原件一致）。
- 本轮开发按旧 runner 的 TDD 门槛推进：requirements → red → confirm-red → green → 三角色 deliver → finalize；最终 stage=ready-for-human，finalized=true，retries=0，runs=2。
- 测试：7 文件 25 用例；red 24 失败/1 通过（5.3s，失败均为功能缺失，无环境错误）；green 25/25 通过（23.0s，退出码 0）。证据：01-red.*、02-green.*、events.jsonl。
- 交付：requirements 1 文件、developer 2 文件（evidence_runner.py、README.md）、tester 7 文件；finalize 已复核产物哈希与测试指纹。
- 回归模式非 TDD：它是需求后执行冻结命令的显式复验门槛，仅 `--mode regression` 可用，不产生红灯/确认/修复轮次，默认 TDD 不可跳红灯、模式不可事后更改、旧 state 按 TDD；report 写 `Mode: regression (explicit regression gate; not TDD)` 或 `Mode: tdd`。
- 未验证：回归模式测试为离线 unittest + 临时目录 CLI 假命令，未对真实 S3/SConnect 做复验；runner 不提供 DSH 硬隔离，最终仍需人工审查。
