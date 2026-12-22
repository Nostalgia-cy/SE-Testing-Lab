# E3 候选部署预检 · 2026-12-20

同学 5 · [#51](https://github.com/k0mondor/SE-Testing-Lab/issues/51) · [验收计划](../../../../docs/sprint-3-simulation.md) · [部署指南](../../../../deploy/README.md)

## 结论

4 个 PR 在同一基线上合并无冲突，Compose 静态检查通过。#49 的部署测试 27/27、采集测试 4/4 通过。归档逐字节校验仍有差异，预检脚本退出 1。当前可用于准备联调，不能据此签收 4.4.4。

## 本次锁定的输入

基线为 `2e1db8db4bae8c87e8a92ba9dd0df87151ba8055`。按表中顺序在隔离的 Git 对象库执行 `git merge-tree --write-tree`，每步以两父临时提交接续。合并测试没有推送上游源码，200 个改动路径互不重叠。以下为 Git tree ID，可与独立组合结果对照。

|顺序与来源|候选提交|该步合并后的目录树|
|---|---|---|
|5 号 [#49](https://github.com/k0mondor/SE-Testing-Lab/pull/49) 升级入口|86a22fc8cf148939741ec5d331f4d6cca9bdda4e|6b210508df1ccc87a6e0fbd70f6b90f7d17dfee1|
|2 号 [#44](https://github.com/k0mondor/SE-Testing-Lab/pull/44) Core 与迁移|581b1a58a51936abee35792ac52a1eefe2e021ac|8857b52486a3a633fc442d4f7dd97c6f2a41db5c|
|1 号 [#50](https://github.com/k0mondor/SE-Testing-Lab/pull/50) 仿真|362b80a9835d71e9758d5149b92464ae2bf6ab04|d5c76484b91834e02c1bae39514aacb5cee394b4|
|3 号 [#48](https://github.com/k0mondor/SE-Testing-Lab/pull/48) 混合历史|eac6e32d859e363e1e6454f92803c5fb8663499b|41f296672fcfe3ad74bbdacc5d6081dd84550f9e|

最终 app 子树 `899172220029654027521f2fa3240c5722aae5f6`，deploy 子树 `4c0e2cc708d7b09fe28a68cf3accedbe1348242e`。与 #49 的 deploy 一致。[#47](https://github.com/k0mondor/SE-Testing-Lab/issues/47) 的完整调参及拓扑页面尚待纳入。任何输入变化后需单独记录新组合。

## 环境和部署条件

Windows，Git 2.56.0.windows.1，Python 3.12.16，Docker Compose v5.8.1。主机当时可用内存约 2.52 GiB，Docker Desktop Linux 引擎无响应。本次只执行静态配置、Git 与离线测试。未启动集群、初始化数据库、使用真实账号或操作已有卷。

- 用空测试环境文件渲染 core、simulation 和 snapshot。Core 和控制台仅绑定回环地址的 28280、28100，控制台走 /api 到 core:28280。仿真加入 infra，无宿主端口。Dockerfile 指定 10001:10001。
- 构建器配置为 `se-testing-lab/builder:jdk25-node22`。仿真基于 `python:3.13.2-slim-bookworm`，预检显式指定 `SC_SIMULATION_IMAGE=se-testing-lab/simulation:e3-362b80a9835d`。发布前需按冻结版重新构建，记录实际镜像 ID，不能复用默认 sprint1 标签推断版本。
- 外部网络 `sconnect_net` 和源卷 `deploy_backend-source` 名称固定。仅更换 Compose 项目名无法隔离它们。使用独立 Docker 环境和新源卷，控制台快照也需从同一候选重建。
- #44 Core POM 为 4.4.3-SNAPSHOT。#49 指向容器源码的安装目录，#44 新建表定义与 4.4.3.0 迁移均包含 loads_json。本次未执行 SQL。保卷复验需用旧库副本，从 4.4.2.0 升级前后核对数量、租户、用户及旧倍率，另测三节点成功与失败快照、重启重放。空库安装单独执行。

## 归档核对与责任人

按 Git 中保存的原始字节校验，不把本地换行转换计入通过。[首次输出](first.txt)和[追加换行诊断后的输出](results.txt)均保留。首轮因差异退出 1，诊断后仍退出 1，未改动组员记录。

|来源|实测|后续|
|---|---|---|
|5 号 #49 E2|1/4 直接匹配。3 份 JSON 由 LF 转成 CRLF 后均与原清单一致|提供 [Git 字节校验清单](E2-git-SHA256SUMS.txt)，原清单保留。后续以 Git 对象生成提交版清单|
|2 号 #44 正式 S1 联验|16/16 匹配，另有 5/5 份源文件与 #50 一致|[198 项检查](https://github.com/ruochen30-wq/SE-Testing-Lab/tree/581b1a58a51936abee35792ac52a1eefe2e021ac/records/sprint-3/B3/20261220-official-s1)属于 2 号联验，本次仅核对归档|
|2 号 #44 早期 B3|43/46 匹配，3 项为未提交的 __pycache__ 字节码|请作者重建排除缓存的清单，无需提交缓存|
|1 号 #50 S3|会话 2/4 匹配。dc6967fd 开头及 session-157204c1 开头两项改成 CRLF 仍不符|请作者按最终脱敏副本核对索引及导出版本。差异原因未定|
|3 号 #48|本次仅纳入混合历史补丁|#47 的页面、测试及运行记录待接收|

## 复跑

在有上述完整 Git 对象的仓库根目录运行。缺少对象时可先从课程仓库读取 PR 引用，若分支已更新需确认表内提交仍可达。脚本读取固定 SHA，不执行组员分支中的应用代码。临时目录只渲染 Compose，不连接引擎。

```powershell
git fetch --no-tags https://github.com/k0mondor/SE-Testing-Lab.git refs/pull/49/head refs/pull/44/head refs/pull/50/head refs/pull/48/head
python -B records/sprint-3/E3/20261220-preflight/preflight.py
```

[预检脚本](preflight.py)输出配置检查、10 份关键输入 SHA-256 和归档差异。校验清单中的 E2 相对路径以 #49 的 `records/sprint-2/E2/20261219-nonfunctional/` 为根。以下命令在 #49 的干净源码上执行，见[部署输出](deploy.log.txt)及[采集输出](records.log.txt)。

```powershell
python -B -m unittest discover -s deploy/tests -v
python -B -m unittest discover -s records/tests -v
```

## 冻结后复验

12 月 22–23 日按确认的同一版本与 4 号联验 T11、T12 和旧模型回归。普通未知模型在 #44 返回 404，草案写 400，等待组长裁定。记录停服请求真实状态码、超时和恢复时间，分开记录连接失败与超时。复测负载、安全和单容器恢复，副本切换需有实际冗余环境。新增实测、人工复核及 DSH 会话均单独归档，本轮未运行 DSH。
