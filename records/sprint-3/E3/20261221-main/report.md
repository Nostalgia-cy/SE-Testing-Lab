# E3 主分支复验 · 2026-12-21 晚

同学 5 · [#51](https://github.com/k0mondor/SE-Testing-Lab/issues/51) · [测试输出](tests.txt) · [归档核对](archive.txt) · [本轮文件摘要](SHA256SUMS.txt)

**结论**　[#58](https://github.com/k0mondor/SE-Testing-Lab/pull/58)、[#56](https://github.com/k0mondor/SE-Testing-Lab/pull/56)、[#53](https://github.com/k0mondor/SE-Testing-Lab/pull/53) 合入后，主分支 [e8eed90](https://github.com/k0mondor/SE-Testing-Lab/commit/e8eed90c7f3fc3680271df7a23b45fbbacd9bd93) 离线复跑 77/77 通过。8 份清单中 95 个条目均匹配。单独核对的 S3 会话为 2/4，[#55](https://github.com/k0mondor/SE-Testing-Lab/issues/55) 仍待复验。未据此签收冻结版本。

## 版本与执行范围

[前次组合](../20261220-integration/report.md)的树为 `a1ea255c2c2a953f09300562deb4983d8c506675`。与本轮主分支用 Git 对照，app、deploy、tests 三个目录的树 ID 逐项相同，见[输出首四行](archive.txt)。#53 最终提交 54a4f85 在当时的 9810b3e 之后仅调整文档及汇报材料。本轮重新执行测试，未叠加 #48 或 #57。

Windows，Node.js 24.15.0，Python 3.12.16。独立稀疏克隆，测试前后工作区均干净。在完整仓库中也可从同一提交的根目录复跑。

|命令|结果|核验范围|
|---|---|---|
|`node --experimental-strip-types --test app/deliverable/webconsole/src/apps/console/tests/simulation-request.test.mjs`|22/22|双模型请求、混合历史、截止时间、取消请求|
|`python -B -m unittest discover -s tests/resilience -v`|9/9|模拟故障、错误码与失败历史判定|
|`python -B -m unittest discover -s tests/security -v`|15/15|合成输入、证据处理和响应检查|
|`python -B -m unittest discover -s records/tests -v`|4/4|采集、超时和退出状态|
|`python -B -m unittest discover -s deploy/tests -v`|27/27|Compose 渲染、就绪与启动检查|

[主分支自动检查](https://github.com/k0mondor/SE-Testing-Lab/actions/runs/50805582384)单列，未累加计数。当前主机可用内存约 1.15 GiB，Docker Desktop Linux 引擎未运行。没有启动集群、使用真实账号、改动数据卷或调用课程模型。

## 合并后归档

[verify.py](verify.py) 从 Git 对象读取原始字节。脚本默认固定本轮提交，支持传入后续修复的完整提交号。请在含脚本与目标对象的仓库执行，新的结果另存于新的执行目录。

```powershell
python -B records/sprint-3/E3/20261221-main/verify.py e8eed90c7f3fc3680271df7a23b45fbbacd9bd93
```

- B3 早期清单修复已进入主分支，43/43 与跟踪文件集一致。正式联验清单 16/16，仿真源文件对照 5/5，U3 的 DSH 归档 12/12。
- E2 提交版清单 4/4，前三次 E3 清单分别为 7/7、5/5、3/3。以上合计 95 个校验条目，不计作业务用例。
- S3 会话项目经理及测试工程师导出仍与索引不符，保留退出码 1，待作者核实原始导出。没有用重写散列值的方式改变判定。

## 待协调及实机复验

`git merge-tree --write-tree` 分别对照本轮主分支与两个开放分支，均退出 1。[#48](https://github.com/k0mondor/SE-Testing-Lab/pull/48) 的 eac6e32 在控制台 src/api/console/simulation.ts 和 src/types/simulation.ts 有冲突。[#57](https://github.com/k0mondor/SE-Testing-Lab/pull/57) 的 2da00ec 在 records/sprint-2/README.md 有冲突，T2 仍按[逐项结果](../20261221-archive/report.md)登记。以上未改动组员分支。

冻结后需按[部署任务书](../../../../docs/team-plan/06-deployment-evidence.md)记录精确提交、镜像 ID、资源和数据初态，分别复验空库部署和 4.4.2.0 旧库副本升级、旧历史归属与新负荷快照，再与同学 4 联验 T11/T12。在线性能、权限、真实故障恢复和副本切换独立记录。REC-01 需逐条核对失败历史，单副本环境继续标明实际切换受阻。
