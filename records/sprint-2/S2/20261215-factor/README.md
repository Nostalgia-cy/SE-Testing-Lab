# R09 / T09 倍率联调 · 2026-12-15

基线 185b0fc，按 #17 验证第二轮规划。Windows、CPython 3.13.2、pandapower 3.5.6、Java 25。测试前设 OPENBLAS_NUM_THREADS=1。红灯见 red-factor.txt，旧服务将合法倍率拒为 400。实现后相同用例通过，见 green-factor.txt。原有算例和 HTTP 回归分别见 green-case.txt、green-http.txt。共 16 项通过，包括 4 个工作线程同时请求不同倍率。

## 真实传输与计算

使用 #10 的原版 SimulationClient（2f7cdfe）经回环地址调用真实 Docker 服务。首次验证脚本遇到响应末尾换行，首个请求 200 后按行解析失败。Java 探针去除响应首尾空白后复跑，见 [实际输出](integration.txt)。首列 null 表示请求省略倍率。7 个成功响应均通过独立解析参考核对，4 个非法输入均为 400 INVALID_INPUT。实际输出与参考值按 G0 原始值容差比较。

| 倍率 | 负荷节点电压 p.u. | 线路负载率 % |
|---|---:|---:|
| 0.5 | 0.999599749 | 15.07531834 |
| 1.0 | 0.999198997 | 30.16272931 |
| 1.5 | 0.998797741 | 45.26227028 |

## 复现

在仓库根目录按模块 README 启动容器，映射到本机 8080。另开 PowerShell，使用模块虚拟环境。

```powershell
git fetch origin refs/pull/10/head
$dir = 'records/sprint-2/S2/20261215-factor'
$source = git show 2f7cdfe:app/deliverable/core/src/application/src/main/java/com/sconnect/server/service/simulation/SimulationClient.java
[IO.File]::WriteAllLines((Join-Path $PWD '.tmp/SimulationClient.java'), [string[]]$source)
javac -d .tmp .tmp/SimulationClient.java "$dir/FactorProbe.java"
$env:PYTHONPATH = $PWD.Path
.\.tmp\simulation-env\Scripts\python.exe -B "$dir/verify.py" http://127.0.0.1:8080
```

#10 控制器仍限制请求仅包含 caseId。正式业务路由、鉴权、页面与历史需要成员 2、3、4、5 接入第二轮版本后联合验收。

DSH 事后独立复验见 [四角色导出](sessions/index.json)。主会话有条件通过，需求角色只查看接口层。随后直接核验 build_network 在 0.5、1、1.5 下的 P/Q 等比例缩放，以及 solve_case 对布尔、空、字符串、无穷、NaN、越界值的拒绝，均通过。
