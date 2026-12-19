# #17 合并后复验 2026-12-18

versions.txt 依次为仿真、main、#27。Docker Python 3.13.2 的 case/http/factor 共 16 项通过，命令与退出码见 docker-*.txt。PowerShell 把 stderr 空行显示成 RemoteException。首次本机倍率测试 OpenBLAS 内存不足，容器首次错误覆盖工作目录后恢复默认目录再测。

Docker 引擎随后不可用，Java 连接失败。改用本机 Python 3.13.2 Waitress，探针忽略响应间空行后严格逐条校验。JDK 25.0.1 编译 #27 原版 SimulationClient，真实 HTTP 调用 pandapower。7 个成功响应均通过独立数值对照，默认与显式 1 完全相等，4 个非法请求均 400。integration.txt 首列为倍率（null 表示省略）。未覆盖控制器、登录和数据库。依赖分别见 packages.txt 和 local.txt。

仓库根目录 PowerShell 复现，服务另开终端运行。

~~~powershell
$d='app/deliverable/productservices/simulation'
docker build -t se-testing-simulation:retest18 $d
docker run -d --name s2-real18 --mount "type=bind,source=$PWD/$d,target=/repo/$d,readonly" se-testing-simulation:retest18
# 按 docker-*.txt 首行执行
$env:OPENBLAS_NUM_THREADS='1'
.tmp/simulation-env/Scripts/python.exe -B -m waitress --listen=127.0.0.1:18919 --threads=2 app.deliverable.productservices.simulation.service:app
# 第二终端
$a='records/sprint-2/S2/20261218-retest'
New-Item -ItemType Directory -Force .tmp/probe18
git show 8f13a3b:app/deliverable/core/src/application/src/main/java/com/sconnect/server/service/simulation/SimulationClient.java | Set-Content .tmp/probe18/SimulationClient.java -Encoding ascii
javac -d .tmp/probe18 .tmp/probe18/SimulationClient.java $a/FactorProbe.java
$env:PYTHONPATH='.'
.tmp/simulation-env/Scripts/python.exe -B $a/verify.py http://127.0.0.1:18919
~~~
