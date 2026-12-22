# U3 历史审查修复与复测

前端验证提交为 `543ed6c`，基于团队主线 `2e1db8d`。环境为本机隔离 Core #44 `581b1a5`、求解器 #50 `362b80a`、PostgreSQL 16 和 Chromium。控制台运行 Vite 生产构建，临时构建配置写入 `VITE_GLOB_API_URL=/api`，预览将 API 转发至本机 Core。浏览器使用同租户两个临时仿真工程师，凭据在私有文件中。旧记录依据团队 Core 的迁移证据核对。

| DSH 发现 | 修复与结果 |
| --- | --- |
| 历史查询加载状态可能一直等待 | 列表、详情和求解共用 10 秒页面截止与取消逻辑。模拟共享客户端始终不返回，列表、详情仍按时结束并中止传输。Chromium 暂扣两条真实 HTTP 200 响应，页面均提示超时，重试从真实 Core 读回。 |
| 有记录的页返回空列表 | 拒绝当前有效页的矛盾空列表。零记录和越过末页时的合法空页仍可展示。 |
| 历史页出现重复运行编号 | 按 UUID 不区分大小写比较并拒绝重复行。 |

[DSH 原审查](../dsh/README.md)保留候选 `c88442b` 和当时独立复跑的 18 项结果。修复前新增 4 项断言失败（18 通过、4 失败），[修复后 22 项通过](request-green.txt)。[初次浏览器运行](browser-initial.txt)停在等待详情超时提示；排查时，生产预览首次构建缺少注入的 API 前缀，使用临时构建配置修正。最终在带正确 API 路径的生产预览上完成[六组 Chromium 回归](browser.txt)，包括真实双节点、三节点仅改 Q 与 P/Q 联调、混合历史还原、受控超时和两类迟到响应。在途详情响应于换号后释放，页面只显示新账号自己的历史。真实响应和页面见[脱敏响应](browser-responses.json)、[三节点拓扑](three-bus-topology.png)、[历史详情](three-bus-history.png)。

旧双节点记录的接口字段与迁移前的格式一致。Core #44 的迁移复测保存了成功记录的 1.25 倍率及 `result_json`，也保存了无结果的失败记录及其 0.5 倍率。本轮 Chromium 从真实 Core 核对双节点倍率还原，旧库迁移的独立部署复验按原分工执行。[Core #44 迁移复验](https://github.com/ruochen30-wq/SE-Testing-Lab/blob/581b1a58a51936abee35792ac52a1eefe2e021ac/records/sprint-3/B3/20261219-sprint3/upgrade-retry-check.txt)

## 实跑命令

```bash
# 仓库根目录
node --experimental-strip-types --test app/deliverable/webconsole/src/apps/console/tests/simulation-request.test.mjs
node app/script/test/ui/simulation-multicase-live.mjs
python3 -B -m unittest discover -s deploy/tests -v
bash -n deploy/build-backend.sh
python3 -B -m unittest discover -s records/tests -v

# app 目录
bash script/check/naming.sh
bash script/check/scripts.sh
bash script/check/service-types.sh
bash script/check/endpoints.sh
bash script/check/widgets.sh --check
bash script/check/openapi.sh --spec <本人已有隔离环境的控制台 OpenAPI 快照>
python3 -B -m unittest discover -s script/test -p 'test_*.py' -v

# app/deliverable/webconsole/src/apps/console 目录
node ../../node_modules/vue-tsc/bin/vue-tsc.js --noEmit --skipLibCheck
RAYON_NUM_THREADS=2 node ../../node_modules/vite/bin/vite.js build --mode production
```

浏览器所需私有环境变量见 [U3 复跑说明](../README.md)。检查结果见[结构工作流本地复跑](structure-checks.txt)、[应用契约、对齐及静态检查](app-checks.txt)、[类型检查和生产构建](build.txt)。按结构工作流用 PowerShell 7.5.4 解析 `deploy/environment.ps1` 和 `app/script/xinfra.ps1`。本轮范围为前端，后端模块 Java 测试和其他功能的全栈场景未重跑。独立 T11/T12 和统一候选部署验收由团队执行。
