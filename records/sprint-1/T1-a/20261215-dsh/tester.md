# T1-a-review-9 tester 记录（BASE 离线回归 + 参考检查器测试）

- 角色：tester / name=tester / agent_preset=test-engineer
- 任务：task-3（已 claim，完成后 complete）
- 会话：DSH_SESSION_ID=1478b494-5f09-4fe2-81bc-1f2378cc6aa7
- 时间：2026-12-15 15:48（Asia/Shanghai）
- 工作目录：/Users/xiewanzhi/Documents/Study/大三上/软测/SE-Testing-Lab

## 1. git 环境检查与首次失败（原始输出已保留）

先执行 `git rev-parse HEAD`，退出码 128，原始 stderr：

```
error: missing config key GIT_CONFIG_KEY_0
fatal: unable to parse command-line config
```

原因：宿主注入 GIT_CONFIG_COUNT/GIT_CONFIG_KEY_0/GIT_CONFIG_VALUE_0 导致 git 无法解析命令行配置。完整记录见 `command-log.txt`。

## 2. 实际执行的每条命令（原样）与结果

1) 环境检查
   `git rev-parse HEAD` → EXIT=128（见上）

2) BASE 离线回归（因上述 git 环境问题加 env -u 清除注入变量；baseline 目录此前不存在，由 run_offline.py 首次创建）
   `env -u GIT_CONFIG_COUNT -u GIT_CONFIG_KEY_0 -u GIT_CONFIG_VALUE_0 python3 -B tests/baseline/run_offline.py --source meterials/code --output records/sprint-1/T1-a/20261215-dsh/baseline`
   退出码 0；stdout/stderr 保存于 `baseline-run.log`；输出：
   BASE-STATIC-API 通过 / BASE-STATIC-PARITY 通过 / BASE-STATIC-UI 通过。

3) 参考检查器测试（stdout+stderr 合并保存）
   `python3 -B -m unittest discover -s tests/fixtures/simulation -p 'test_reference.py' -v > records/sprint-1/T1-a/20261215-dsh/simulation-unittest.txt 2>&1`
   退出码 0（UNITTEST_EXIT=0）。

## 3. 结果汇总

- 三项 BASE 均 exit_code=0、status=通过、error=null；source 均 `meterials/code`；commit 均
  `6571b22df72030b6defaa6fe4d2ed2ed72510346`；python 3.14.6；environment macOS-26.6.2-arm64-arm-64bit-Mach-O。
  - BASE-STATIC-API：command=`[python3, -B, -m, unittest, discover, -s, script/test, -p, test_api_contract.py, -v]`（绝对路径解释器），Ran 10 tests，OK，0 失败/错误/跳过；test_sha256=ce966508…c7069，与实际文件 shasum 一致；stdout=0 字节、stderr=1425 字节，文件均存在。
  - BASE-STATIC-PARITY：同构 command 指向 test_parity.py，Ran 7 tests，OK；test_sha256=3539a57d…a31，与实际文件一致；stdout 0 字节、stderr 968 字节，均存在。
  - BASE-STATIC-UI：同构 command 指向 test_ui_contract.py，Ran 6 tests，OK；test_sha256=7665b2be…16d4，与实际文件一致；stdout 0 字节、stderr 852 字节，均存在。
- unittest 参考检查器：Ran 3 tests，OK，0 失败/错误/跳过；输出文件 8 行。
- 原始文件：`baseline/results.json`、`baseline/BASE-STATIC-*.stdout.txt|stderr.txt`、`baseline-run.log`、`simulation-unittest.txt`、`command-log.txt`。

## 4. 与首轮证据只读对照（records/sprint-1/T1-a/20261214-local/evidence）

- 首轮 baseline-api/parity/ui.json 与本轮 results.json：commit、exit_code=0、python、system、命令参数（除解释器绝对路径外）、stdout/stderr 文件名语义一致；本轮补充了 id/status/error/test_sha256/layer。
- 对应 stderr 逐项 diff：仅 `Ran N tests in X.XXXs` 耗时行不同（0.686→0.575、0.208→0.175、0.139→0.113），10/7/6 个测试名与 OK 完全一致；stdout 均为空且一致。
- 本轮 `simulation-unittest.txt` 与首轮 `numeric-check-tests.stderr.txt` 逐字节 IDENTICAL（3 tests，OK）；首轮记录 exit_code=0，本次实测退出码 0。
- 结论：本轮基线离线回归与首轮结果一致（仅耗时波动），参考检查器输出完全一致。

## 5. 未验证范围

- 未执行真实 API 请求、浏览器/前端交互、Docker/服务启动或端到端集成测试；BASE 为 static-source-contract 静态源码契约层，unittest 为离线参考检查器/结果导出测试，不能外推为真实服务通过。
- 仓库根 `git rev-parse HEAD` 因宿主 GIT_CONFIG_* 注入无法执行，未做 git 提交/推送，也未改动 tests、meterials 与首轮证据。
