# 本机搭建状态

2026-12-14，macOS arm64。工作目录是本聊天项目下SE-Testing-Lab；本地分支test/9-functional-regression，基于6571b22。仓库操作通过GitHub插件查询，未提交或推送main。

|步骤|实际状态|命令/位置|
|---|---|---|
|DSH及独立Node|安装成功，npm退出0|`npm install --prefix agent-team/.runtime node@24.23.0 @deepseek-ai/dsh@0.2.2-rc.5 --no-audit --no-fund`|
|DSH四角色配置|合成成功，服务监听127.0.0.1:3080|`bash agent-team/start.sh --check`；`bash agent-team/start.sh`|
|教师模型与真实会话|待用户在本机Settings → Models配置|本地网址在agent-team/.runtime/server.log；带令牌网址不得公开|
|本地随机凭据|prepare成功，已有配置不覆盖|`python3 deploy/prepare.py`；忽略目录deploy/.local与app/script/xaccount|
|Docker构建镜像|构建成功，退出0|`docker compose -f deploy/compose.build.yml build builder`|
|前端冻结依赖|安装成功，退出0，pnpm11.16.0|deploy/.local/dependencies.log|
|Linux源码卷|同步完成，退出0|deploy_backend-source；deploy/.local/sync.log|
|Vue类型检查|退出0|详见evidence/vue-tsc.json|
|后端构建|仍在首次下载/编译，未验收|deploy/.local/build.log；本次禁止把构建当测试通过|
|完整基础设施|尚未启动|Docker约8GB；仓库约15GB实测资源要求，用户内存安排待确认|
|SConnect初始化/登录|未执行|后端、基础设施未就绪|

本机未安装全局JDK25/Maven/PowerShell，不修改已有其他项目。DSH运行目录包含个人配置和访问令牌，全部Git忽略；不上传.runtime或本地账户文件。安装依赖引起的两个上游脚本执行位变化已还原，锁文件保持原样。

macOS可以直接使用Docker Compose及bash入口；原environment.ps1使用Windows工具，不能假定能直接运行。启动基础设施前需核对回环端口和Cassandra一次性初始化任务（成员5 PR #3已有待合并修正），不可清库重置以跳过问题。

后续DSH实际复核的任务输入见dsh-task.txt；仅作为待执行输入，不是已经执行的会话记录。
