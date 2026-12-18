# 原版五模块范围与缺口

基线：主分支 `6571b22df72030b6defaa6fe4d2ed2ed72510346` 中的教师原始 `meterials/code`。本轮从该只读源码运行静态检查，不将 app 的执行记录标成原版。版本、时间、命令和结果见 records/sprint-1/T1-a/20261214-local/。

|模块|原有范围|已有测试入口|前置环境|验证方式与本轮状态|缺口|
|---|---|---|---|---|---|
|core|认证/租户/用户/设备/资产/时序/告警/规则/报表/集成及扩展能力|script/test 的 api/parity；core src/test；script/deploy/scenarios.py|静态仅 Python；模块需JDK25/Maven；运行需DB、缓存、Kafka等|api/parity静态通过；业务和模块尚待环境|全部真实API、权限隔离、DAO/迁移、详细扩展域待执行|
|connectivity|HTTP/MQTT/CoAP/LwM2M/SNMP与网关/RPC|run.sh java 的 MQTT/LwM2M；各 transport 测试；smoke.sh|真实网关和协议客户端、测试设备|未执行|不能以core启动或解析单元测试替代协议链路|
|webconsole|登录及所有业务页面、组件/实时更新|test_ui_contract.py；script/test/ui/reports.spec.mjs|静态Python；浏览器需Node/pnpm/Playwright及服务|6项静态通过；浏览器未执行|模拟报表测试与真实API/权限/页面分别统计|
|edgeruntime|本地运行、首次同步、上下行与离线回补|edgeruntime/src 的单测/DAO测试；scenarios.py edge|独立edge与数据库、core、同步凭据|未执行|云端边缘管理不等于边缘运行端通过|
|productservices|原外部适配器占位|doc/overview.md 标为inactive placeholder|原版无可运行适配器|原外部适配器不适用（范围判定，不是通过）|新增仿真在SIM中保留；IoT Hub/AI实际在core，不排除|

## 详细能力库存（保留上游缺口）

下表逐行保留原版 `doc/parity.md` 的能力与历史状态。该文档有汇总与明细不一致（如 Reports）及历史手工验证，均不能当作本轮通过。BASE用例目前为域级首批设计，BASE-EXTENDED、BASE-OTHER-PROTOCOL 等还需要拆成可独立统计的详细场景后才能宣称完整回归。此缺口提交组长确认，未获确认前不缩减范围。

|库存ID|原始能力条目|本轮运行状态|
|---|---|---|
|INV-001|Authentication, sessions, 2FA|未执行（上游历史结果不计入本轮）|
|INV-002|Tenants, tenant profiles, subscription usage|未执行（上游历史结果不计入本轮）|
|INV-003|Users, roles, group permissions, API keys|未执行（上游历史结果不计入本轮）|
|INV-004|Customers and owners|未执行（上游历史结果不计入本轮）|
|INV-005|Devices, device profiles, credentials, connectivity|未执行（上游历史结果不计入本轮）|
|INV-006|Assets, asset profiles, entity views, relations|未执行（上游历史结果不计入本轮）|
|INV-007|Telemetry, attributes, calculated fields|未执行（上游历史结果不计入本轮）|
|INV-008|Alarms, alarm rules, comments|未执行（上游历史结果不计入本轮）|
|INV-009|Rule engine, rule chains, component descriptors|未执行（上游历史结果不计入本轮）|
|INV-010|Dashboards, widget bundles, SCADA symbols|未执行（上游历史结果不计入本轮）|
|INV-011|Notifications (templates, targets, rules, centre)|未执行（上游历史结果不计入本轮）|
|INV-012|Queues, queue stats, monitoring|未执行（上游历史结果不计入本轮）|
|INV-013|OTA packages|未执行（上游历史结果不计入本轮）|
|INV-014|Edge management, edge events, sync|未执行（上游历史结果不计入本轮）|
|INV-015|Integrations and data forwarding|未执行（上游历史结果不计入本轮）|
|INV-016|Reports|未执行（上游历史结果不计入本轮）|
|INV-017|Secrets and encryption keys|未执行（上游历史结果不计入本轮）|
|INV-018|White labelling|未执行（上游历史结果不计入本轮）|
|INV-019|Mobile applications and bundles|未执行（上游历史结果不计入本轮）|
|INV-020|AI (models, chat, solutions, tools)|未执行（上游历史结果不计入本轮）|
|INV-021|Agent (apps, profiles, applications, bulk actions)|未执行（上游历史结果不计入本轮）|
|INV-022|Scheduler events|未执行（上游历史结果不计入本轮）|
|INV-023|Solution templates, IoT Hub, export/import|未执行（上游历史结果不计入本轮）|
|INV-024|Git version control of entities|未执行（上游历史结果不计入本轮）|
|INV-025|Trendz (external product)|未执行（上游历史结果不计入本轮）|
|INV-026|Protocol transports: HTTP, MQTT|未执行（上游历史结果不计入本轮）|
|INV-027|Protocol transports: CoAP, LwM2M, SNMP|未执行（上游历史结果不计入本轮）|
|INV-028|Username/password login, refresh token, logout|未执行（上游历史结果不计入本轮）|
|INV-029|Public sign-up / self registration|未执行（上游历史结果不计入本轮）|
|INV-030|Two-factor authentication|未执行（上游历史结果不计入本轮）|
|INV-031|OAuth2 (clients, domains, templates)|未执行（上游历史结果不计入本轮）|
|INV-032|User token access, API keys|未执行（上游历史结果不计入本轮）|
|INV-033|Tenant CRUD and tenant profile|未执行（上游历史结果不计入本轮）|
|INV-034|Usage / subscription limits enforced|未执行（上游历史结果不计入本轮）|
|INV-035|Owners hierarchy (tenant → customer → user)|未执行（上游历史结果不计入本轮）|
|INV-036|Device CRUD, credentials, server-side attributes|未执行（上游历史结果不计入本轮）|
|INV-037|Device profile, provisioning strategies, alarms|未执行（上游历史结果不计入本轮）|
|INV-038|Device connectivity events / activity state|未执行（上游历史结果不计入本轮）|
|INV-039|RPC to device (v1 REST, MQTT, gateway)|未执行（上游历史结果不计入本轮）|
|INV-040|Gateway API (gateway device impersonating children)|未执行（上游历史结果不计入本轮）|
|INV-041|Asset and asset profile CRUD|未执行（上游历史结果不计入本轮）|
|INV-042|Entity view (telemetry/attribute copy)|未执行（上游历史结果不计入本轮）|
|INV-043|Relations CRUD and query|未执行（上游历史结果不计入本轮）|
|INV-044|Entity group membership and permissions|未执行（上游历史结果不计入本轮）|
|INV-045|Timeseries write/read (HTTP, MQTT)|未执行（上游历史结果不计入本轮）|
|INV-046|Attributes write/read, scopes|未执行（上游历史结果不计入本轮）|
|INV-047|Latest values cache and WebSocket subscription|未执行（上游历史结果不计入本轮）|
|INV-048|Calculated fields (simple, script, geofence, alarm)|未执行（上游历史结果不计入本轮）|
|INV-049|Telemetry deletion and TTL|未执行（上游历史结果不计入本轮）|
|INV-050|Alarm create/update from rule engine|未执行（上游历史结果不计入本轮）|
|INV-051|Alarm rules (create/clear, propagation)|未执行（上游历史结果不计入本轮）|
|INV-052|Ack / clear / assign, comments|未执行（上游历史结果不计入本轮）|
|INV-053|Rule chain CRUD, root chain per tenant/profile|未执行（上游历史结果不计入本轮）|
|INV-054|Component descriptors (filter/enrichment/transform/action/external)|未执行（上游历史结果不计入本轮）|
|INV-055|Script nodes (SC_EXPRESSION / JS)|未执行（上游历史结果不计入本轮）|
|INV-056|Queue selection per node|未执行（上游历史结果不计入本轮）|
|INV-057|Debug events and events query|未执行（上游历史结果不计入本轮）|
|INV-058|Dashboard CRUD, assignment to customers|未执行（上游历史结果不计入本轮）|
|INV-059|Dashboard viewer (widgets, aliases, time window)|未执行（上游历史结果不计入本轮）|
|INV-060|Widget support matrix (`typeFullFqn` → full / degraded / none)|未执行（上游历史结果不计入本轮）|
|INV-061|Dashboard designer (add/move/resize widgets, edit data keys, save)|未执行（上游历史结果不计入本轮）|
|INV-062|Typed API client generated from the OpenAPI document|未执行（上游历史结果不计入本轮）|
|INV-063|Widget bundles and widget types|未执行（上游历史结果不计入本轮）|
|INV-064|Widget editor / aliases / time window|未执行（上游历史结果不计入本轮）|
|INV-065|SCADA symbols|未执行（上游历史结果不计入本轮）|
|INV-066|Report templates and preview render|未执行（上游历史结果不计入本轮）|
|INV-067|Scheduled reports|未执行（上游历史结果不计入本轮）|
|INV-068|Notification templates/targets/rules|未执行（上游历史结果不计入本轮）|
|INV-069|Notification centre, unread counters|未执行（上游历史结果不计入本轮）|
|INV-070|Edge CRUD, assignment of entity groups|未执行（上游历史结果不计入本轮）|
|INV-071|First sync (tenant, groups, profiles, devices, attributes)|未执行（上游历史结果不计入本轮）|
|INV-072|Downlink: cloud → edge entity updates|未执行（上游历史结果不计入本轮）|
|INV-073|Uplink: edge → cloud telemetry and attributes|未执行（上游历史结果不计入本轮）|
|INV-074|Edge RPC, alarms, rule engine on the edge|未执行（上游历史结果不计入本轮）|
|INV-075|Local queue durability while offline|未执行（上游历史结果不计入本轮）|
|INV-076|Edge CoAP/LwM2M listeners|未执行（上游历史结果不计入本轮）|
|INV-077|HTTP transport|未执行（上游历史结果不计入本轮）|
|INV-078|MQTT transport (v3.1.1/5, SSL, Sparkplug)|未执行（上游历史结果不计入本轮）|
|INV-079|CoAP transport|未执行（上游历史结果不计入本轮）|
|INV-080|LwM2M transport|未执行（上游历史结果不计入本轮）|
|INV-081|SNMP transport|未执行（上游历史结果不计入本轮）|
|INV-082|Integration host process|未执行（上游历史结果不计入本轮）|
|INV-083|Integration CRUD and uplink/downlink converters|未执行（上游历史结果不计入本轮）|
|INV-084|Integration plugins (HTTP, MQTT, Kafka, OPC-UA, Azure, AWS, GCP, RabbitMQ, Pulsar, Tuya)|未执行（上游历史结果不计入本轮）|
|INV-085|Reports and report templates|未执行（上游历史结果不计入本轮）|
|INV-086|Report scheduling|未执行（上游历史结果不计入本轮）|
|INV-087|Secrets / encryption keys|未执行（上游历史结果不计入本轮）|
|INV-088|White labelling|未执行（上游历史结果不计入本轮）|
|INV-089|AI models, chat, solutions, tools|未执行（上游历史结果不计入本轮）|
|INV-090|Agent (applications, profiles, bulk actions)|未执行（上游历史结果不计入本轮）|
|INV-091|Scheduler events|未执行（上游历史结果不计入本轮）|
|INV-092|Solution templates / IoT Hub / export-import|未执行（上游历史结果不计入本轮）|
|INV-093|Git version control of entities|未执行（上游历史结果不计入本轮）|
|INV-094|Trendz|未执行（上游历史结果不计入本轮）|

## 执行注意

- `run.sh ui` 在缺 Playwright/服务器时会输出 skipped 但返回成功；必须读子套件输出，不能登记浏览器通过。
- `scenarios.py` 默认 core 为28080、HTTP transport为28081，并使用示例账号；课程core是28280。执行前适配本地环境及专用账号，不盲跑默认示例。
- `run.sh java` 使用离线 Maven，需先安装 reactor 依赖，缺缓存属于阻塞。
- 原版已知 JS 规则节点问题、地图底图缺失、缺 UI 的能力见原版 parity/gaps，不直接认定为仿真新增回归。
