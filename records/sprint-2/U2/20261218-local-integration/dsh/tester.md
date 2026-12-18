# U2-DSH-20261218-CANDIDATE-REVIEW · 测试复测记录

角色会话 ID：5593f049-2315-4aab-a3ec-c8d23502502e
角色 tester ｜ 预设 test-engineer ｜ 审查对象：候选 171086f 补审查复测（非 TDD 改造、非统一候选验收）
工作目录：[U2 复核快照]
node 版本：v24.23.0

## 执行记录

- 执行时间：2026-12-18T15:56:33Z（北京时间 2026-12-18T23:56:33+0800），起止同一秒。
- 完整命令（仅执行一次，未改动命令或测试文件）：
  `node --experimental-strip-types --test app/deliverable/webconsole/src/apps/console/tests/simulation-request.test.mjs`
- 捕获方式：`node ... > review-output/tester-stdout.txt 2>&1; rc=$?; echo "EXIT=$rc"`；退出码单独回显终端，未写入原始输出文件。
- 实际退出码：0。
- 测试计数：tests 10 / pass 10 / fail 0 / cancelled 0 / skipped 0 / todo 0 / suites 0；duration_ms 106.926208。
- 原始输出：review-output/tester-stdout.txt（18 行，10 条测试均通过，无错误输出）。
- 测试文件完整性：执行前后 SHA-256 均为 `59346a8ce6c97374f0ea5df1ae0206d923c61445138637439127156615724ae4`，mtime 保持 2026-12-18T19:05:33+0800，未修改。

## 与既有 request-green.txt 对照

- 既有 request-green.txt：7 项全部通过，tests 7 / pass 7 / fail 0，duration_ms 115.048416。
- 本次候选 171086f 快照：10 项全部通过，tests 10 / pass 10 / fail 0，duration_ms 106.926208。
- 前 7 项名称与既有绿证一致（仅逐项耗时不同）；新增 3 项为历史分页/本人详情测试。既有 7 项绿灯仍是先前的本地基线证据，本次结果只代表当前快照的本地单测。

## 本单测实际覆盖

依据 tests/simulation-request.test.mjs 实际断言：

- 倍率入口与回显：0.50001 原样进入请求体且回显一致；回显 1 与请求 1.5 不一致时返回 `failed`。
- 入口拒绝：0.49999、1.50001、null、false、'1'、Infinity、NaN 返回 `invalidInput`，且不调用 request。
- 固定算例请求：POST `/simulation/run`、省略倍率时请求体为 `{"caseId":"two-bus-20kv-v1"}`、JSON 头、`responseReturn: raw`、`skipErrorHandler`、10s timeout、AbortSignal。
- 非法成功体：201、null、空 runId、未知 caseId、converged=false、重复母线、字符串负载率均返回 `failed`；422 NOT_CONVERGED 映射为 `converged: false`。
- 状态映射：400/401/403/404/413/415/422/502/503/504 分别映射为预期页面状态，且不透传服务端 message。
- 页面超时与取消：10s 截止即使底层 transport 未响应也返回 `timeout` 并 abort transport；页面 dispose abort 会取消 transport。
- 服务端分页与历史：显式 `page=1,pageSize=20` 查询 `/simulation/history`；详情 GET `/simulation/history/{runId}`；两者携带调用方 signal 与 `skipErrorHandler`。
- 历史详情校验：失败详情可含 `errorCode` 但不含 result；失败详情带 result、诊断态 errorCode、成功详情倍率不符或 runId 不符均返回 `failed`；401/403/404/500 映射为 loginRequired/forbidden/notFound/failed，不透传服务端文案。

## 未覆盖与证据缺口

- 本地单测范围：未执行服务端、浏览器或 Docker 命令，未进行真实 HTTP/数据库/求解器联调，未启动服务或写入真实数据；真实 504、明确拒绝 503、慢正文、注入 422/502/503/504、落库与历史可读性均不在本命令证明范围。
- 倍率与精度：未校验 0.5/1.25/1.5 的计算结果、BUS-LOAD/LINE-1 容差及 BUS-SLACK=1.0，也未验证页面 6 位/4 位显示与原精度；只断言前端入参、回显与失败映射。
- 边界与协议：未覆盖 API 侧 4096/4097、重复键、尾随/额外字段、413/415 真实响应、未知 case 404 的服务端行为；单测仅覆盖前端对部分状态的映射。
- 本人历史与 404 等价：未验证 B（同租户）/C（异租户）/不存在 ID 的等价 404、UUID 格式错误 400、结果损坏 500、列表无 result 字段或总数/排序（含同毫秒 runId 降序）；仅覆盖详情结构校验和状态映射。
- 服务端分页：只测一组显式 page/pageSize；未覆盖默认 20、pageSize 1/100/101、负页码/非整数 400、越界页保留总数、查询不新增记录。
- UTC 与时间展示：`createdAt` 仅作为带 Z 的测试夹具，未断言时区格式、页面时区标注或详情显示当次倍率。
- 换号与页面行为：仅覆盖页面 dispose 时取消 transport，未验证换号清缓存/清旧结果/丢弃迟到旧响应、双击防重、失败恢复按钮、超时先刷新历史及受控异常留证。
- 既有证据保持：request-red.txt 与 request-green.txt 未改动；本次未运行 runner red/green/confirm-red，未制造新红灯。

仅执行该唯一单测命令，未修改源码与既有证据。

角色会话 ID：5593f049-2315-4aab-a3ec-c8d23502502e
