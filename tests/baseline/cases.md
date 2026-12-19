# BASE 原版回归用例

用例设计与执行结果分离。每个ID包含多个检查步骤，任一步失败则该ID失败；子项未完成不能判整项通过。SIM 的未定合同由 G0 确认后固化。

## BASE-STATIC-API 离线路由与方法契约

- 模块：core/webconsole
- 版本：SConnect 4.4.1；源码锚点 6571b22df72030b6defaa6fe4d2ed2ed72510346/meterials/code
- 前置：无服务；Python3
- 角色：无账号
- 输入：原版源码
- 步骤：执行 API 契约脚本
- 预期：10 项契约断言全部通过
- 入口：python3 -B -m unittest discover -s script/test -p test_api_contract.py -v
- 清理：无

## BASE-STATIC-PARITY 原版能力差异清单

- 模块：core/webconsole
- 版本：SConnect 4.4.1；源码锚点 6571b22df72030b6defaa6fe4d2ed2ed72510346/meterials/code
- 前置：无服务；Python3
- 角色：无账号
- 输入：提交内 parity-baseline.json
- 步骤：执行 parity 脚本
- 预期：7 项断言通过；已知差距仍保留
- 入口：python3 -B -m unittest discover -s script/test -p test_parity.py -v
- 清理：无

## BASE-STATIC-UI 路由、事件和翻译连线

- 模块：webconsole
- 版本：SConnect 4.4.1；源码锚点 6571b22df72030b6defaa6fe4d2ed2ed72510346/meterials/code
- 前置：无服务；Python3
- 角色：无账号
- 输入：Vue 源码
- 步骤：执行 UI 契约脚本
- 预期：6 项断言通过
- 入口：python3 -B -m unittest discover -s script/test -p test_ui_contract.py -v
- 清理：无

## BASE-AUTH 登录、错误密码、刷新与退出

- 模块：core/webconsole
- 版本：SConnect 4.4.1；源码锚点 6571b22df72030b6defaa6fe4d2ed2ed72510346/meterials/code
- 前置：core/console 可用；专用租户
- 角色：租户管理员
- 输入：正确密码、错误密码、过期令牌
- 步骤：登录并查询当前用户；错误密码登录；刷新；退出后使用旧会话访问受保护页面
- 预期：身份及租户正确；错误凭据拒绝；刷新有效；退出不可继续浏览受保护内容
- 入口：浏览器＋API
- 清理：退出；撤销测试令牌

## BASE-USERS 用户及角色原流程

- 模块：core/webconsole
- 版本：SConnect 4.4.1；源码锚点 6571b22df72030b6defaa6fe4d2ed2ed72510346/meterials/code
- 前置：两个隔离测试租户
- 角色：租户管理员/客户用户
- 输入：唯一前缀用户、不同权限角色
- 步骤：新建用户并激活；登录查询本人；禁止低权限用户创建管理员；停用后重试登录
- 预期：角色与归属正确；越权拒绝；停用生效
- 入口：浏览器＋API
- 清理：删除本轮用户

## BASE-TENANT 租户、租户配置及使用限额

- 模块：core
- 版本：SConnect 4.4.1；源码锚点 6571b22df72030b6defaa6fe4d2ed2ed72510346/meterials/code
- 前置：独立测试环境；系统管理员
- 角色：系统管理员/租户管理员
- 输入：两个租户、低限额租户配置
- 步骤：创建并关联配置；编辑查询；达到限额后再创建对象；另一租户读对象
- 预期：CRUD 持久化；限额拒绝；租户不可互读
- 入口：浏览器＋API
- 清理：逆序删除本轮对象及租户

## BASE-CUSTOMER 客户与所有权分配

- 模块：core/webconsole
- 版本：SConnect 4.4.1；源码锚点 6571b22df72030b6defaa6fe4d2ed2ed72510346/meterials/code
- 前置：已有租户和设备
- 角色：租户管理员/客户用户
- 输入：本轮客户、设备
- 步骤：创建客户；分配设备；客户查询；取消分配后再查询
- 预期：只见获分配设备；撤回后不可访问
- 入口：浏览器＋API
- 清理：删除设备、客户

## BASE-DEVICE 设备、配置、凭据

- 模块：core/webconsole
- 版本：SConnect 4.4.1；源码锚点 6571b22df72030b6defaa6fe4d2ed2ed72510346/meterials/code
- 前置：core；测试租户
- 角色：租户管理员
- 输入：唯一设备名、设备配置、测试凭据
- 步骤：创建配置和设备；改名；查询详情和凭据；删除设备后查询
- 预期：字段持久化；凭据不出现在公开列表；删除后不存在
- 入口：浏览器＋API
- 清理：删除设备及配置

## BASE-ASSET 资产、实体视图、关系、分组

- 模块：core/webconsole
- 版本：SConnect 4.4.1；源码锚点 6571b22df72030b6defaa6fe4d2ed2ed72510346/meterials/code
- 前置：core；已备测试设备
- 角色：租户管理员/客户用户
- 输入：资产与配置、设备视图、关系、实体组
- 步骤：创建各对象；添加设备关系与组成员；查询视图；移除关系后复查；客户越权访问
- 预期：对象和关系一致；视图范围正确；组权限生效
- 入口：浏览器＋API
- 清理：逆序删除视图、关系、组、资产及配置

## BASE-TELEMETRY 时序、属性、删除及 TTL

- 模块：core/connectivity
- 版本：SConnect 4.4.1；源码锚点 6571b22df72030b6defaa6fe4d2ed2ed72510346/meterials/code
- 前置：core/HTTP transport；设备凭据
- 角色：租户管理员/设备
- 输入：temperature=42、timestamp、server/shared 属性
- 步骤：上报时序；查询最新与区间；修改属性并分别读取 scope；删除指定时间段；按已配置 TTL 等待再读
- 预期：值及时间正确；scope 不串；删除/TTL 按配置生效
- 入口：HTTP transport＋API
- 清理：删除本轮设备

## BASE-CALCULATED 计算字段与地理围栏

- 模块：core
- 版本：SConnect 4.4.1；源码锚点 6571b22df72030b6defaa6fe4d2ed2ed72510346/meterials/code
- 前置：core 规则处理可用
- 角色：租户管理员
- 输入：数值字段、脚本、围栏内外坐标
- 步骤：逐项创建计算字段；发布已知输入；验证计算值及进入/离开事件
- 预期：计算和边界事件与配置相符；非法脚本给出错误
- 入口：API＋页面
- 清理：删除字段、设备

## BASE-ALARM 告警产生、确认、分配、清除与评论

- 模块：core/webconsole
- 版本：SConnect 4.4.1；源码锚点 6571b22df72030b6defaa6fe4d2ed2ed72510346/meterials/code
- 前置：core/HTTP transport
- 角色：租户管理员
- 输入：阈值30；温度31后29；评论
- 步骤：配置规则；上报31；确认/分配/评论；上报29并查询活动日志
- 预期：仅符合条件时告警；状态与评论持久化；恢复后清除
- 入口：scenarios.py alarm＋浏览器人工补充
- 清理：删除本轮规则、告警、设备

## BASE-RULE 规则链与脚本已知缺陷

- 模块：core
- 版本：SConnect 4.4.1；源码锚点 6571b22df72030b6defaa6fe4d2ed2ed72510346/meterials/code
- 前置：core/HTTP transport
- 角色：租户管理员
- 输入：SC_EXPRESSION 与 JS 等价转换链
- 步骤：运行 rulechain 场景；另建 JS 等价链上报相同输入；查输出及节点事件
- 预期：SC_EXPRESSION 结果正确；JS 不得丢消息；既有 JS 缺陷独立登记
- 入口：scenarios.py rulechain＋API
- 清理：删除本轮链及设备配置

## BASE-DASHBOARD 仪表盘设计、分配、实时组件

- 模块：core/webconsole
- 版本：SConnect 4.4.1；源码锚点 6571b22df72030b6defaa6fe4d2ed2ed72510346/meterials/code
- 前置：core/console/HTTP transport
- 角色：租户管理员/客户用户
- 输入：表格、折线、告警组件及新时序
- 步骤：创建并保存布局；重新打开；分配客户；上报数据并观察 WebSocket 更新；取消分配
- 预期：布局持久化；组件更新；客户权限随分配变化
- 入口：scenarios.py dashboard、alarm-push＋浏览器
- 清理：取消分配并删除仪表盘和设备

## BASE-WIDGET 组件、别名、时间窗和 SCADA

- 模块：webconsole
- 版本：SConnect 4.4.1；源码锚点 6571b22df72030b6defaa6fe4d2ed2ed72510346/meterials/code
- 前置：core/console；组件资料
- 角色：租户管理员
- 输入：支持/降级/未知类型、时间窗、实体别名
- 步骤：分别渲染组件；改变别名与时间窗；重开设计器
- 预期：已支持项正确；降级明确说明；未知类型不空白；过滤生效
- 入口：浏览器；widgets.sh 仅静态辅助
- 清理：删除测试仪表盘/组件

## BASE-NOTIFY 通知模板、目标、规则与未读

- 模块：core/webconsole
- 版本：SConnect 4.4.1；源码锚点 6571b22df72030b6defaa6fe4d2ed2ed72510346/meterials/code
- 前置：core/console/Mailpit
- 角色：租户管理员/接收用户
- 输入：唯一主题、通知事件
- 步骤：创建模板和目标规则；触发；核对 Mailpit 与通知中心；标记已读
- 预期：目标正确；未读数递减；其他用户不可见私人通知
- 入口：浏览器＋API＋Mailpit
- 清理：删除规则目标模板及测试邮件

## BASE-REPORT 报表生成、保存与调度

- 模块：core/webconsole
- 版本：SConnect 4.4.1；源码锚点 6571b22df72030b6defaa6fe4d2ed2ed72510346/meterials/code
- 前置：core/console/HTTP transport；模板
- 角色：租户管理员
- 输入：CSV 模板、周期调度
- 步骤：执行 report/schedule；下载对照源时序；暂停调度并观察一个周期
- 预期：CSV 内容匹配；存储可读；暂停后不再产生新报表
- 入口：scenarios.py report、schedule＋浏览器
- 清理：删除本轮调度、模板、报表、设备

## BASE-INTEGRATION 集成与转换器

- 模块：core
- 版本：SConnect 4.4.1；源码锚点 6571b22df72030b6defaa6fe4d2ed2ed72510346/meterials/code
- 前置：core/integration executor
- 角色：租户管理员
- 输入：HTTP webhook、上行/下行转换器
- 步骤：执行 integrations；检查设备时序；修改转换器后重送；记录其他26种连接器差距
- 预期：真实 webhook 入库；转换与下行正确；未连接类型不计通过
- 入口：scenarios.py integrations
- 清理：删除本轮集成及设备

## BASE-MQTT MQTT 连接、时序、RPC、网关

- 模块：connectivity
- 版本：SConnect 4.4.1；源码锚点 6571b22df72030b6defaa6fe4d2ed2ed72510346/meterials/code
- 前置：MQTT gateway/core；MQTT 客户端
- 角色：设备/网关凭据
- 输入：正确/错误凭据、子设备上报、RPC
- 步骤：连接并订阅；上报读回；发起 RPC 并响应；网关代子设备上报；错误凭据重连
- 预期：鉴权拒绝错误凭据；消息归属及 RPC 对应正确
- 入口：协议客户端＋API
- 清理：断开客户端；删除测试网关和设备

## BASE-HTTP HTTP 上报、属性和非法令牌

- 模块：connectivity
- 版本：SConnect 4.4.1；源码锚点 6571b22df72030b6defaa6fe4d2ed2ed72510346/meterials/code
- 前置：HTTP gateway/core
- 角色：设备凭据
- 输入：有效 JSON、错误 JSON、无效令牌
- 步骤：发送时序并读回；读取共享属性；分别提交错误 JSON 和无效令牌
- 预期：正常数据一致；错误输入和无效令牌明确拒绝
- 入口：HTTP 客户端＋API
- 清理：删除测试设备

## BASE-OTHER-PROTOCOL CoAP、LwM2M、SNMP

- 模块：connectivity
- 版本：SConnect 4.4.1；源码锚点 6571b22df72030b6defaa6fe4d2ed2ed72510346/meterials/code
- 前置：各网关、协议客户端、设备配置
- 角色：各协议凭据
- 输入：合法消息、错误凭据/对象路径
- 步骤：各协议独立连接上报读回；非法输入重试；登记每一协议实际状态
- 预期：数据与对象路径对应；非法请求拒绝；不以 MQTT 代替
- 入口：协议客户端＋API
- 清理：断开并删除本轮设备

## BASE-EDGE 首次同步、上下行、离线回补

- 模块：edgeruntime
- 版本：SConnect 4.4.1；源码锚点 6571b22df72030b6defaa6fe4d2ed2ed72510346/meterials/code
- 前置：独立 edge DB/运行端及云端连接
- 角色：边缘专用凭据
- 输入：设备、属性、离线期间带序号时序
- 步骤：首次同步；云端修改属性；边缘上报；断开测试边缘连接后写入；恢复并对账
- 预期：上下行一致；离线数据恢复无丢失；重复行为按合同
- 入口：scenarios.py edge＋边缘客户端
- 清理：仅恢复测试连接；删除本轮边缘对象

## BASE-SESSION-EXTRA 注册、2FA、API key

- 模块：core/webconsole
- 版本：SConnect 4.4.1；源码锚点 6571b22df72030b6defaa6fe4d2ed2ed72510346/meterials/code
- 前置：core/console/Mailpit；对应功能已配置
- 角色：专用测试账号
- 输入：验证码、错误验证码、API key
- 步骤：注册并验证；启用2FA后正确/错误验证码登录；生成 API key 后访问并撤销重试
- 预期：正确认证成功；错误拒绝；撤销 key 无效
- 入口：浏览器＋API
- 清理：撤销key；关闭测试2FA；删除账号

## BASE-OTA OTA 包及下发

- 模块：core
- 版本：SConnect 4.4.1；源码锚点 6571b22df72030b6defaa6fe4d2ed2ed72510346/meterials/code
- 前置：测试设备；已知小型固件
- 角色：租户管理员/设备
- 输入：测试包、校验和、版本
- 步骤：上传包关联设备；设备请求分块；拼接校验；查询更新状态
- 预期：字节及摘要一致；版本与状态正确
- 入口：API＋设备客户端
- 清理：解除关联并删除测试包和设备

## BASE-EXTENDED 队列监控、移动应用、AI、Agent、导入导出及外部服务

- 模块：core/webconsole
- 版本：SConnect 4.4.1；源码锚点 6571b22df72030b6defaa6fe4d2ed2ed72510346/meterials/code
- 前置：依 app/doc/parity.md 为各域准备依赖；需逐项确认范围
- 角色：专用管理员
- 输入：每域最小合法配置与非法配置
- 步骤：逐域执行创建、查询、修改、删除及越权验证；登记秘密/密钥轮换、白标、IoT Hub、Git版本控制、Trendz 的服务依赖和缺口
- 预期：逐域结果单列；缺失 UI 或外部服务不得视为已通过；范围待组长确认
- 入口：API＋浏览器；详细范围见 scope.md
- 清理：逆序删除本轮对象；撤销测试外部凭据

## BASE-JAVA 上游模块单元测试

- 模块：core/connectivity
- 版本：SConnect 4.4.1；源码锚点 6571b22df72030b6defaa6fe4d2ed2ed72510346/meterials/code
- 前置：JDK25/Maven3.9及已安装 reactor 依赖
- 角色：无账号
- 输入：run.sh 注册的模块测试
- 步骤：运行 java 套件；保存每模块 surefire 报告
- 预期：各注册测试真实执行；缺依赖记阻塞
- 入口：bash script/test/run.sh java
- 清理：无

## BASE-UI-BROWSER 报表页面模拟浏览器测试

- 模块：webconsole
- 版本：SConnect 4.4.1；源码锚点 6571b22df72030b6defaa6fe4d2ed2ed72510346/meterials/code
- 前置：Node22/pnpm；Playwright；console :3001
- 角色：模拟账号
- 输入：上游 reports.spec.mjs
- 步骤：运行 UI 浏览器套件；检查实际执行数量与 skip
- 预期：所有浏览器断言通过；模拟 API 单独标识
- 入口：bash script/test/run.sh ui
- 清理：停止本轮开发服务器
