# 组长独立复审 · PR 16

原始提交 d92c279。组长在独立副本用 Codex 复核，未新增 DSH 会话。12 月 14 日原始清单按 d92c279 的 Git 文件内容核对，64/73 相符，8 项变化，agent-team/start.sh 缺失。保留原清单供追溯。新 SHA256SUMS.txt 仅覆盖 8a4ffc9 中 T1-a 记录、baseline、e2e、final 和仿真测试夹具，以仓库根为基准，按 Git 原始 blob 校验。

执行 python -B -m unittest discover -s tests/baseline -v。旧脚本对跳过、空套件、正常测试均报通过，状态断言失败。修复后依次为未执行、未执行、通过，入口返回 1。包含失败优先和摘要缺失检查，共 3 项通过。

用 python -B tests/baseline/run_offline.py 分别指定 --source app 和 --source meterials/code，输出归档在 app 和 base。执行时 HEAD 为 d92c279，工作区含随后提交为 8a4ffc9 的脚本修复。两套静态检查分别通过 API 10、Parity 7、UI 6，退出码均为 0。未计为浏览器或业务联验。后续真实回归继续跟踪 #9。
