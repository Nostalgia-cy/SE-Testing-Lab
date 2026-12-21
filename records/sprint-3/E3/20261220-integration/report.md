# E3 联调候选复验 · 2026-12-20 晚

同学 5 · [#51](https://github.com/k0mondor/SE-Testing-Lab/issues/51) · [首轮输入及原始差异](../20261220-preflight/report.md)

## 给组长和同学 4 的结论

主分支已合并 #43、#49、#52、#50 和 #44。当前主分支与 [#53](https://github.com/k0mondor/SE-Testing-Lab/pull/53) 可直接组合，77 项离线测试通过。建议先核对 #53 已覆盖的混合历史行为，再决定 [#48](https://github.com/k0mondor/SE-Testing-Lab/pull/48) 中剩余接口文档如何保留。两个 PR 原样叠加会在以下路径产生内容冲突。

- `app/deliverable/webconsole/src/apps/console/src/api/console/simulation.ts`
- `app/deliverable/webconsole/src/apps/console/src/types/simulation.ts`

#48 对普通未知 caseId 返回 404、携带 loads 的未知请求返回 400 有文档调整，需组长确认。这里不替前端作者解决冲突，也不决定契约。候选尚未冻结，旧脚本仍指向下午的原始输入。

|输入|Git 对象|
|---|---|
|主分支|383de9c000186312d65e7cfc348c9cc9a7a966bb|
|#53 前端|9810b3e01b516b83564dc1073c54cbe4b03b8f54|
|#48 单独对照|eac6e32d859e363e1e6454f92803c5fb8663499b|
|主分支 + #53 合并树|a1ea255c2c2a953f09300562deb4983d8c506675|
|合并树 app / deploy 子树|debad7b74794b405e89e041b04e5512cb41151d2 / 4c0e2cc708d7b09fe28a68cf3accedbe1348242e|

## 离线实测

Windows，Git 2.56.0.windows.1，Node.js 24.15.0，Python 3.12.16。以 Git 目录树提取请求测试和依赖，在含 Git 元数据和基础设施配置的主分支副本复验其他四组。#53 未改这四组的测试目录。见[测试输出](tests.txt)和[首轮环境报错摘要](initial-errors.txt)。

|目录或用例|结果|边界|
|---|---|---|
|#53 simulation-request|22/22|请求客户端替身，含双模型、混合历史、截止时间及请求取消|
|deploy/tests|27/27|配置渲染与本地就绪测试|
|tests/security|15/15|合成数据、采集失败和响应检查|
|tests/resilience|9/9|模拟 HTTP 与容器命令，包括错误码和失败历史判定|
|records/tests|4/4|采集结果、超时和失败留存|

初次导出缺 Git 元数据，采集无法取得 HEAD，安全组 3 项报错。缺 app/script/deploy/infra.yml 导致部署组 1 项报错。补全复验环境后重跑通过，未修改业务代码或用例。这两项属于执行环境问题。

## 运行档案和缺项

[脚本](audit.py)以 Git 对象原始字节核对，[输出](audit.txt)退出 1。配置组合、离线测试与档案完整性各自判定。

- **同学 1** 的 S3 源文件与 B3 正式联验清单 5/5 一致，四份会话均存在，项目经理和测试工程师两份校验值仍与索引不符，原因待 [#55](https://github.com/k0mondor/SE-Testing-Lab/issues/55) 核实。收到修复 SHA 后另建记录，不改写旧结果。
- **同学 2** 的正式联验 16/16 一致。早期 B3 仍沿用首轮 43/46 记录，三个缓存文件未入库。未在本轮重跑 198 项业务检查。
- **同学 3** 的 [DSH 归档](https://github.com/Nostalgia-cy/SE-Testing-Lab/blob/9810b3e01b516b83564dc1073c54cbe4b03b8f54/records/sprint-3/U3/dsh/README.md) 12/12 一致，按 [reviewed-source.json](https://github.com/Nostalgia-cy/SE-Testing-Lab/blob/9810b3e01b516b83564dc1073c54cbe4b03b8f54/records/sprint-3/U3/dsh/reviewed-source.json) 指向的 c88442b 核对源文件 14/14 一致。该快照早于 543ed6c 的历史修复。当前 9810b3e 仅独立复跑了 22 项请求测试，[浏览器结果](https://github.com/Nostalgia-cy/SE-Testing-Lab/blob/9810b3e01b516b83564dc1073c54cbe4b03b8f54/records/sprint-3/U3/history-review/README.md)由作者提供。
- **同学 4** 的 Sprint 2 独立实测由 [#54](https://github.com/k0mondor/SE-Testing-Lab/issues/54) 跟踪。第三轮 T11/T12 独立结果待收。
- **同学 5** 的[首轮文件](../20261220-preflight/SHA256SUMS.txt) 7/7、[E2 Git 清单](../20261220-preflight/E2-git-SHA256SUMS.txt) 4/4 匹配。E2 路径基准为 [#49 的报告目录](../../../sprint-2/E2/20261219-nonfunctional/report.md)。原始清单按当时工作区换行生成，继续保留。

## 恢复测试需要补验的内容

#49 合入前的 dc5f508 加强了 REC-01 判定。[旧记录](../../../sprint-2/E2/20261219-nonfunctional/evidence/resilience.json)可核实三次 504/SIMULATION_TIMEOUT 以及历史总量 506 → 509，但没有 failureHistoryValid 或失败摘要逐条明细。现有材料不能证明失败编号互异、倒序错误码一一对应和摘要不含 result。冻结后按[合入版恢复说明](../../../../tests/resilience/README.md)使用独立账号重新取证，并记录实际返回的 503 或 504。保留旧测量，单副本环境下实际切换仍阻塞。

## 复跑命令与边界

在可访问上述提交及其历史的完整仓库运行。第一组在本记录所在分支执行，第二组在所列主分支提交执行，最后一组在 #53 精确提交或表内合并树执行。

```powershell
git fetch --no-tags https://github.com/k0mondor/SE-Testing-Lab.git main refs/pull/48/head refs/pull/53/head
python -B records/sprint-3/E3/20261220-integration/audit.py

python -B -m unittest discover -s deploy/tests -v
python -B -m unittest discover -s tests/security -v
python -B -m unittest discover -s tests/resilience -v
python -B -m unittest discover -s records/tests -v

node --experimental-strip-types --test app/deliverable/webconsole/src/apps/console/tests/simulation-request.test.mjs
```

开始时主机可用内存约 0.78 GiB，Docker Desktop Linux 引擎未运行。本轮没有操作数据库、数据卷或运行中的服务，没有新增 DSH 会话。干净安装、保卷升级、页面登录求解、性能、在线权限、实际故障恢复及副本切换均待冻结版本另验。
