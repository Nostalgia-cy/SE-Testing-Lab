# S3 三节点求解与 #44 真实 HTTP 联调

Closes #46。基于 main 2e1db8d，使用 #44 f27e74b 原版 SimulationClient、JDK 25.0.1、Python 3.13.2、pandapower 3.5.6、Waitress 3.0.2。保留双节点默认及倍率行为，三节点按 BUS-A/B 绑定独立 P/Q。接口和样例见 app/deliverable/productservices/simulation/README.md。记录位于 records/sprint-3/S3/20261219。

## 验证

- red-three 旧服务拒绝七组合法输入，缺少 loads 的请求也未按新约定处理，共八处失败。green-three 原两项通过。green-case、http、factor 三组旧测试分别通过 2、10、4 项。extra-three 在原两项基础上增加重复键与尾随内容、末端零负荷直接对比旧算例，共四项通过。按最新用例合计 20 项。补测初次遇到 Windows DLL 加载及归档权限错误，恢复后复测通过。
- three_reference.py 使用独立径向前推回代，最多 100 次，电压迭代变化小于 1e-13 kV。reference.json 的样例输入按 SAMPLES 的 A 有功、无功、B 有功、无功排列，单位 MW、Mvar。http-extra.txt 先按调用顺序列原始响应，再逐项记录输入及 ID、指标、参考值、绝对误差、容差。电压容差 1e-8 p.u.，负载率 1e-5 个百分点。
- http.txt 首轮 9/9。四角色只读复核见 sessions/index.json 和对应 Markdown。回应测试意见后扩展为 http-extra.txt 13/13，含七组合法值、五个非法值和恢复重试。合法 sweep 不含非法请求。未执行登录、数据库历史、浏览器、镜像与升级验证，需与 #44、#47 在同一候选版本复验。

## 评审处理

- 请组长确认未知模型状态码。草案写 400，原内部契约及 #44 对仅含未知 caseId 的请求返回 404 UNKNOWN_CASE，本次沿用后者。三节点缺项、混用、非法值返回 400。service.py 拒绝重复键，case.py 校验有限数及 ID。
- 求解器功率残差与参考迭代电压变化量单位不同，按输出误差验收。参考脚本只处理固定合法样例，不作请求入口。超额定负载率如实返回，越限提示为前端选做。
- 课程 DSH 四角色检查代码和证据，未独立执行命令。首次导出后补测，保留原意见。开发自测不代替成员 4 的独立验收。

## 根目录 PowerShell 复验

先按仿真 README 准备虚拟环境，确保 git 中存在 #44 f27e74b。

~~~powershell
git fetch origin refs/pull/44/head
$env:OPENBLAS_NUM_THREADS='1'
$env:PYTHONPATH='.'
$p='.tmp/simulation-env/Scripts/python.exe'
$a='records/sprint-3/S3/20261219'
& $p $a/run.py repeat three case http factor
& $p app/deliverable/productservices/simulation/three_reference.py
& $p -B -u $a/integration.py
~~~
