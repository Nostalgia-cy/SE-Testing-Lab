# 功能测试数据

账号、密码、API key 和令牌仅保存在本机忽略目录或进程环境中，不提交。

为每轮生成唯一前缀 `T1-<日期>-<运行编号>`。需要两个独立租户 A/B、A 租户内两个不同用户、普通客户用户、租户管理员、仿真工程师。角色具体授权由 G0 确认。每次请求记录用例 ID、匿名账号别名、时间及运行 ID，证据删除认证头和个人信息。

测试后按依赖逆序删除本轮对象，不能删除共享租户、数据库或卷。原版 scenarios.py 会保留数据且使用示例账号，不可直接套用到个人环境；先核对凭据、服务拓扑及清理清单。

## 固定算例独立复核

`simulation/pr11-result.json` 来自同学1 PR #11 的已提交输出，不是本机运行 pandapower 的结果。固定来源：
https://github.com/Thorns-06/SE-Testing-Lab/blob/1dcec3c78480632b5f420b09d15a32a4a88a4165/records/sprint-1/S1-a/20261214-fixed-case/result.json

`check_reference.py` 使用每相物理量迭代 `Vr = Vs - Z × conj(Sphase / Vr)`，并检查线路电压方程及负荷复功率残差。与同学1的标幺二次方程解析实现分离。输入来自其已明确的网络定义：线电压20 kV、三相1 MW/0.3 Mvar、线路0.2+j0.4 Ω、额定电流100 A、无并联支路、平衡节点1 p.u.。仅适用此固定网络，不能证明其他网络或倍率正确。

```sh
python3 -B tests/fixtures/simulation/check_reference.py tests/fixtures/simulation/pr11-result.json
python3 -B -m unittest discover -s tests/fixtures/simulation -p 'test_reference.py' -v
```

候选绝对容差为电压 `1e-8 p.u.`、负载率 `1e-5` 个百分点；确认来源和数值一致不等于组长已批准课程范围，也不等于真实HTTP集成通过。SIM-NUMERIC 仍需在真实运行上执行。
