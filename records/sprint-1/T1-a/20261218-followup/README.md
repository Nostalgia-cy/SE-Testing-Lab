# T1-a 后续复验 · 2026-12-18

本目录记录 PR16 重放到组长最新 `upstream/main`（`c049f1f`）后的独立复验。目标是核对 G0 v1 更新是否影响同学4维护的 BASE/SIM/FINAL 入口，并把静态检查、导出数值复核、仿真服务单测和真实集成区分记录。

## 结果摘要

|范围|结果|说明|
|---|---|---|
|BASE 原版静态检查|通过 3/3|`meterials/code`，不冒充业务回归|
|BASE 开发副本静态检查|通过 3/3|`app`，单列记录|
|应用 API 契约|通过 10/10|`bash app/script/test/run.sh api`|
|应用上游一致性|通过 7/7|`bash app/script/test/run.sh parity`|
|应用界面契约|通过 6/6|浏览器子套件因未安装 Playwright 跳过，未计为浏览器通过|
|独立数值参考|通过 3/3|不读取被测 HTTP 输出|
|仿真服务单测|阻塞|本机 Python 环境缺少 `pandapower`，未执行并列为阻塞|
|真实 core/浏览器/权限链路|未执行|同学2、3及组长已有独立记录，本目录不代计|

## 可复现命令

```sh
python3 -B tests/baseline/run_offline.py --source meterials/code --output <new-output>
python3 -B tests/baseline/run_offline.py --source app --output <new-output>
python3 -B -m unittest discover -s tests/fixtures/simulation -p 'test_reference.py' -v
python3 -B tests/fixtures/simulation/check_reference.py records/sprint-1/S1-a/20261214-fixed-case/result.json
bash app/script/test/run.sh api
bash app/script/test/run.sh parity
bash app/script/test/run.sh ui
python3 -B -m unittest discover -s app/deliverable/productservices/simulation/tests/case -v
python3 -B -m unittest discover -s app/deliverable/productservices/simulation/tests/http -v
```

静态、契约和参考检查的命令结果见本目录 `evidence/`。仿真单测的失败原因是环境依赖缺失，不是业务断言失败；安装 `app/deliverable/productservices/simulation/requirements.txt` 后应在新目录重新执行。G0 真实 HTTP、权限拒绝、下游故障和页面记录引用主分支已有的 `S1-b/`、`B1/`、`U1-b/` 材料，不计入本次独立通过数。
