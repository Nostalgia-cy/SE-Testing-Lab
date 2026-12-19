# DSH 会话导出 · 只读审查错误映射与脱敏

- 任务 ID：`B2-DSH-20261218-FEEDBACK`
- 主会话/子会话 ID：`bacde00d-2664-4f1e-b8a8-232a01d4e662`
- Agent 预设：`developer`
- 父会话：`session-0225647e-d43d-4285-9d09-24f1551360ab`
- 子角色标签：只读审查错误映射与脱敏
- 模型：`deepseek-flash`；推理等级：`high`
- 工作目录：`/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab`
- 来源：DSH `session.v4.jsonl.zstd`。
- 导出范围：实际用户/父 Agent 消息、助手可见正文、工具调用参数和工具实际结果。
- 已排除：模型内部 reasoning/思考、传输握手、轮询/用量事件、系统提示和凭证。

## 用户 / 父 Agent 输入

你是独立角色 developer（developer）。任务 B2-DSH-20261218-FEEDBACK：对已实现候选做实现后只读代码审查，不修改任何源码/测试/docs/配置/记录，不运行测试或构建，不运行 runner、不提交推送。仅读取任务相关文件，不扫描全仓，不读取/输出密钥、密码、令牌或 /private/tmp 账号文件。

请只读审查（路径均在 app/deliverable/core/src/application/src/main/java/com/sconnect/server/ 与 src/test/java/com/sconnect/server/ 下）：
- 实现：controller/BaseController.java、exception/SconnectErrorResponseHandler.java、service/simulation/SimulationClient.java、controller/SimulationController.java
- 测试：controller/BaseControllerExceptionMappingTest.java、exception/UnreadableRequestBodyHandlerTest.java、service/simulation/SimulationClientTest.java、controller/SimulationControllerTest.java、controller/UserRoleAssignmentTest.java、dao/service/validator/SimulationEngineerValidatorTest.java
- 必要背景：docs/architecture.md 错误映射、docs/backend-feedback-20261218.md；父证据 records/sprint-2/B2/20261218-review-fixes/ 的 README.md、before-red.txt、green.txt、issue30-loopback.txt、issue30-unresponsive.txt、issue30-loopback-core-log.txt、issue30-timeout-core-log.txt（只读审阅，不冒称复跑）。

审查重点：
1. 两层 HttpMessageNotReadableException 映射（BaseController 与 SconnectErrorResponseHandler 平台分发/通用 runtime 入口）是否固定安全 400、不泄露 Jackson 类名/解析位置/异常原文，且类型正确的合法对象仍能进入 403 越权或正常建号。
2. 通用处理器其他分支是否受此次改动影响（原有异常分类/行为回归风险）。
3. SimulationClient.UnavailableException 是否保留 cause（含非超时 I/O 原因）供安全分类；SimulationController.failureType 分类与日志是否只用 runId/固定分类/耗时，不写端点、身份、下游正文或异常原文；G0 的 503（拒绝连接/一般连接失败）与 504（连接超时/请求总超时）映射是否保持，是否误把真实超时改成 503。
4. 报告真实缺陷（如有，给出文件行号与触发路径）、非阻断风险、缺失测试；区分父证据已验证与本机未验证。不要修改代码或跑测试。

最终答复尽量精简：给结论、发现分类（缺陷/风险/缺失测试）、关键文件行号；末尾单列「最终交接」正文（≤100字，中文，将原样保存到 dsh/handoff/developer.md）。

Your final answer is delivered automatically if your parent is still online. Include the result and relevant evidence in that answer; the parent does not receive your full transcript, tool output, or reasoning. If your last action is a message to your parent, the completion notice omits your final answer; include the result and relevant evidence in that message.

## 用户 / 父 Agent 输入

<system-reminder>
The following information describes your current session:

Current working directory: "/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab".

Current DSH file policy: workspace-write. Any available operation enforced by the DSH file sandbox may modify files under the session workspace: "/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab". Some platform temporary areas may also be writable.

Approval prompts are disabled in this session: actions that require approval are rejected automatically — do not request sandbox escalation (do not set `sandbox_permissions`).

You are a subagent delegated by agent "lead".
Your name is "developer".
The root agent of your collaboration tree is "lead".

To message other agents, use send_message({ agent: "<agent-name>", message: "..." }).
Use list_agents({}) to find your collaborator agents and their names.

You are a delegated subagent: your permission scope was fixed when you were started and cannot be widened from inside this session — operations that require approval are rejected automatically. When the task needs access beyond that scope, do not retry the denied operation; state the limitation in your reply so the delegating agent can handle it.

Current DeepSeek Harness implementation checkout: "/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab/agent-team/.runtime/".

Current DeepSeek Harness Web GUI URL: "http://127.0.0.1:3080".
</system-reminder>

## 用户 / 父 Agent 输入

Time sampled while preparing turn 1, step 1: 2026-12-18T10:12:54+08:00[Asia/Shanghai]
Browser time zone for this request: unavailable. Ask the user to clarify otherwise-unqualified dates and times.
Elapsed since the preceding model-visible message: unavailable.

## 工具调用 · `bash`

调用 ID：`call_00_6MiWz0tg6FfO0ELkbH3B0278`

```text
{
  "description": "Locate task files and confirm working directory",
  "command": "pwd; ls app/deliverable/core 2>/dev/null; ls records/sprint-2/B2/20261218-review-fixes/ 2>/dev/null; ls docs/architecture.md docs/backend-feedback-20261218.md 2>/dev/null"
}
```

### 实际结果 · `bash` · `call_00_6MiWz0tg6FfO0ELkbH3B0278`

```text
/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab
config
doc
script
src
test
README.md
before-red.exit
before-red.txt
core-application-build.txt
dsh
green.exit
green.txt
issue30-loopback-core-log.txt
issue30-loopback.exit
issue30-loopback.txt
issue30-timeout-core-log.txt
issue30-unresponsive.exit
issue30-unresponsive.txt
module-tests.exit
module-tests.txt
registered-java-suite.exit
registered-java-suite.txt
verify_issue30.py
verify_issue31.py
docs/architecture.md
docs/backend-feedback-20261218.md
```

## 工具调用 · `bash`

调用 ID：`call_00_zxgjvElsXgF4iFsyBfV74264`

```text
{
  "description": "List target implementation and test files",
  "command": "cd app/deliverable/core/src && find main/java/com/sconnect/server test/java/com/sconnect/server -type f \\( -name 'BaseController.java' -o -name 'SconnectErrorResponseHandler.java' -o -name 'SimulationClient.java' -o -name 'SimulationController.java' -o -name 'BaseControllerExceptionMappingTest.java' -o -name 'UnreadableRequestBodyHandlerTest.java' -o -name 'SimulationClientTest.java' -o -name 'SimulationControllerTest.java' -o -name 'UserRoleAssignmentTest.java' -o -name 'SimulationEngineerValidatorTest.java' \\) 2>/dev/null"
}
```

### 实际结果 · `bash` · `call_00_zxgjvElsXgF4iFsyBfV74264`

```text
(no output)
[exit code: 1]
```

## 工具调用 · `bash`

调用 ID：`call_00_zG4zeprsOSgvnuFzmYED5990`

```text
{
  "description": "Inspect core directory layout",
  "command": "cd app/deliverable/core && ls; echo ---; ls src 2>/dev/null; echo ---; find . -maxdepth 4 -type d -name server 2>/dev/null | head"
}
```

### 实际结果 · `bash` · `call_00_zG4zeprsOSgvnuFzmYED5990`

```text
config
doc
script
src
test
---
CONTRIBUTING.md
MAINTAINERS.md
README.md
application
build.sh
build_proto.sh
common
dao
edgequery
integration
lombok.config
migrator
monitoring
pom.xml
pull_request_template.md
report
rest-client
rule-engine
security.md
---
```

## 工具调用 · `bash`

调用 ID：`call_00_ET_8E3skEgn8Ph7ybondMxx1722`

```text
{
  "description": "Find target Java files under application module",
  "command": "cd app/deliverable/core/src && find application -type f \\( -name 'BaseController.java' -o -name 'SconnectErrorResponseHandler.java' -o -name 'SimulationClient.java' -o -name 'SimulationController.java' -o -name 'BaseControllerExceptionMappingTest.java' -o -name 'UnreadableRequestBodyHandlerTest.java' -o -name 'SimulationClientTest.java' -o -name 'SimulationControllerTest.java' -o -name 'UserRoleAssignmentTest.java' -o -name 'SimulationEngineerValidatorTest.java' \\) 2>/dev/null"
}
```

### 实际结果 · `bash` · `call_00_ET_8E3skEgn8Ph7ybondMxx1722`

```text
application/src/test/java/com/sconnect/server/dao/service/validator/SimulationEngineerValidatorTest.java
application/src/test/java/com/sconnect/server/controller/UserRoleAssignmentTest.java
application/src/test/java/com/sconnect/server/controller/BaseControllerExceptionMappingTest.java
application/src/test/java/com/sconnect/server/controller/SimulationControllerTest.java
application/src/test/java/com/sconnect/server/service/simulation/SimulationClientTest.java
application/src/test/java/com/sconnect/server/exception/UnreadableRequestBodyHandlerTest.java
application/src/main/java/com/sconnect/server/controller/SimulationController.java
application/src/main/java/com/sconnect/server/controller/BaseController.java
application/src/main/java/com/sconnect/server/service/simulation/SimulationClient.java
application/src/main/java/com/sconnect/server/exception/SconnectErrorResponseHandler.java
```

## 工具调用 · `read`

调用 ID：`call_00_aeQ4go7Nc58rnDe1Ldhr7043`

```text
{
  "file_path": "app/deliverable/core/src/application/src/main/java/com/sconnect/server/controller/BaseController.java"
}
```

## 工具调用 · `read`

调用 ID：`call_01_uTczPOv1AhZk6xYbufUu9304`

```text
{
  "file_path": "app/deliverable/core/src/application/src/main/java/com/sconnect/server/exception/SconnectErrorResponseHandler.java"
}
```

### 实际结果 · `read` · `call_00_aeQ4go7Nc58rnDe1Ldhr7043`

```text
<path>/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab/app/deliverable/core/src/application/src/main/java/com/sconnect/server/controller/BaseController.java</path>
<type>file</type>
<content>
1: // SPDX-FileCopyrightText: Copyright The ThingsBoard Authors
2: // SPDX-FileCopyrightText: Modifications Copyright ThingsBoard, Inc.
3: // SPDX-License-Identifier: Apache-2.0 AND BUSL-1.1
4: package com.sconnect.server.controller;
5: 
6: import com.fasterxml.jackson.databind.JsonNode;
7: import com.fasterxml.jackson.databind.node.ObjectNode;
8: import com.google.common.util.concurrent.ListenableFuture;
9: import jakarta.mail.MessagingException;
10: import jakarta.servlet.ServletOutputStream;
11: import jakarta.servlet.http.HttpServletResponse;
12: import jakarta.validation.ConstraintViolation;
13: import lombok.Getter;
14: import org.slf4j.Logger;
15: import org.springframework.beans.factory.annotation.Autowired;
16: import org.springframework.beans.factory.annotation.Value;
17: import org.springframework.dao.DataAccessException;
18: import org.springframework.http.HttpHeaders;
19: import org.springframework.http.HttpStatus;
20: import org.springframework.http.MediaType;
21: import org.springframework.http.ResponseEntity;
22: import org.springframework.http.converter.HttpMessageNotReadableException;
23: import org.springframework.security.authentication.BadCredentialsException;
24: import org.springframework.security.core.Authentication;
25: import org.springframework.security.core.context.SecurityContextHolder;
26: import org.springframework.web.bind.MethodArgumentNotValidException;
27: import org.springframework.web.bind.annotation.ExceptionHandler;
28: import org.springframework.web.context.request.async.AsyncRequestTimeoutException;
29: import org.springframework.web.context.request.async.DeferredResult;
30: import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;
31: import org.thingsboard.ai.common.data.usage.ApiUsageInfo;
32: import com.sconnect.common.util.DonAsynchron;
33: import com.sconnect.common.util.JacksonUtil;
34: import com.sconnect.common.util.ScBiFunction;
35: import com.sconnect.server.cluster.ScClusterService;
36: import com.sconnect.server.common.data.ContactBased;
37: import com.sconnect.server.common.data.Customer;
38: import com.sconnect.server.common.data.CustomerInfo;
39: import com.sconnect.server.common.data.Dashboard;
40: import com.sconnect.server.common.data.DashboardInfo;
41: import com.sconnect.server.common.data.Device;
42: import com.sconnect.server.common.data.DeviceInfo;
43: import com.sconnect.server.common.data.DeviceProfile;
44: import com.sconnect.server.common.data.EntityType;
45: import com.sconnect.server.common.data.EntityView;
46: import com.sconnect.server.common.data.EntityViewInfo;
47: import com.sconnect.server.common.data.GroupEntity;
48: import com.sconnect.server.common.data.HasName;
49: import com.sconnect.server.common.data.HomeDashboardInfo;
50: import com.sconnect.server.common.data.OtaPackage;
51: import com.sconnect.server.common.data.OtaPackageInfo;
52: import com.sconnect.server.common.data.StringUtils;
53: import com.sconnect.server.common.data.ScResource;
54: import com.sconnect.server.common.data.ScResourceInfo;
55: import com.sconnect.server.common.data.Tenant;
56: import com.sconnect.server.common.data.TenantEntity;
57: import com.sconnect.server.common.data.TenantInfo;
58: import com.sconnect.server.common.data.TenantProfile;
59: import com.sconnect.server.common.data.User;
60: import com.sconnect.server.common.data.UserInfo;
61: import com.sconnect.server.common.data.agent.Agent;
62: import com.sconnect.server.common.data.agent.AgentAppEvent;
63: import com.sconnect.server.common.data.agent.AgentAppProfile;
64: import com.sconnect.server.common.data.agent.AgentAppProfileInfo;
65: import com.sconnect.server.common.data.agent.AgentAppUnit;
66: import com.sconnect.server.common.data.agent.AgentBulkAction;
67: import com.sconnect.server.common.data.agent.AgentProfile;
68: import com.sconnect.server.common.data.agent.AgentProfileInfo;
69: import com.sconnect.server.common.data.agent.AgentApplication;
70: import com.sconnect.server.common.data.ai.AiModel;
71: import com.sconnect.server.common.data.alarm.Alarm;
72: import com.sconnect.server.common.data.alarm.AlarmComment;
73: import com.sconnect.server.common.data.alarm.AlarmInfo;
74: import com.sconnect.server.common.data.asset.Asset;
75: import com.sconnect.server.common.data.asset.AssetInfo;
76: import com.sconnect.server.common.data.asset.AssetProfile;
77: import com.sconnect.server.common.data.audit.ActionType;
78: import com.sconnect.server.common.data.blob.BlobEntity;
79: import com.sconnect.server.common.data.blob.BlobEntityWithCustomerInfo;
80: import com.sconnect.server.common.data.cf.CalculatedField;
81: import com.sconnect.server.common.data.cf.configuration.CalculatedFieldConfiguration;
82: import com.sconnect.server.common.data.converter.Converter;
83: import com.sconnect.server.common.data.domain.Domain;
84: import com.sconnect.server.common.data.edge.Edge;
85: import com.sconnect.server.common.data.edge.EdgeInfo;
86: import com.sconnect.server.common.data.exception.EntityVersionMismatchException;
87: import com.sconnect.server.common.data.exception.SconnectErrorCode;
88: import com.sconnect.server.common.data.exception.SconnectException;
89: import com.sconnect.server.common.data.group.EntityGroup;
90: import com.sconnect.server.common.data.group.EntityGroupInfo;
91: import com.sconnect.server.common.data.id.AgentApplicationId;
92: import com.sconnect.server.common.data.id.AgentAppEventId;
93: import com.sconnect.server.common.data.id.AgentAppProfileId;
94: import com.sconnect.server.common.data.id.AgentAppUnitId;
95: import com.sconnect.server.common.data.id.AgentBulkActionId;
96: import com.sconnect.server.common.data.id.AgentProfileId;
97: import com.sconnect.server.common.data.id.AgentId;
98: import com.sconnect.server.common.data.id.AiModelId;
99: import com.sconnect.server.common.data.id.AlarmCommentId;
100: import com.sconnect.server.common.data.id.AlarmId;
101: import com.sconnect.server.common.data.id.ApiKeyId;
102: import com.sconnect.server.common.data.id.AssetId;
103: import com.sconnect.server.common.data.id.AssetProfileId;
104: import com.sconnect.server.common.data.id.BlobEntityId;
105: import com.sconnect.server.common.data.id.CalculatedFieldId;
106: import com.sconnect.server.common.data.id.ConverterId;
107: import com.sconnect.server.common.data.id.CustomMenuId;
108: import com.sconnect.server.common.data.id.CustomerId;
109: import com.sconnect.server.common.data.id.DashboardId;
110: import com.sconnect.server.common.data.id.DeviceId;
111: import com.sconnect.server.common.data.id.DeviceProfileId;
112: import com.sconnect.server.common.data.id.DomainId;
113: import com.sconnect.server.common.data.id.EdgeId;
114: import com.sconnect.server.common.data.id.EntityGroupId;
115: import com.sconnect.server.common.data.id.EntityId;
116: import com.sconnect.server.common.data.id.EntityIdFactory;
117: import com.sconnect.server.common.data.id.EntityViewId;
118: import com.sconnect.server.common.data.id.GroupPermissionId;
119: import com.sconnect.server.common.data.id.HasId;
120: import com.sconnect.server.common.data.id.IntegrationId;
121: import com.sconnect.server.common.data.id.JobId;
122: import com.sconnect.server.common.data.id.MobileAppBundleId;
123: import com.sconnect.server.common.data.id.MobileAppId;
124: import com.sconnect.server.common.data.id.NotificationTargetId;
125: import com.sconnect.server.common.data.id.OAuth2ClientId;
126: import com.sconnect.server.common.data.id.OtaPackageId;
127: import com.sconnect.server.common.data.id.QueueId;
128: import com.sconnect.server.common.data.id.ReportId;
129: import com.sconnect.server.common.data.id.ReportTemplateId;
130: import com.sconnect.server.common.data.id.RoleId;
131: import com.sconnect.server.common.data.id.RpcId;
132: import com.sconnect.server.common.data.id.RuleChainId;
133: import com.sconnect.server.common.data.id.RuleNodeId;
134: import com.sconnect.server.common.data.id.SchedulerEventId;
135: import com.sconnect.server.common.data.id.SecretId;
136: import com.sconnect.server.common.data.id.ScResourceId;
137: import com.sconnect.server.common.data.id.TenantId;
138: import com.sconnect.server.common.data.id.TenantProfileId;
139: import com.sconnect.server.common.data.id.UUIDBased;
140: import com.sconnect.server.common.data.id.UserId;
141: import com.sconnect.server.common.data.id.WidgetTypeId;
142: import com.sconnect.server.common.data.id.WidgetsBundleId;
143: import com.sconnect.server.common.data.integration.Integration;
144: import com.sconnect.server.common.data.job.Job;
145: import com.sconnect.server.common.data.menu.CustomMenu;
146: import com.sconnect.server.common.data.menu.CustomMenuInfo;
147: import com.sconnect.server.common.data.mobile.app.MobileApp;
148: import com.sconnect.server.common.data.mobile.bundle.MobileAppBundle;
149: import com.sconnect.server.common.data.notification.targets.NotificationTarget;
150: import com.sconnect.server.common.data.oauth2.OAuth2Client;
151: import com.sconnect.server.common.data.page.PageData;
152: import com.sconnect.server.common.data.page.PageLink;
153: import com.sconnect.server.common.data.page.SortOrder;
154: import com.sconnect.server.common.data.page.TimePageLink;
155: import com.sconnect.server.common.data.pat.ApiKey;
156: import com.sconnect.server.common.data.permission.GroupPermission;
157: import com.sconnect.server.common.data.permission.GroupPermissionInfo;
158: import com.sconnect.server.common.data.permission.MergedUserPermissions;
159: import com.sconnect.server.common.data.permission.Operation;
160: import com.sconnect.server.common.data.permission.Resource;
161: import com.sconnect.server.common.data.plugin.ComponentDescriptor;
162: import com.sconnect.server.common.data.plugin.ComponentType;
163: import com.sconnect.server.common.data.query.EntityDataSortOrder;
164: import com.sconnect.server.common.data.query.EntityKey;
165: import com.sconnect.server.common.data.queue.Queue;
166: import com.sconnect.server.common.data.report.Report;
167: import com.sconnect.server.common.data.report.ReportTemplate;
168: import com.sconnect.server.common.data.report.ReportTemplateInfo;
169: import com.sconnect.server.common.data.role.Role;
170: import com.sconnect.server.common.data.role.RoleType;
171: import com.sconnect.server.common.data.rpc.Rpc;
172: import com.sconnect.server.common.data.rule.RuleChain;
173: import com.sconnect.server.common.data.rule.RuleChainType;
174: import com.sconnect.server.common.data.rule.RuleNode;
175: import com.sconnect.server.common.data.scheduler.SchedulerEvent;
176: import com.sconnect.server.common.data.scheduler.SchedulerEventWithCustomerInfo;
177: import com.sconnect.server.common.data.secret.SecretInfo;
178: import com.sconnect.server.common.data.security.Authority;
179: import com.sconnect.server.common.data.security.UserCredentials;
180: import com.sconnect.server.common.data.util.ThrowingBiFunction;
181: import com.sconnect.server.common.data.widget.WidgetTypeDetails;
182: import com.sconnect.server.common.data.widget.WidgetTypeInfo;
183: import com.sconnect.server.common.data.widget.WidgetsBundle;
184: import com.sconnect.server.dao.agent.AgentAppEventService;
185: import com.sconnect.server.dao.agent.AgentAppProfileService;
186: import com.sconnect.server.dao.agent.AgentAppUnitService;
187: import com.sconnect.server.dao.agent.AgentApplicationService;
188: import com.sconnect.server.dao.agent.AgentBulkActionService;
189: import com.sconnect.server.dao.agent.AgentProfileService;
190: import com.sconnect.server.dao.agent.AgentService;
191: import com.sconnect.server.dao.ai.AiModelService;
192: import com.sconnect.server.dao.alarm.AlarmCommentService;
193: import com.sconnect.server.dao.asset.AssetProfileService;
194: import com.sconnect.server.dao.asset.AssetService;
195: import com.sconnect.server.dao.attributes.AttributesService;
196: import com.sconnect.server.dao.audit.AuditLogService;
197: import com.sconnect.server.dao.blob.BlobEntityService;
198: import com.sconnect.server.dao.cf.CalculatedFieldService;
199: import com.sconnect.server.dao.converter.ConverterService;
200: import com.sconnect.server.dao.customer.CustomerService;
201: import com.sconnect.server.dao.dashboard.DashboardService;
202: import com.sconnect.server.dao.device.ClaimDevicesService;
203: import com.sconnect.server.dao.device.DeviceCredentialsService;
204: import com.sconnect.server.dao.device.DeviceProfileService;
205: import com.sconnect.server.dao.device.DeviceService;
206: import com.sconnect.server.dao.domain.DomainService;
207: import com.sconnect.server.dao.edge.EdgeService;
208: import com.sconnect.server.dao.entity.EntityService;
209: import com.sconnect.server.dao.entityview.EntityViewService;
210: import com.sconnect.server.dao.exception.IncorrectParameterException;
211: import com.sconnect.server.dao.group.EntityGroupService;
212: import com.sconnect.server.dao.grouppermission.GroupPermissionService;
213: import com.sconnect.server.dao.integration.IntegrationService;
214: import com.sconnect.server.dao.job.JobService;
215: import com.sconnect.server.dao.menu.CustomMenuService;
216: import com.sconnect.server.dao.mobile.MobileAppBundleService;
217: import com.sconnect.server.dao.mobile.MobileAppService;
218: import com.sconnect.server.dao.model.ModelConstants;
219: import com.sconnect.server.dao.notification.NotificationTargetService;
220: import com.sconnect.server.dao.oauth2.OAuth2ClientService;
221: import com.sconnect.server.dao.oauth2.OAuth2ConfigTemplateService;
222: import com.sconnect.server.dao.ota.DeviceGroupOtaPackageService;
223: import com.sconnect.server.dao.ota.OtaPackageService;
224: import com.sconnect.server.dao.ota.OtaPackageStateService;
225: import com.sconnect.server.dao.pat.ApiKeyService;
226: import com.sconnect.server.dao.queue.QueueService;
227: import com.sconnect.server.dao.relation.RelationService;
228: import com.sconnect.server.dao.report.ReportService;
229: import com.sconnect.server.dao.report.ReportTemplateService;
230: import com.sconnect.server.dao.resource.ResourceService;
231: import com.sconnect.server.dao.role.RoleService;
232: import com.sconnect.server.dao.rpc.RpcService;
233: import com.sconnect.server.dao.rule.RuleChainService;
234: import com.sconnect.server.dao.scheduler.SchedulerEventService;
235: import com.sconnect.server.dao.secret.SecretService;
236: import com.sconnect.server.dao.service.ConstraintValidator;
237: import com.sconnect.server.dao.service.Validator;
238: import com.sconnect.server.dao.tenant.ScTenantProfileCache;
239: import com.sconnect.server.dao.tenant.TenantProfileService;
240: import com.sconnect.server.dao.tenant.TenantService;
241: import com.sconnect.server.dao.user.UserService;
242: import com.sconnect.server.dao.widget.WidgetTypeService;
243: import com.sconnect.server.dao.widget.WidgetsBundleService;
244: import com.sconnect.server.dao.wl.WhiteLabelingService;
245: import com.sconnect.server.exception.DataValidationException;
246: import com.sconnect.server.exception.EntitiesLimitExceededException;
247: import com.sconnect.server.exception.SconnectErrorResponseHandler;
248: import com.sconnect.server.queue.discovery.PartitionService;
249: import com.sconnect.server.queue.discovery.ScServiceInfoProvider;
250: import com.sconnect.server.queue.provider.ScQueueProducerProvider;
251: import com.sconnect.server.queue.util.ScCoreComponent;
252: import com.sconnect.server.service.action.EntityActionService;
253: import com.sconnect.server.service.entitiy.ScLogEntityActionService;
254: import com.sconnect.server.service.agent.bulk.AgentBulkActionProcessingService;
255: import com.sconnect.server.service.entitiy.ai.ScAiModelService;
256: import com.sconnect.server.service.entitiy.ota.group.ScDeviceGroupOtaPackageService;
257: import com.sconnect.server.service.entitiy.user.ScUserSettingsService;
258: import com.sconnect.server.service.profile.ScAssetProfileCache;
259: import com.sconnect.server.service.profile.ScDeviceProfileCache;
260: import com.sconnect.server.service.query.EntityQueryService;
261: import com.sconnect.server.service.scheduler.SchedulerService;
262: import com.sconnect.server.service.ai.ScAiService;
263: import com.sconnect.server.service.component.ComponentDiscoveryService;
264: import com.sconnect.server.service.security.model.SecurityUser;
265: import com.sconnect.server.service.security.permission.AccessControlService;
266: import com.sconnect.server.service.security.permission.OwnersCacheService;
267: import com.sconnect.server.service.security.permission.UserPermissionsService;
268: import com.sconnect.server.service.state.DeviceStateService;
269: import com.sconnect.server.service.sync.ie.exporting.ExportableEntitiesService;
270: import com.sconnect.server.service.sync.versioncontrol.EntitiesVersionControlService;
271: import com.sconnect.server.service.telemetry.AlarmSubscriptionService;
272: import com.sconnect.server.service.telemetry.TelemetrySubscriptionService;
273: 
274: import java.io.IOException;
275: import java.net.URI;
276: import java.nio.charset.StandardCharsets;
277: import java.util.ArrayList;
278: import java.util.Arrays;
279: import java.util.Collections;
280: import java.util.Comparator;
281: import java.util.List;
282: import java.util.Objects;
283: import java.util.Optional;
284: import java.util.Set;
285: import java.util.UUID;
286: import java.util.concurrent.ExecutionException;
287: import java.util.function.BiConsumer;
288: import java.util.function.BiFunction;
289: import java.util.function.Function;
290: import java.util.function.Predicate;
291: import java.util.stream.Collectors;
292: import java.util.zip.GZIPOutputStream;
293: 
294: import static org.thingsboard.ai.common.data.usage.Resource.AI_CREDITS;
295: import static com.sconnect.server.common.data.StringUtils.isNotEmpty;
296: import static com.sconnect.server.common.data.query.EntityKeyType.ENTITY_FIELD;
297: import static com.sconnect.server.controller.ControllerConstants.DEFAULT_DASHBOARD;
298: import static com.sconnect.server.controller.ControllerConstants.HOME_DASHBOARD;
299: import static com.sconnect.server.controller.UserController.YOU_DON_T_HAVE_PERMISSION_TO_PERFORM_THIS_OPERATION;
300: import static com.sconnect.server.dao.service.Validator.validateId;
301: 
302: @ScCoreComponent
303: public abstract class BaseController {
304: 
305:     protected static final String HOME_DASHBOARD_ID = "homeDashboardId";
306:     protected static final String HOME_DASHBOARD_HIDE_TOOLBAR = "homeDashboardHideToolbar";
307: 
308:     protected final Logger log = org.slf4j.LoggerFactory.getLogger(getClass());
309: 
310:     /*Swagger UI description*/
311: 
312:     @Autowired
313:     private SconnectErrorResponseHandler errorResponseHandler;
314: 
315:     @Autowired
316:     protected AccessControlService accessControlService;
317: 
318:     @Autowired
319:     protected TenantService tenantService;
320: 
321:     @Autowired
322:     protected TenantProfileService tenantProfileService;
323: 
324:     @Autowired
325:     protected CustomerService customerService;
326: 
327:     @Autowired
328:     protected UserService userService;
329: 
330:     @Autowired
331:     protected WhiteLabelingService whiteLabelingService;
332: 
333:     @Autowired
334:     protected ScUserSettingsService userSettingsService;
335: 
336:     @Autowired
337:     protected DeviceService deviceService;
338: 
339:     @Autowired
340:     protected DeviceProfileService deviceProfileService;
341: 
342:     @Autowired
343:     protected AssetService assetService;
344: 
345:     @Autowired
346:     protected AssetProfileService assetProfileService;
347: 
348:     @Autowired
349:     protected IntegrationService integrationService;
350: 
351:     @Autowired
352:     protected ConverterService converterService;
353: 
354:     @Autowired
355:     protected AlarmSubscriptionService alarmService;
356: 
357:     @Autowired
358:     protected AlarmCommentService alarmCommentService;
359: 
360:     @Autowired
361:     protected DeviceCredentialsService deviceCredentialsService;
362: 
363:     @Autowired
364:     protected WidgetsBundleService widgetsBundleService;
365: 
366:     @Autowired
367:     protected WidgetTypeService widgetTypeService;
368: 
369:     @Autowired
370:     protected DashboardService dashboardService;
371: 
372:     @Autowired
373:     protected OAuth2ClientService oAuth2ClientService;
374: 
375:     @Autowired
376:     protected DomainService domainService;
377: 
378:     @Autowired
379:     protected MobileAppService mobileAppService;
380: 
381:     @Autowired
382:     protected MobileAppBundleService mobileAppBundleService;
383: 
384:     @Autowired
385:     protected OAuth2ConfigTemplateService oAuth2ConfigTemplateService;
386: 
387:     @Autowired
388:     protected ComponentDiscoveryService componentDescriptorService;
389: 
390:     @Autowired
391:     protected RuleChainService ruleChainService;
392: 
393:     @Autowired
394:     protected ScClusterService scClusterService;
395: 
396:     @Autowired
397:     protected ScAiService aiService;
398: 
399:     @Autowired
400:     protected RelationService relationService;
401: 
402:     @Autowired
403:     protected EntityGroupService entityGroupService;
404: 
405:     @Autowired
406:     protected OwnersCacheService ownersCacheService;
407: 
408:     @Autowired
409:     protected SchedulerEventService schedulerEventService;
410: 
411:     @Autowired
412:     protected BlobEntityService blobEntityService;
413: 
414:     @Autowired
415:     protected ReportTemplateService reportTemplateService;
416: 
417:     @Autowired
418:     protected ReportService reportService;
419: 
420:     @Autowired
421:     protected AuditLogService auditLogService;
422: 
423:     @Autowired
424:     protected DeviceStateService deviceStateService;
425: 
426:     @Autowired
427:     protected SchedulerService schedulerService;
428: 
429:     @Autowired
430:     protected EntityViewService entityViewService;
431: 
432:     @Autowired
433:     protected RoleService roleService;
434: 
435:     @Autowired
436:     protected GroupPermissionService groupPermissionService;
437: 
438:     @Autowired
439:     protected TelemetrySubscriptionService tsSubService;
440: 
441:     @Autowired
442:     protected AttributesService attributesService;
443: 
444:     @Autowired
445:     protected UserPermissionsService userPermissionsService;
446: 
447:     @Autowired
448:     protected ClaimDevicesService claimDevicesService;
449: 
450:     @Autowired
451:     protected PartitionService partitionService;
452: 
453:     @Autowired
454:     protected ScServiceInfoProvider serviceInfoProvider;
455: 
456:     @Autowired
457:     protected ResourceService resourceService;
458: 
459:     @Autowired
460:     protected OtaPackageService otaPackageService;
461: 
462:     @Autowired
463:     protected OtaPackageStateService otaPackageStateService;
464: 
465:     @Autowired
466:     protected DeviceGroupOtaPackageService deviceGroupOtaPackageService;
467: 
468:     @Autowired
469:     protected ScDeviceGroupOtaPackageService scDeviceGroupOtaPackageService;
470: 
471:     @Autowired
472:     protected RpcService rpcService;
473: 
474:     @Autowired
475:     protected ScQueueProducerProvider producerProvider;
476: 
477:     @Autowired
478:     protected EntityQueryService entityQueryService;
479: 
480:     @Autowired
481:     protected EntityService entityService;
482: 
483:     @Autowired
484:     protected ScTenantProfileCache tenantProfileCache;
485: 
486:     @Autowired
487:     protected ScDeviceProfileCache deviceProfileCache;
488: 
489:     @Autowired
490:     protected ScAssetProfileCache assetProfileCache;
491: 
492:     @Autowired(required = false)
493:     protected EdgeService edgeService;
494: 
495:     @Autowired
496:     protected ScLogEntityActionService logEntityActionService;
497: 
498:     @Autowired
499:     protected EntityActionService entityActionService;
500: 
501:     @Autowired
502:     protected QueueService queueService;
503: 
504:     @Autowired
505:     protected EntitiesVersionControlService vcService;
506: 
507:     @Autowired
508:     protected ExportableEntitiesService entitiesService;
509: 
510:     @Autowired
511:     protected CustomMenuService customMenuService;
512: 
513:     @Autowired
514:     protected NotificationTargetService notificationTargetService;
515: 
516:     @Autowired
517:     protected JobService jobService;
518: 
519:     @Autowired
520:     protected CalculatedFieldService calculatedFieldService;
521: 
522:     @Autowired
523:     protected SecretService secretService;
524: 
525:     @Autowired
526:     protected AiModelService aiModelService;
527: 
528:     @Autowired
529:     protected ScAiModelService scAiModelService;
530: 
531:     @Autowired
532:     protected ApiKeyService apiKeyService;
533: 
534:     @Autowired
535:     protected AgentService agentService;
536: 
537:     @Autowired
538:     protected AgentApplicationService agentAppService;
539: 
540:     @Autowired
541:     protected AgentAppProfileService agentAppProfileService;
542: 
543:     @Autowired
544:     protected AgentProfileService agentProfileService;
545: 
546:     @Autowired
547:     protected AgentBulkActionProcessingService agentBulkActionProcessingService;
548: 
549:     @Autowired
550:     protected AgentAppUnitService agentAppUnitService;
551: 
552:     @Autowired
553:     protected AgentAppEventService agentAppEventService;
554: 
555:     @Autowired
556:     protected AgentBulkActionService agentBulkActionService;
557: 
558:     @Value("${server.log_controller_error_stack_trace}")
559:     @Getter
560:     private boolean logControllerErrorStackTrace;
561: 
562:     @Value("${edges.enabled}")
563:     @Getter
564:     protected boolean edgesEnabled;
565: 
566:     @ExceptionHandler(Exception.class)
567:     public void handleControllerException(Exception e, HttpServletResponse response) {
568:         SconnectException sconnectException = handleException(e);
569:         if (sconnectException.getErrorCode() == SconnectErrorCode.GENERAL && sconnectException.getCause() instanceof Exception
570:             && StringUtils.equals(sconnectException.getCause().getMessage(), sconnectException.getMessage())) {
571:             e = (Exception) sconnectException.getCause();
572:         } else {
573:             e = sconnectException;
574:         }
575:         errorResponseHandler.handle(e, response);
576:     }
577: 
578:     @ExceptionHandler(SconnectException.class)
579:     public void handleSconnectException(SconnectException ex, HttpServletResponse response) {
580:         errorResponseHandler.handle(ex, response);
581:     }
582: 
583:     /**
584:      * @deprecated Exceptions that are not of {@link SconnectException} type
585:      * are now caught and mapped to {@link SconnectException} by
586:      * {@link ExceptionHandler} {@link BaseController#handleControllerException(Exception, HttpServletResponse)}
587:      * which basically acts like the following boilerplate:
588:      * {@code
589:      *  try {
590:      *      someExceptionThrowingMethod();
591:      *  } catch (Exception e) {
592:      *      throw handleException(e);
593:      *  }
594:      * }
595:      * */
596:     @Deprecated
597:     SconnectException handleException(Exception exception) {
598:         return handleException(exception, true);
599:     }
600: 
601:     private SconnectException handleException(Throwable exception, boolean logException) {
602:         if (logException && logControllerErrorStackTrace) {
603:             try {
604:                 SecurityUser user = getCurrentUser();
605:                 log.error("[{}][{}] Error", user.getTenantId(), user.getId(), exception);
606:             } catch (Exception e) {
607:                 log.error("Error", exception);
608:             }
609:         }
610: 
611:         Throwable cause = exception.getCause();
612:         if (exception instanceof ExecutionException) {
613:             exception = cause;
614:         }
615:         if (exception instanceof SconnectException) {
616:             return (SconnectException) exception;
617:         } else if (exception instanceof HttpMessageNotReadableException || cause instanceof HttpMessageNotReadableException) {
618:             return new SconnectException("Invalid request body", SconnectErrorCode.BAD_REQUEST_PARAMS);
619:         } else if (exception instanceof EntitiesLimitExceededException) {
620:             return new SconnectException(exception, SconnectErrorCode.ENTITIES_LIMIT_EXCEEDED);
621:         } else if (exception instanceof IllegalArgumentException || exception instanceof IncorrectParameterException
622:                    || exception instanceof DataValidationException || cause instanceof IncorrectParameterException) {
623:             return new SconnectException(exception.getMessage(), SconnectErrorCode.BAD_REQUEST_PARAMS);
624:         } else if (exception instanceof MessagingException) {
625:             return new SconnectException("Unable to send mail", SconnectErrorCode.GENERAL);
626:         } else if (exception instanceof AsyncRequestTimeoutException) {
627:             return new SconnectException("Request timeout", SconnectErrorCode.GENERAL);
628:         } else if (exception instanceof DataAccessException) {
629:             return new SconnectException(exception, SconnectErrorCode.DATABASE);
630:         } else if (exception instanceof EntityVersionMismatchException) {
631:             return new SconnectException(exception.getMessage(), exception, SconnectErrorCode.VERSION_CONFLICT);
632:         } else if (exception instanceof MethodArgumentTypeMismatchException) {
633:             return new SconnectException(exception.getMessage(), exception, SconnectErrorCode.BAD_REQUEST_PARAMS);
634:         }
635:         return new SconnectException(exception.getMessage(), exception, SconnectErrorCode.GENERAL);
636:     }
637: 
638:     /**
639:      * Handles validation error for controller method arguments annotated with @{@link jakarta.validation.Valid}
640:      * */
641:     @ExceptionHandler(MethodArgumentNotValidException.class)
642:     public void handleValidationError(MethodArgumentNotValidException validationError, HttpServletResponse response) {
643:         List<ConstraintViolation<Object>> constraintsViolations = validationError.getFieldErrors().stream()
644:                 .map(fieldError -> {
645:                     try {
646:                         return (ConstraintViolation<Object>) fieldError.unwrap(ConstraintViolation.class);
647:                     } catch (Exception e) {
648:                         log.warn("FieldError source is not of type ConstraintViolation");
649:                         return null; // should not happen
650:                     }
651:                 })
652:                 .filter(Objects::nonNull)
653:                 .collect(Collectors.toList());
654:         String errorMessage = "Validation error: " + ConstraintValidator.getErrorMessage(constraintsViolations);
655:         SconnectException sconnectException = new SconnectException(errorMessage, SconnectErrorCode.BAD_REQUEST_PARAMS);
656:         handleControllerException(sconnectException, response);
657:     }
658: 
659:     <T> T checkNotNull(T reference) throws SconnectException {
660:         return checkNotNull(reference, "Requested item wasn't found!");
661:     }
662: 
663:     <T> T checkNotNull(T reference, String notFoundMessage) throws SconnectException {
664:         if (reference == null) {
665:             throw new SconnectException(notFoundMessage, SconnectErrorCode.ITEM_NOT_FOUND);
666:         }
667:         return reference;
668:     }
669: 
670:     <T> T checkNotNull(Optional<T> reference) throws SconnectException {
671:         return checkNotNull(reference, "Requested item wasn't found!");
672:     }
673: 
674:     <T> T checkNotNull(Optional<T> reference, String notFoundMessage) throws SconnectException {
675:         if (reference.isPresent()) {
676:             return reference.get();
677:         } else {
678:             throw new SconnectException(notFoundMessage, SconnectErrorCode.ITEM_NOT_FOUND);
679:         }
680:     }
681: 
682:     static void checkParameter(String name, String param) throws SconnectException {
683:         if (StringUtils.isBlank(param)) {
684:             throw new SconnectException("Parameter '" + name + "' can't be empty!", SconnectErrorCode.BAD_REQUEST_PARAMS);
685:         }
686:     }
687: 
688:     void checkArrayParameter(String name, String[] params) throws SconnectException {
689:         if (params == null || params.length == 0) {
690:             throw new SconnectException("Parameter '" + name + "' can't be empty!", SconnectErrorCode.BAD_REQUEST_PARAMS);
691:         } else {
692:             for (String param : params) {
693:                 checkParameter(name, param);
694:             }
695:         }
696:     }
697: 
698:     protected <T> T checkEnumParameter(String name, String param, Function<String, T> valueOf) throws SconnectException {
699:         try {
700:             return valueOf.apply(param.toUpperCase());
701:         } catch (IllegalArgumentException e) {
702:             throw new SconnectException(name + " \"" + param + "\" is not supported!", SconnectErrorCode.BAD_REQUEST_PARAMS);
703:         }
704:     }
705: 
706:     RoleType checkStrRoleType(String name, String strGroupType) throws SconnectException {
707:         checkParameter(name, strGroupType);
708:         RoleType groupType;
709:         try {
710:             groupType = RoleType.valueOf(strGroupType);
711:         } catch (IllegalArgumentException e) {
712:             throw new SconnectException("Unsupported role type '" + strGroupType + "'! Only 'GENERIC' or 'GROUP' types are allowed.", SconnectErrorCode.BAD_REQUEST_PARAMS);
713:         }
714:         return groupType;
715:     }
716: 
717:     EntityType checkStrEntityGroupType(String name, String strGroupType) throws SconnectException {
718:         checkParameter(name, strGroupType);
719:         EntityType groupType;
720:         try {
721:             groupType = EntityType.valueOf(strGroupType);
722:         } catch (IllegalArgumentException e) {
723:             throw new SconnectException("Unsupported entityGroup type '" + strGroupType + "'! Only 'CUSTOMER', 'ASSET', 'DEVICE', 'USER', 'ENTITY_VIEW', 'DASHBOARD', 'EDGE' or 'AGENT' types are allowed.", SconnectErrorCode.BAD_REQUEST_PARAMS);
724:         }
725:         return checkEntityGroupType(groupType);
726:     }
727: 
728:     void checkEntityGroupType(EntityType expected, EntityType actual) throws SconnectException {
729:         if (expected == null) {
730:             throw new RuntimeException("Expected Entitytype is not specified!");
731:         }
732:         if (actual == null) {
733:             throw new SconnectException("EntityGroup type is required!", SconnectErrorCode.BAD_REQUEST_PARAMS);
734:         }
735:         if (!expected.equals(actual)) {
736:             throw new SconnectException("Expected entity group with type '" + expected + "' but received '" + actual + "'!", SconnectErrorCode.BAD_REQUEST_PARAMS);
737:         }
738:     }
739: 
740: 
741:     EntityType checkEntityGroupType(EntityType groupType) throws SconnectException {
742:         if (groupType == null) {
743:             throw new SconnectException("EntityGroup type is required!", SconnectErrorCode.BAD_REQUEST_PARAMS);
744:         }
745:         if (groupType != EntityType.CUSTOMER && groupType != EntityType.ASSET
746:             && groupType != EntityType.DEVICE && groupType != EntityType.USER
747:             && groupType != EntityType.ENTITY_VIEW && groupType != EntityType.EDGE
748:             && groupType != EntityType.DASHBOARD
749:             && groupType != EntityType.AGENT) {
750:             throw new SconnectException("Unsupported entityGroup type '" + groupType + "'! Only 'CUSTOMER', 'ASSET', 'DEVICE', 'USER', 'ENTITY_VIEW', 'DASHBOARD', 'EDGE' or 'AGENT' types are allowed.", SconnectErrorCode.BAD_REQUEST_PARAMS);
751:         }
752:         return groupType;
753:     }
754: 
755:     EntityType checkSharableEntityGroupType(EntityType groupType) throws SconnectException {
756:         if (groupType == null) {
757:             throw new SconnectException("EntityGroup type is required!", SconnectErrorCode.BAD_REQUEST_PARAMS);
758:         }
759:         if (!Arrays.stream(EntityGroup.sharableGroupTypes).anyMatch(type -> type.equals(groupType))) {
760:             throw new SconnectException("Invalid entityGroup type '" + groupType + "'! Only entity groups of types 'CUSTOMER', 'ASSET', 'DEVICE', 'ENTITY_VIEW' or 'DASHBOARD' can be shared.", SconnectErrorCode.BAD_REQUEST_PARAMS);
761:         }
762:         return groupType;
763:     }
764: 
765:     UUID toUUID(String id) throws SconnectException {
766:         try {
767:             return UUID.fromString(id);
768:         } catch (IllegalArgumentException e) {
769:             throw handleException(e, false);
770:         }
771:     }
772: 
773:     PageLink createPageLink(int pageSize, int page, String textSearch, String sortProperty, String sortOrder) throws SconnectException {
774:         if (StringUtils.isNotEmpty(sortProperty)) {
775:             if (!Validator.isValidProperty(sortProperty)) {
776:                 throw new IllegalArgumentException("Invalid sort property");
777:             }
778:             SortOrder.Direction direction = SortOrder.Direction.ASC;
779:             if (StringUtils.isNotEmpty(sortOrder)) {
780:                 try {
781:                     direction = SortOrder.Direction.valueOf(sortOrder.toUpperCase());
782:                 } catch (IllegalArgumentException e) {
783:                     throw new SconnectException("Unsupported sort order '" + sortOrder + "'! Only 'ASC' or 'DESC' types are allowed.", SconnectErrorCode.BAD_REQUEST_PARAMS);
784:                 }
785:             }
786:             SortOrder sort = new SortOrder(sortProperty, direction);
787:             return new PageLink(pageSize, page, textSearch, sort);
788:         } else {
789:             return new PageLink(pageSize, page, textSearch);
790:         }
791:     }
792: 
793:     TimePageLink createTimePageLink(int pageSize, int page, String textSearch,
794:                                     String sortProperty, String sortOrder, Long startTime, Long endTime) throws SconnectException {
795:         PageLink pageLink = this.createPageLink(pageSize, page, textSearch, sortProperty, sortOrder);
796:         return new TimePageLink(pageLink, startTime, endTime);
797:     }
798: 
799:     protected SecurityUser getCurrentUser() throws SconnectException {
800:         Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
801:         if (authentication != null && authentication.getPrincipal() instanceof SecurityUser) {
802:             return (SecurityUser) authentication.getPrincipal();
803:         } else {
804:             throw new SconnectException("You aren't authorized to perform this operation!", SconnectErrorCode.AUTHENTICATION);
805:         }
806:     }
807: 
808:     Tenant checkTenantId(TenantId tenantId, Operation operation) throws SconnectException {
809:         return checkEntityId(tenantId, (t, i) -> tenantService.findTenantById(tenantId), operation);
810:     }
811: 
812:     TenantInfo checkTenantInfoId(TenantId tenantId, Operation operation) throws SconnectException {
813:         return checkEntityId(tenantId, (t, i) -> tenantService.findTenantInfoById(tenantId), operation);
814:     }
815: 
816:     TenantProfile checkTenantProfileId(TenantProfileId tenantProfileId, Operation operation) throws SconnectException {
817:         try {
818:             validateId(tenantProfileId, id -> "Incorrect tenantProfileId " + id);
819:             TenantProfile tenantProfile = tenantProfileService.findTenantProfileById(getTenantId(), tenantProfileId);
820:             checkNotNull(tenantProfile, "Tenant profile with id [" + tenantProfileId + "] is not found");
821:             accessControlService.checkPermission(getCurrentUser(), Resource.TENANT_PROFILE, operation);
822:             return tenantProfile;
823:         } catch (Exception e) {
824:             throw handleException(e, false);
825:         }
826:     }
827: 
828:     protected TenantId getTenantId() throws SconnectException {
829:         return getCurrentUser().getTenantId();
830:     }
831: 
832:     Customer checkCustomerId(CustomerId customerId, Operation operation) throws SconnectException {
833:         return checkEntityId(customerId, customerService::findCustomerById, operation);
834:     }
835: 
836:     CustomerInfo checkCustomerInfoId(CustomerId customerId, Operation operation) throws SconnectException {
837:         return checkEntityId(customerId, customerService::findCustomerInfoById, operation);
838:     }
839: 
840:     CustomMenu checkCustomMenuId(CustomMenuId customMenuId, Operation operation) throws SconnectException {
841:         SecurityUser currentUser = getCurrentUser();
842:         CustomMenu customMenu = customMenuService.findCustomMenuById(currentUser.getTenantId(), customMenuId);
843:         checkNotNull(customMenu, "Custom menu not found");
844:         accessControlService.checkCustomMenuPermission(currentUser, operation, customMenu);
845:         return customMenu;
846:     }
847: 
848:     CustomMenuInfo checkCustomMenuInfoId(CustomMenuId customMenuId, Operation operation) throws SconnectException {
849:         SecurityUser currentUser = getCurrentUser();
850:         CustomMenuInfo customMenuInfo = customMenuService.findCustomMenuInfoById(currentUser.getTenantId(), customMenuId);
851:         checkNotNull(customMenuInfo, "Custom menu not found");
852:         accessControlService.checkCustomMenuPermission(currentUser, operation, customMenuInfo);
853:         return customMenuInfo;
854:     }
855: 
856:     User checkUserId(UserId userId, Operation operation) throws SconnectException {
857:         try {
858:             validateId(userId, id -> "Incorrect userId " + id);
859:             User user = userService.findUserById(getCurrentUser().getTenantId(), userId);
860:             checkNotNull(user, "User with id [" + userId + "] is not found");
861:             if (operation != Operation.READ || !getCurrentUser().getId().equals(userId)) {
862:                 accessControlService.checkPermission(getCurrentUser(), Resource.USER, operation, userId, user);
863:             }
864:             return user;
865:         } catch (Exception e) {
866:             throw handleException(e, false);
867:         }
868:     }
869: 
870:     UserInfo checkUserInfoId(UserId userId, Operation operation) throws SconnectException {
871:         try {
872:             validateId(userId, id -> "Incorrect userId " + id);
873:             UserInfo user = userService.findUserInfoById(getCurrentUser().getTenantId(), userId);
874:             checkNotNull(user, "User with id [" + userId + "] is not found");
875:             if (operation != Operation.READ || !getCurrentUser().getId().equals(userId)) {
876:                 accessControlService.checkPermission(getCurrentUser(), Resource.USER, operation, userId, user);
877:             }
878:             return user;
879:         } catch (Exception e) {
880:             throw handleException(e, false);
881:         }
882:     }
883: 
884:     protected UserId checkAssigneeId(String assigneeId) throws SconnectException {
885:         UserId assigneeUserId = null;
886:         if (assigneeId != null) {
887:             assigneeUserId = new UserId(UUID.fromString(assigneeId));
888:             checkUserId(assigneeUserId, Operation.READ);
889:         }
890:         return assigneeUserId;
891:     }
892: 
893:     protected <I extends EntityId, T extends GroupEntity<I>> T saveGroupEntity(T entity, String strEntityGroupId,
894:                                                                                ScBiFunction<T, EntityGroup, T> saveEntityFunction) throws SconnectException {
895:         return saveGroupEntity(entity, strEntityGroupId, null,
896:                 (t, entityGroups) -> saveEntityFunction.apply(t, entityGroups != null && !entityGroups.isEmpty() ? entityGroups.get(0) : null));
897:     }
898: 
899:     protected <I extends EntityId, T extends GroupEntity<I>> T saveGroupEntity(T entity, String strEntityGroupId, String[] strEntityGroupIds,
900:                                                                                ScBiFunction<T, List<EntityGroup>, T> saveEntityFunction) throws SconnectException {
901:         try {
902:             entity.setTenantId(getCurrentUser().getTenantId());
903: 
904:             List<EntityGroupId> entityGroupIds = new ArrayList<>();
905:             List<EntityGroup> entityGroups = new ArrayList<>();
906:             String[] groupIds = null;
907:             if (!StringUtils.isEmpty(strEntityGroupId)) {
908:                 groupIds = new String[]{strEntityGroupId};
909:             } else if (strEntityGroupIds != null && strEntityGroupIds.length > 0) {
910:                 groupIds = strEntityGroupIds;
911:             }
912:             if (groupIds != null) {
913:                 for (String id : groupIds) {
914:                     EntityGroupId entityGroupId = new EntityGroupId(toUUID(id));
915:                     EntityGroup entityGroup = checkEntityGroupId(entityGroupId, Operation.READ);
916:                     entityGroupIds.add(entityGroupId);
917:                     entityGroups.add(entityGroup);
918:                 }
919:             }
920:             if (entity.getId() == null && (entity.getCustomerId() == null || entity.getCustomerId().isNullUid())) {
921:                 if (!entityGroups.isEmpty() && entityGroups.get(0).getOwnerId().getEntityType() == EntityType.CUSTOMER) {
922:                     entity.setOwnerId(new CustomerId(entityGroups.get(0).getOwnerId().getId()));
923:                 } else if (getCurrentUser().getAuthority() == Authority.CUSTOMER_USER) {
924:                     entity.setOwnerId(getCurrentUser().getCustomerId());
925:                 }
926:             }
927: 
928:             checkEntityWithGroupIds(entity.getId(), entity, Resource.resourceFromEntityType(entity.getEntityType()), entityGroupIds);
929: 
930:             if (entity.getId() != null) {
931:                 EntityId oldOwner = ownersCacheService.getOwner(entity.getTenantId(), entity.getId());
932:                 if (!entity.getOwnerId().equals(oldOwner)) {
933:                     throw new DataValidationException("Entity owner can`t be changed. Please use owner api to change owner");
934:                 }
935:             }
936: 
937:             return saveEntityFunction.apply(entity, entityGroups);
938:         } catch (Exception e) {
939:             logEntityActionService.logEntityAction(getTenantId(), emptyId(entity.getEntityType()), entity,
940:                     entity.getId() == null ? ActionType.ADDED : ActionType.UPDATED, getCurrentUser(), e);
941:             throw handleException(e);
942:         }
943:     }
944: 
945:     protected void checkUserOwnerPermission(SecurityUser currentUser, UserId userId) throws SconnectException {
946:         if (!ownersCacheService.getOwners(currentUser.getTenantId(), userId, null).contains(currentUser.getOwnerId())) {
947:             throw new SconnectException("You aren't authorized to perform this operation for the chosen user!", SconnectErrorCode.PERMISSION_DENIED);
948:         }
949:     }
950: 
951:     protected <I extends EntityId, T extends TenantEntity> void checkEntityWithGroupIds(I entityId, T entity, Resource resource, List<EntityGroupId> entityGroupIds) throws SconnectException {
952:         if (entityGroupIds != null && !entityGroupIds.isEmpty()) {
953:             for (EntityGroupId entityGroupId : entityGroupIds) {
954:                 checkEntity(entityId, entity, resource, entityGroupId);
955:             }
956:         } else {
957:             checkEntity(entityId, entity, resource);
958:         }
959:     }
960: 
961:     protected <I extends EntityId, T extends TenantEntity> void checkEntity(I entityId, T entity, Resource resource, EntityGroupId entityGroupId) throws SconnectException {
962:         if (entityId == null) {
963:             if (entityGroupId == null) {
964:                 accessControlService
965:                         .checkPermission(getCurrentUser(), resource, Operation.CREATE, null, entity);
966:             } else {
967:                 accessControlService
968:                         .checkPermission(getCurrentUser(), resource, Operation.CREATE, null, entity, entityGroupId);
969:             }
970:         } else {
971:             checkEntityId(entityId, Operation.WRITE);
972:         }
973:     }
974: 
975:     protected <I extends EntityId, T extends TenantEntity> void checkEntity(I entityId, T entity, Resource resource) throws SconnectException {
976:         checkEntity(entityId, entity, resource, null);
977:     }
978: 
979:     protected HasId<? extends EntityId> checkEntityId(EntityId entityId, Operation operation) throws SconnectException {
980:         try {
981:             if (entityId == null) {
982:                 throw new SconnectException("Parameter entityId can't be empty!", SconnectErrorCode.BAD_REQUEST_PARAMS);
983:             }
984:             validateId(entityId.getId(), id -> "Incorrect entityId " + id);
985:             return switch (entityId.getEntityType()) {
986:                 case ALARM -> checkAlarmId(new AlarmId(entityId.getId()), operation);
987:                 case DEVICE -> checkDeviceId(new DeviceId(entityId.getId()), operation);
988:                 case DEVICE_PROFILE -> checkDeviceProfileId(new DeviceProfileId(entityId.getId()), operation);
989:                 case CUSTOMER -> checkCustomerId(new CustomerId(entityId.getId()), operation);
990:                 case TENANT -> checkTenantId(TenantId.fromUUID(entityId.getId()), operation);
991:                 case TENANT_PROFILE -> checkTenantProfileId(new TenantProfileId(entityId.getId()), operation);
992:                 case RULE_CHAIN -> checkRuleChain(new RuleChainId(entityId.getId()), operation);
993:                 case RULE_NODE -> checkRuleNode(new RuleNodeId(entityId.getId()), operation);
994:                 case ASSET -> checkAssetId(new AssetId(entityId.getId()), operation);
995:                 case ASSET_PROFILE -> checkAssetProfileId(new AssetProfileId(entityId.getId()), operation);
996:                 case INTEGRATION -> checkIntegrationId(new IntegrationId(entityId.getId()), operation);
997:                 case CONVERTER -> checkConverterId(new ConverterId(entityId.getId()), operation);
998:                 case DASHBOARD -> checkDashboardId(new DashboardId(entityId.getId()), operation);
999:                 case USER -> checkUserId(new UserId(entityId.getId()), operation);
1000:                 case ENTITY_GROUP -> checkEntityGroupId(new EntityGroupId(entityId.getId()), operation);
1001:                 case SCHEDULER_EVENT -> checkSchedulerEventInfoId(new SchedulerEventId(entityId.getId()), operation);
1002:                 case BLOB_ENTITY -> checkBlobEntityInfoId(new BlobEntityId(entityId.getId()), operation);
1003:                 case ENTITY_VIEW -> checkEntityViewId(new EntityViewId(entityId.getId()), operation);
1004:                 case EDGE -> checkEdgeId(new EdgeId(entityId.getId()), operation);
1005:                 case ROLE -> checkRoleId(new RoleId(entityId.getId()), operation);
1006:                 case WIDGETS_BUNDLE -> checkWidgetsBundleId(new WidgetsBundleId(entityId.getId()), operation);
1007:                 case WIDGET_TYPE -> checkWidgetTypeId(new WidgetTypeId(entityId.getId()), operation);
1008:                 case GROUP_PERMISSION -> checkGroupPermissionId(new GroupPermissionId(entityId.getId()), operation);
1009:                 case SC_RESOURCE -> checkResourceInfoId(new ScResourceId(entityId.getId()), operation);
1010:                 case OTA_PACKAGE -> checkOtaPackageId(new OtaPackageId(entityId.getId()), operation);
1011:                 case QUEUE -> checkQueueId(new QueueId(entityId.getId()), operation);
1012:                 case OAUTH2_CLIENT -> checkOauth2ClientId(new OAuth2ClientId(entityId.getId()), operation);
1013:                 case DOMAIN -> checkDomainId(new DomainId(entityId.getId()), operation);
1014:                 case MOBILE_APP -> checkMobileAppId(new MobileAppId(entityId.getId()), operation);
1015:                 case MOBILE_APP_BUNDLE -> checkMobileAppBundleId(new MobileAppBundleId(entityId.getId()), operation);
1016:                 case CALCULATED_FIELD -> checkCalculatedFieldId(new CalculatedFieldId(entityId.getId()), operation);
1017:                 case SECRET -> checkSecretId(new SecretId(entityId.getId()), operation);
1018:                 case REPORT_TEMPLATE -> checkReportTemplateInfoId(new ReportTemplateId(entityId.getId()), operation);
1019:                 case AI_MODEL -> checkAiModelId(new AiModelId(entityId.getId()), operation);
1020:                 case API_KEY -> checkApiKeyId(new ApiKeyId(entityId.getId()), operation);
1021:                 case AGENT -> checkAgentId(new AgentId(entityId.getId()), operation);
1022:                 case AGENT_APPLICATION -> checkAgentAppId(new AgentApplicationId(entityId.getId()), operation);
1023:                 case AGENT_APP_UNIT -> checkAgentAppUnitId(new AgentAppUnitId(entityId.getId()), operation);
1024:                 case AGENT_APP_EVENT -> checkAgentAppEventId(new AgentAppEventId(entityId.getId()), operation);
1025:                 case AGENT_BULK_ACTION -> checkAgentBulkActionId(new AgentBulkActionId(entityId.getId()), operation);
1026:                 case AGENT_APP_PROFILE -> checkAgentAppProfileId(new AgentAppProfileId(entityId.getId()), operation);
1027:                 case AGENT_PROFILE -> checkAgentProfileId(new AgentProfileId(entityId.getId()), operation);
1028:                 default -> (HasId<? extends EntityId>) checkEntityId(entityId, entitiesService::findEntityByTenantIdAndId, operation);
1029:             };
1030:         } catch (Exception e) {
1031:             throw handleException(e, false);
1032:         }
1033:     }
1034: 
1035:     protected <E extends HasId<I> & TenantEntity, I extends EntityId> E checkEntityId(I entityId, ThrowingBiFunction<TenantId, I, E> findingFunction, Operation operation) throws SconnectException {
1036:         try {
1037:             validateId((UUIDBased) entityId, id -> "Invalid entity id");
1038:             SecurityUser user = getCurrentUser();
1039:             E entity = findingFunction.apply(user.getTenantId(), entityId);
1040:             checkNotNull(entity, entityId.getEntityType().getNormalName() + " with id [" + entityId + "] is not found");
1041:             return checkEntity(user, entity, operation);
1042:         } catch (Exception e) {
1043:             throw handleException(e, false);
1044:         }
1045:     }
1046: 
1047:     protected <E extends HasId<I> & TenantEntity, I extends EntityId> E checkEntityId(I entityId, ThrowingBiFunction<TenantId, I, E> findingFunction, Operation first, Operation... rest) throws SconnectException {
1048:         E entity = checkEntityId(entityId, findingFunction, first);
1049:         if (rest.length > 0) {
1050:             SecurityUser user = getCurrentUser();
1051:             for (Operation operation : rest) {
1052:                 checkEntity(user, entity, operation);
1053:             }
1054:         }
1055:         return entity;
1056:     }
1057: 
1058:     protected <E extends HasId<I> & TenantEntity, I extends EntityId> E checkEntity(SecurityUser user, E entity, Operation operation) throws SconnectException {
1059:         checkNotNull(entity, "Entity not found");
1060:         accessControlService.checkPermission(user, Resource.resourceFromEntityType(entity.getId().getEntityType()), operation, entity.getId(), entity);
1061:         return entity;
1062:     }
1063: 
1064:     protected void checkReferencedEntities(CalculatedFieldConfiguration calculatedFieldConfig) throws SconnectException {

(Output capped. Showing lines 1-1064. Use offset=1065 to continue.)
</content>
```

### 实际结果 · `read` · `call_01_uTczPOv1AhZk6xYbufUu9304`

```text
<path>/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab/app/deliverable/core/src/application/src/main/java/com/sconnect/server/exception/SconnectErrorResponseHandler.java</path>
<type>file</type>
<content>
1: // SPDX-FileCopyrightText: Copyright The ThingsBoard Authors
2: // SPDX-FileCopyrightText: Modifications Copyright ThingsBoard, Inc.
3: // SPDX-License-Identifier: Apache-2.0 AND BUSL-1.1
4: package com.sconnect.server.exception;
5: 
6: import com.fasterxml.jackson.databind.JsonNode;
7: import jakarta.persistence.PersistenceException;
8: import jakarta.servlet.RequestDispatcher;
9: import jakarta.servlet.ServletException;
10: import jakarta.servlet.http.HttpServletRequest;
11: import jakarta.servlet.http.HttpServletResponse;
12: import lombok.extern.slf4j.Slf4j;
13: import org.apache.commons.lang3.exception.ExceptionUtils;
14: import org.hibernate.exception.ConstraintViolationException;
15: import org.springframework.boot.web.servlet.error.ErrorController;
16: import org.springframework.dao.DataAccessException;
17: import org.springframework.http.HttpHeaders;
18: import org.springframework.http.HttpStatus;
19: import org.springframework.http.HttpStatusCode;
20: import org.springframework.http.MediaType;
21: import org.springframework.http.ResponseEntity;
22: import org.springframework.lang.Nullable;
23: import org.springframework.security.access.AccessDeniedException;
24: import org.springframework.security.authentication.BadCredentialsException;
25: import org.springframework.security.authentication.CredentialsExpiredException;
26: import org.springframework.security.authentication.DisabledException;
27: import org.springframework.security.authentication.LockedException;
28: import org.springframework.security.core.AuthenticationException;
29: import org.springframework.security.core.userdetails.UsernameNotFoundException;
30: import org.springframework.security.web.access.AccessDeniedHandler;
31: import org.springframework.stereotype.Controller;
32: import org.springframework.http.converter.HttpMessageNotReadableException;
33: import org.springframework.web.bind.annotation.ExceptionHandler;
34: import org.springframework.web.bind.annotation.RequestMapping;
35: import org.springframework.web.bind.annotation.RestControllerAdvice;
36: import org.springframework.web.client.HttpClientErrorException;
37: import org.springframework.web.context.request.WebRequest;
38: import org.springframework.web.servlet.mvc.method.annotation.ResponseEntityExceptionHandler;
39: import org.springframework.web.util.WebUtils;
40: import com.sconnect.common.util.JacksonUtil;
41: import com.sconnect.server.common.data.EntityType;
42: import com.sconnect.server.common.data.exception.SconnectErrorCode;
43: import com.sconnect.server.common.data.exception.SconnectException;
44: import com.sconnect.server.common.msg.tools.MaxPayloadSizeExceededException;
45: import com.sconnect.server.common.msg.tools.ScRateLimitsException;
46: import com.sconnect.server.dao.DaoUtil;
47: import com.sconnect.server.service.security.exception.AuthMethodNotSupportedException;
48: import com.sconnect.server.service.security.exception.JwtExpiredTokenException;
49: import com.sconnect.server.service.security.exception.UserPasswordExpiredException;
50: import com.sconnect.server.service.security.exception.UserPasswordNotValidException;
51: 
52: import java.io.IOException;
53: import java.util.HashMap;
54: import java.util.Map;
55: import java.util.Optional;
56: 
57: @Slf4j
58: @Controller
59: @RestControllerAdvice
60: public class SconnectErrorResponseHandler extends ResponseEntityExceptionHandler implements AccessDeniedHandler, ErrorController {
61: 
62:     private static final Map<HttpStatus, SconnectErrorCode> statusToErrorCodeMap = new HashMap<>();
63: 
64:     static {
65:         statusToErrorCodeMap.put(HttpStatus.BAD_REQUEST, SconnectErrorCode.BAD_REQUEST_PARAMS);
66:         statusToErrorCodeMap.put(HttpStatus.UNAUTHORIZED, SconnectErrorCode.AUTHENTICATION);
67:         statusToErrorCodeMap.put(HttpStatus.FORBIDDEN, SconnectErrorCode.PERMISSION_DENIED);
68:         statusToErrorCodeMap.put(HttpStatus.NOT_FOUND, SconnectErrorCode.ITEM_NOT_FOUND);
69:         statusToErrorCodeMap.put(HttpStatus.METHOD_NOT_ALLOWED, SconnectErrorCode.BAD_REQUEST_PARAMS);
70:         statusToErrorCodeMap.put(HttpStatus.NOT_ACCEPTABLE, SconnectErrorCode.BAD_REQUEST_PARAMS);
71:         statusToErrorCodeMap.put(HttpStatus.UNSUPPORTED_MEDIA_TYPE, SconnectErrorCode.BAD_REQUEST_PARAMS);
72:         statusToErrorCodeMap.put(HttpStatus.TOO_MANY_REQUESTS, SconnectErrorCode.TOO_MANY_REQUESTS);
73:         statusToErrorCodeMap.put(HttpStatus.INTERNAL_SERVER_ERROR, SconnectErrorCode.GENERAL);
74:         statusToErrorCodeMap.put(HttpStatus.SERVICE_UNAVAILABLE, SconnectErrorCode.GENERAL);
75:     }
76: 
77:     private static final Map<SconnectErrorCode, HttpStatus> errorCodeToStatusMap = new HashMap<>();
78: 
79:     static {
80:         errorCodeToStatusMap.put(SconnectErrorCode.GENERAL, HttpStatus.INTERNAL_SERVER_ERROR);
81:         errorCodeToStatusMap.put(SconnectErrorCode.AUTHENTICATION, HttpStatus.UNAUTHORIZED);
82:         errorCodeToStatusMap.put(SconnectErrorCode.JWT_TOKEN_EXPIRED, HttpStatus.UNAUTHORIZED);
83:         errorCodeToStatusMap.put(SconnectErrorCode.CREDENTIALS_EXPIRED, HttpStatus.UNAUTHORIZED);
84:         errorCodeToStatusMap.put(SconnectErrorCode.PERMISSION_DENIED, HttpStatus.FORBIDDEN);
85:         errorCodeToStatusMap.put(SconnectErrorCode.INVALID_ARGUMENTS, HttpStatus.BAD_REQUEST);
86:         errorCodeToStatusMap.put(SconnectErrorCode.BAD_REQUEST_PARAMS, HttpStatus.BAD_REQUEST);
87:         errorCodeToStatusMap.put(SconnectErrorCode.ITEM_NOT_FOUND, HttpStatus.NOT_FOUND);
88:         errorCodeToStatusMap.put(SconnectErrorCode.TOO_MANY_REQUESTS, HttpStatus.TOO_MANY_REQUESTS);
89:         errorCodeToStatusMap.put(SconnectErrorCode.TOO_MANY_UPDATES, HttpStatus.TOO_MANY_REQUESTS);
90:         errorCodeToStatusMap.put(SconnectErrorCode.SUBSCRIPTION_VIOLATION, HttpStatus.FORBIDDEN);
91:         errorCodeToStatusMap.put(SconnectErrorCode.ENTITIES_LIMIT_EXCEEDED, HttpStatus.FORBIDDEN);
92:         errorCodeToStatusMap.put(SconnectErrorCode.VERSION_CONFLICT, HttpStatus.CONFLICT);
93:         errorCodeToStatusMap.put(SconnectErrorCode.SETUP_INCOMPLETE, HttpStatus.LOCKED);
94:     }
95: 
96:     private static SconnectErrorCode statusToErrorCode(HttpStatus status) {
97:         return statusToErrorCodeMap.getOrDefault(status, SconnectErrorCode.GENERAL);
98:     }
99: 
100:     private static HttpStatus errorCodeToStatus(SconnectErrorCode errorCode) {
101:         return errorCodeToStatusMap.getOrDefault(errorCode, HttpStatus.INTERNAL_SERVER_ERROR);
102:     }
103: 
104:     @RequestMapping("/error")
105:     public ResponseEntity<Object> handleError(HttpServletRequest request) {
106:         HttpStatus httpStatus = Optional.ofNullable(request.getAttribute(RequestDispatcher.ERROR_STATUS_CODE))
107:                 .map(status -> HttpStatus.resolve(Integer.parseInt(status.toString())))
108:                 .orElse(HttpStatus.INTERNAL_SERVER_ERROR);
109:         String errorMessage = Optional.ofNullable(request.getAttribute(RequestDispatcher.ERROR_EXCEPTION))
110:                 .map(e -> (ExceptionUtils.getMessage((Throwable) e)))
111:                 .orElse(httpStatus.getReasonPhrase());
112:         return new ResponseEntity<>(SconnectErrorResponse.of(errorMessage, statusToErrorCode(httpStatus), httpStatus), httpStatus);
113:     }
114: 
115:     @Override
116:     @ExceptionHandler(AccessDeniedException.class)
117:     public void handle(HttpServletRequest request, HttpServletResponse response,
118:                        AccessDeniedException accessDeniedException) throws IOException,
119:             ServletException {
120:         if (!response.isCommitted()) {
121:             response.setContentType(MediaType.APPLICATION_JSON_VALUE);
122:             response.setStatus(HttpStatus.FORBIDDEN.value());
123:             JacksonUtil.writeValue(response.getWriter(),
124:                     SconnectErrorResponse.of("You don't have permission to perform this operation!",
125:                             SconnectErrorCode.PERMISSION_DENIED, HttpStatus.FORBIDDEN));
126:         }
127:     }
128: 
129:     @ExceptionHandler(Exception.class)
130:     public void handle(Exception exception, HttpServletResponse response) {
131:         log.debug("Processing exception {}", exception.getMessage(), exception);
132:         if (!response.isCommitted()) {
133:             try {
134:                 response.setContentType(MediaType.APPLICATION_JSON_VALUE);
135: 
136:                 if (exception instanceof HttpMessageNotReadableException) {
137:                     // Message conversion runs before controller authorization/business checks. Do not expose Jackson
138:                     // class names or parser locations and do not misclassify the client's malformed body as a 500.
139:                     log.debug("Unreadable request body: {}", exception.getClass().getSimpleName());
140:                     response.setStatus(HttpStatus.BAD_REQUEST.value());
141:                     JacksonUtil.writeValue(response.getWriter(), SconnectErrorResponse.of("Invalid request body",
142:                             SconnectErrorCode.BAD_REQUEST_PARAMS, HttpStatus.BAD_REQUEST));
143:                 } else if (exception instanceof SconnectException sconnectException) {
144:                     if (sconnectException.getErrorCode() == SconnectErrorCode.DATABASE) {
145:                         handleDatabaseException(sconnectException.getCause(), response);
146:                     } else if (sconnectException.getErrorCode() == SconnectErrorCode.ENTITIES_LIMIT_EXCEEDED) {
147:                         if (sconnectException.getCause() instanceof EntitiesLimitExceededException entitiesLimitExceededException) {
148:                             handleEntitiesLimitExceededException(entitiesLimitExceededException, response);
149:                         } else {
150:                             handleEntitiesLimitExceededException(sconnectException, response);
151:                         }
152:                     } else {
153:                         handleSconnectException(sconnectException, response);
154:                     }
155:                 } else if (exception instanceof SystemSetupIncompleteException systemSetupIncompleteException) {
156:                     handleSystemSetupIncompleteException(systemSetupIncompleteException, response);
157:                 } else if (exception instanceof SconnectRuntimeException sconnectRuntimeException) {
158:                     handleSconnectRuntimeException(sconnectRuntimeException, response);
159:                 } else if (exception instanceof ScRateLimitsException rateLimitsException) {
160:                     handleRateLimitException(response, rateLimitsException);
161:                 } else if (exception instanceof AccessDeniedException) {
162:                     handleAccessDeniedException(response);
163:                 } else if (exception instanceof AuthenticationException authenticationException) {
164:                     handleAuthenticationException(authenticationException, response);
165:                 } else if (exception instanceof MaxPayloadSizeExceededException maxPayloadSizeExceededException) {
166:                     handleMaxPayloadSizeExceededException(response, maxPayloadSizeExceededException);
167:                 } else if (exception instanceof DataAccessException || exception instanceof PersistenceException) {
168:                     handleDatabaseException(exception, response);
169:                 } else {
170:                     response.setStatus(HttpStatus.INTERNAL_SERVER_ERROR.value());
171:                     JacksonUtil.writeValue(response.getWriter(), SconnectErrorResponse.of(exception.getMessage(),
172:                             SconnectErrorCode.GENERAL, HttpStatus.INTERNAL_SERVER_ERROR));
173:                 }
174:             } catch (IOException e) {
175:                 log.error("Can't handle exception", e);
176:             }
177:         }
178:     }
179: 
180:     @Override
181:     protected ResponseEntity<Object> handleExceptionInternal(
182:             Exception ex, @Nullable Object body,
183:             HttpHeaders headers, HttpStatusCode statusCode,
184:             WebRequest request) {
185:         if (HttpStatus.INTERNAL_SERVER_ERROR.equals(statusCode)) {
186:             request.setAttribute(WebUtils.ERROR_EXCEPTION_ATTRIBUTE, ex, WebRequest.SCOPE_REQUEST);
187:         }
188:         SconnectErrorCode errorCode = statusToErrorCode((HttpStatus) statusCode);
189:         return new ResponseEntity<>(SconnectErrorResponse.of(ex.getMessage(), errorCode, (HttpStatus) statusCode), headers, statusCode);
190:     }
191: 
192:     @Override
193:     protected ResponseEntity<Object> handleHttpMessageNotReadable(HttpMessageNotReadableException ex,
194:                                                                   HttpHeaders headers, HttpStatusCode status,
195:                                                                   WebRequest request) {
196:         log.debug("Unreadable request body: {}", ex.getClass().getSimpleName());
197:         return new ResponseEntity<>(SconnectErrorResponse.of("Invalid request body",
198:                 SconnectErrorCode.BAD_REQUEST_PARAMS, HttpStatus.BAD_REQUEST), headers, HttpStatus.BAD_REQUEST);
199:     }
200: 
201:     private void handleSconnectException(SconnectException sconnectException, HttpServletResponse response) throws IOException {
202:         SconnectErrorCode errorCode = sconnectException.getErrorCode();
203:         HttpStatus status = errorCodeToStatus(errorCode);
204:         response.setStatus(status.value());
205:         JacksonUtil.writeValue(response.getWriter(), SconnectErrorResponse.of(sconnectException.getMessage(), errorCode, status));
206:     }
207: 
208:     private void handleSconnectRuntimeException(SconnectRuntimeException sconnectRuntimeException, HttpServletResponse response) throws IOException {
209:         SconnectErrorCode errorCode = sconnectRuntimeException.getErrorCode();
210:         HttpStatus status = errorCodeToStatus(errorCode);
211:         response.setStatus(status.value());
212:         JacksonUtil.writeValue(response.getWriter(), SconnectErrorResponse.of(sconnectRuntimeException.getMessage(), errorCode, status));
213:     }
214: 
215:     private void handleSystemSetupIncompleteException(SystemSetupIncompleteException exception, HttpServletResponse response) throws IOException {
216:         writeResponse(SconnectSetupIncompleteResponse.of(exception.getMessage(), exception.getSetupState(),
217:                 errorCodeToStatus(SconnectErrorCode.SETUP_INCOMPLETE)), response);
218:     }
219: 
220:     private void handleRateLimitException(HttpServletResponse response, ScRateLimitsException exception) throws IOException {
221:         response.setStatus(HttpStatus.TOO_MANY_REQUESTS.value());
222:         String message = "Too many requests for current " + exception.getEntityType().name().toLowerCase() + "!";
223:         JacksonUtil.writeValue(response.getWriter(),
224:                 SconnectErrorResponse.of(message,
225:                         SconnectErrorCode.TOO_MANY_REQUESTS, HttpStatus.TOO_MANY_REQUESTS));
226:     }
227: 
228:     private void handleMaxPayloadSizeExceededException(HttpServletResponse response, MaxPayloadSizeExceededException exception) throws IOException {
229:         response.setStatus(HttpStatus.PAYLOAD_TOO_LARGE.value());
230:         JacksonUtil.writeValue(response.getWriter(),
231:                 SconnectErrorResponse.of(exception.getMessage(),
232:                         SconnectErrorCode.BAD_REQUEST_PARAMS, HttpStatus.PAYLOAD_TOO_LARGE));
233:     }
234: 
235:     private void handleDatabaseException(Throwable databaseException, HttpServletResponse response) throws IOException {
236:         SconnectErrorResponse errorResponse;
237:         ConstraintViolationException constraintViolationException = DaoUtil.extractConstraintViolation(databaseException);
238:         if (constraintViolationException != null) {
239:             log.debug("Constraint violation: {}", ExceptionUtils.getRootCauseMessage(databaseException));
240:             String constraintName = constraintViolationException.getConstraintName();
241:             String userMessage;
242:             if (constraintName != null && !constraintName.isEmpty()) {
243:                 userMessage = "Constraint violation: " + constraintName;
244:             } else {
245:                 userMessage = "Constraint violation";
246:             }
247:             errorResponse = SconnectErrorResponse.of(userMessage, SconnectErrorCode.BAD_REQUEST_PARAMS, HttpStatus.BAD_REQUEST);
248:         } else {
249:             log.warn("Database error: {} - {}", databaseException.getClass().getSimpleName(), ExceptionUtils.getRootCauseMessage(databaseException));
250:             errorResponse = SconnectErrorResponse.of("Database error", SconnectErrorCode.DATABASE, HttpStatus.INTERNAL_SERVER_ERROR);
251:         }
252:         writeResponse(errorResponse, response);
253:     }
254: 
255:     private void handleEntitiesLimitExceededException(SconnectException entitiesLimitExceededException, HttpServletResponse response) throws IOException {
256:         response.setStatus(HttpStatus.FORBIDDEN.value());
257:         JacksonUtil.writeValue(response.getWriter(),
258:                 JacksonUtil.fromBytes(((HttpClientErrorException) entitiesLimitExceededException.getCause()).getResponseBodyAsByteArray(), Object.class));
259:     }
260: 
261:     private void handleEntitiesLimitExceededException(EntitiesLimitExceededException entitiesLimitExceededException, HttpServletResponse response) throws IOException {
262:         EntityType entityType = entitiesLimitExceededException.getEntityType();
263:         Long limit = entitiesLimitExceededException.getLimit();
264:         response.setStatus(HttpStatus.FORBIDDEN.value());
265:         JacksonUtil.writeValue(response.getWriter(),
266:                 SconnectEntitiesLimitExceededResponse.of(entitiesLimitExceededException.getMessage(), entityType, limit));
267:     }
268: 
269:     private void handleAccessDeniedException(HttpServletResponse response) throws IOException {
270:         response.setStatus(HttpStatus.FORBIDDEN.value());
271:         JacksonUtil.writeValue(response.getWriter(),
272:                 SconnectErrorResponse.of("You don't have permission to perform this operation!",
273:                         SconnectErrorCode.PERMISSION_DENIED, HttpStatus.FORBIDDEN));
274: 
275:     }
276: 
277:     private void handleAuthenticationException(AuthenticationException authenticationException, HttpServletResponse response) throws IOException {
278:         response.setStatus(HttpStatus.UNAUTHORIZED.value());
279:         if (authenticationException instanceof BadCredentialsException || authenticationException instanceof UsernameNotFoundException) {
280:             JacksonUtil.writeValue(response.getWriter(), SconnectErrorResponse.of("Invalid username or password", SconnectErrorCode.AUTHENTICATION, HttpStatus.UNAUTHORIZED));
281:         } else if (authenticationException instanceof DisabledException) {
282:             JacksonUtil.writeValue(response.getWriter(), SconnectErrorResponse.of("User account is not active", SconnectErrorCode.AUTHENTICATION, HttpStatus.UNAUTHORIZED));
283:         } else if (authenticationException instanceof LockedException) {
284:             JacksonUtil.writeValue(response.getWriter(), SconnectErrorResponse.of("User account is locked due to security policy", SconnectErrorCode.AUTHENTICATION, HttpStatus.UNAUTHORIZED));
285:         } else if (authenticationException instanceof JwtExpiredTokenException) {
286:             JacksonUtil.writeValue(response.getWriter(), SconnectErrorResponse.of("Token has expired", SconnectErrorCode.JWT_TOKEN_EXPIRED, HttpStatus.UNAUTHORIZED));
287:         } else if (authenticationException instanceof AuthMethodNotSupportedException) {
288:             JacksonUtil.writeValue(response.getWriter(), SconnectErrorResponse.of(authenticationException.getMessage(), SconnectErrorCode.AUTHENTICATION, HttpStatus.UNAUTHORIZED));
289:         } else if (authenticationException instanceof UserPasswordExpiredException expiredException) {
290:             String resetToken = expiredException.getResetToken();
291:             JacksonUtil.writeValue(response.getWriter(), SconnectCredentialsExpiredResponse.of(expiredException.getMessage(), resetToken));
292:         } else if (authenticationException instanceof UserPasswordNotValidException expiredException) {
293:             JacksonUtil.writeValue(response.getWriter(), SconnectCredentialsViolationResponse.of(expiredException.getMessage()));
294:         } else if (authenticationException instanceof CredentialsExpiredException credentialsExpiredException) {
295:             JacksonUtil.writeValue(response.getWriter(), SconnectCredentialsViolationResponse.of(credentialsExpiredException.getMessage(), SconnectErrorCode.AUTHENTICATION, HttpStatus.UNAUTHORIZED));
296:         } else {
297:             JacksonUtil.writeValue(response.getWriter(), SconnectErrorResponse.of("Authentication failed", SconnectErrorCode.AUTHENTICATION, HttpStatus.UNAUTHORIZED));
298:         }
299:     }
300: 
301:     // TODO: refactor this class to use this method instead of boilerplate JacksonUtil.writeValue(response.getWriter(), ...
302:     private void writeResponse(SconnectErrorResponse errorResponse, HttpServletResponse response) throws IOException {
303:         response.setContentType(MediaType.APPLICATION_JSON_VALUE);
304:         response.setStatus(errorResponse.getStatus());
305:         JacksonUtil.writeValue(response.getWriter(), errorResponse);
306:     }
307: 
308: }

(End of file - total 308 lines)
</content>
```

## 工具调用 · `bash`

调用 ID：`call_00_wJC8H62ee5u6tXrHJdrf6981`

```text
{
  "description": "Count lines in target files",
  "command": "cd app/deliverable/core/src/application/src && wc -l main/java/com/sconnect/server/service/simulation/SimulationClient.java main/java/com/sconnect/server/controller/SimulationController.java test/java/com/sconnect/server/controller/BaseControllerExceptionMappingTest.java test/java/com/sconnect/server/exception/UnreadableRequestBodyHandlerTest.java test/java/com/sconnect/server/service/simulation/SimulationClientTest.java test/java/com/sconnect/server/controller/SimulationControllerTest.java test/java/com/sconnect/server/controller/UserRoleAssignmentTest.java test/java/com/sconnect/server/dao/service/validator/SimulationEngineerValidatorTest.java"
}
```

### 实际结果 · `bash` · `call_00_wJC8H62ee5u6tXrHJdrf6981`

```text
      66 main/java/com/sconnect/server/service/simulation/SimulationClient.java
     403 main/java/com/sconnect/server/controller/SimulationController.java
      27 test/java/com/sconnect/server/controller/BaseControllerExceptionMappingTest.java
      69 test/java/com/sconnect/server/exception/UnreadableRequestBodyHandlerTest.java
     119 test/java/com/sconnect/server/service/simulation/SimulationClientTest.java
     477 test/java/com/sconnect/server/controller/SimulationControllerTest.java
      80 test/java/com/sconnect/server/controller/UserRoleAssignmentTest.java
      86 test/java/com/sconnect/server/dao/service/validator/SimulationEngineerValidatorTest.java
    1327 total
```

## 工具调用 · `read`

调用 ID：`call_00_ET_MvkfTZCzMyeY7Uo05WYz2322`

```text
{
  "file_path": "app/deliverable/core/src/application/src/main/java/com/sconnect/server/service/simulation/SimulationClient.java"
}
```

## 工具调用 · `read`

调用 ID：`call_01_ET_13uFqNAmjXMpI7IYECWa4885`

```text
{
  "file_path": "app/deliverable/core/src/application/src/main/java/com/sconnect/server/controller/SimulationController.java"
}
```

### 实际结果 · `read` · `call_00_ET_MvkfTZCzMyeY7Uo05WYz2322`

```text
<path>/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab/app/deliverable/core/src/application/src/main/java/com/sconnect/server/service/simulation/SimulationClient.java</path>
<type>file</type>
<content>
1: package com.sconnect.server.service.simulation;
2: 
3: import java.io.IOException;
4: import java.net.URI;
5: import java.net.http.HttpClient;
6: import java.net.http.HttpRequest;
7: import java.net.http.HttpResponse;
8: import java.net.http.HttpTimeoutException;
9: import java.time.Duration;
10: import java.util.concurrent.CompletableFuture;
11: import java.util.concurrent.ExecutionException;
12: import java.util.concurrent.TimeUnit;
13: import java.util.concurrent.TimeoutException;
14: 
15: /** The endpoint comes from service configuration. Callers supply validated JSON. */
16: public final class SimulationClient {
17:     public record Response(int statusCode, String body) {
18:     }
19: 
20:     public static final class UnavailableException extends IOException {
21:         public UnavailableException() {
22:             super("Simulation service unavailable");
23:         }
24: 
25:         public UnavailableException(Throwable cause) {
26:             super("Simulation service unavailable", cause);
27:         }
28:     }
29: 
30:     private final HttpClient client;
31:     private final URI endpoint;
32:     private final Duration requestTimeout;
33: 
34:     public SimulationClient(URI endpoint, Duration connectTimeout, Duration requestTimeout) {
35:         this.client = HttpClient.newBuilder().connectTimeout(connectTimeout).build();
36:         this.endpoint = endpoint;
37:         this.requestTimeout = requestTimeout;
38:     }
39: 
40:     public Response run(String json) throws IOException, InterruptedException {
41:         HttpRequest request = HttpRequest.newBuilder(endpoint)
42:                 .timeout(requestTimeout)
43:                 .header("Content-Type", "application/json")
44:                 .header("Accept", "application/json")
45:                 .POST(HttpRequest.BodyPublishers.ofString(json))
46:                 .build();
47:         CompletableFuture<HttpResponse<String>> pending =
48:                 client.sendAsync(request, HttpResponse.BodyHandlers.ofString());
49:         HttpResponse<String> response;
50:         try {
51:             response = pending.get(requestTimeout.toNanos(), TimeUnit.NANOSECONDS);
52:         } catch (TimeoutException e) {
53:             pending.cancel(true);
54:             throw new HttpTimeoutException("Simulation service timed out");
55:         } catch (InterruptedException e) {
56:             pending.cancel(true);
57:             throw e;
58:         } catch (ExecutionException e) {
59:             if (e.getCause() instanceof HttpTimeoutException timeout) {
60:                 throw timeout;
61:             }
62:             throw new UnavailableException(e.getCause() != null ? e.getCause() : e);
63:         }
64:         return new Response(response.statusCode(), response.body());
65:     }
66: }

(End of file - total 66 lines)
</content>
```

### 实际结果 · `read` · `call_01_ET_13uFqNAmjXMpI7IYECWa4885`

```text
<path>/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab/app/deliverable/core/src/application/src/main/java/com/sconnect/server/controller/SimulationController.java</path>
<type>file</type>
<content>
1: package com.sconnect.server.controller;
2: 
3: import com.fasterxml.jackson.core.JsonParser;
4: import com.fasterxml.jackson.databind.JsonNode;
5: import com.fasterxml.jackson.databind.ObjectMapper;
6: import com.fasterxml.jackson.databind.node.ObjectNode;
7: import com.sconnect.server.common.data.id.TenantId;
8: import com.sconnect.server.common.data.id.UserId;
9: import com.sconnect.server.common.data.simulation.SimulationHistoryRecord;
10: import com.sconnect.server.common.data.simulation.SimulationRunStatus;
11: import com.sconnect.server.service.security.model.SecurityUser;
12: import com.sconnect.server.service.simulation.SimulationClient;
13: import com.sconnect.server.service.simulation.SimulationHistoryService;
14: import org.slf4j.Logger;
15: import org.slf4j.LoggerFactory;
16: import org.springframework.beans.factory.annotation.Autowired;
17: import org.springframework.beans.factory.annotation.Value;
18: import org.springframework.http.HttpHeaders;
19: import org.springframework.http.MediaType;
20: import org.springframework.http.ResponseEntity;
21: import org.springframework.security.access.prepost.PreAuthorize;
22: import org.springframework.security.core.annotation.AuthenticationPrincipal;
23: import org.springframework.web.bind.annotation.PostMapping;
24: import org.springframework.web.bind.annotation.RequestBody;
25: import org.springframework.web.bind.annotation.RequestHeader;
26: import org.springframework.web.bind.annotation.RequestMapping;
27: import org.springframework.web.bind.annotation.RestController;
28: 
29: import java.io.IOException;
30: import java.net.ConnectException;
31: import java.net.URI;
32: import java.net.UnknownHostException;
33: import java.net.http.HttpConnectTimeoutException;
34: import java.net.http.HttpTimeoutException;
35: import java.nio.channels.UnresolvedAddressException;
36: import java.nio.charset.StandardCharsets;
37: import java.time.Clock;
38: import java.time.Duration;
39: import java.util.ArrayList;
40: import java.util.HashSet;
41: import java.util.List;
42: import java.util.Set;
43: import java.util.UUID;
44: 
45: @RestController
46: @RequestMapping("/api/simulation")
47: public class SimulationController {
48:     private static final Logger log = LoggerFactory.getLogger(SimulationController.class);
49:     private static final String CASE_ID = "two-bus-20kv-v1";
50:     private static final int MAX_REQUEST_BYTES = 4096;
51:     private static final double DEFAULT_LOAD_FACTOR = 1.0;
52:     private static final double MIN_LOAD_FACTOR = 0.5;
53:     private static final double MAX_LOAD_FACTOR = 1.5;
54:     private static final Set<String> BUS_IDS = Set.of("BUS-SLACK", "BUS-LOAD");
55:     private static final Set<String> LINE_IDS = Set.of("LINE-1");
56:     private static final Set<String> DOWNSTREAM_CODES = Set.of(
57:             "INVALID_INPUT", "UNKNOWN_CASE", "PAYLOAD_TOO_LARGE", "UNSUPPORTED_MEDIA_TYPE",
58:             "NOT_CONVERGED", "INTERNAL_ERROR");
59: 
60:     private static final ErrorSpec INVALID_INPUT = new ErrorSpec(400, "INVALID_INPUT", "输入参数错误");
61:     private static final ErrorSpec UNKNOWN_CASE = new ErrorSpec(404, "UNKNOWN_CASE", "算例不存在");
62:     private static final ErrorSpec PAYLOAD_TOO_LARGE = new ErrorSpec(413, "PAYLOAD_TOO_LARGE", "请求体过大");
63:     private static final ErrorSpec UNSUPPORTED_MEDIA_TYPE =
64:             new ErrorSpec(415, "UNSUPPORTED_MEDIA_TYPE", "请求格式错误");
65:     private static final ErrorSpec NOT_CONVERGED = new ErrorSpec(422, "NOT_CONVERGED", "仿真未收敛");
66:     private static final ErrorSpec SIMULATION_BAD_RESPONSE =
67:             new ErrorSpec(502, "SIMULATION_BAD_RESPONSE", "仿真计算失败");
68:     private static final ErrorSpec SIMULATION_UNAVAILABLE =
69:             new ErrorSpec(503, "SIMULATION_UNAVAILABLE", "仿真服务不可用");
70:     private static final ErrorSpec SIMULATION_TIMEOUT =
71:             new ErrorSpec(504, "SIMULATION_TIMEOUT", "请求超时");
72: 
73:     public record RunResponse(UUID runId, String caseId, double loadFactor, boolean converged,
74:                               List<BusResult> buses, List<LineResult> lines) {
75:     }
76: 
77:     public record BusResult(String id, double voltagePu) {
78:     }
79: 
80:     public record LineResult(String id, double loadingPercent) {
81:     }
82: 
83:     public record ErrorResponse(ErrorDetail error) {
84:     }
85: 
86:     public record ErrorDetail(String code, String message) {
87:     }
88: 
89:     private record ErrorSpec(int status, String code, String message) {
90:     }
91: 
92:     private sealed interface Outcome permits SuccessOutcome, FailureOutcome {
93:     }
94: 
95:     private record SuccessOutcome(ResponseEntity<?> response, String resultJson) implements Outcome {
96:     }
97: 
98:     private record FailureOutcome(ResponseEntity<?> response, SimulationRunStatus status) implements Outcome {
99:     }
100: 
101:     private final SimulationClient client;
102:     private final ObjectMapper mapper;
103:     private final SimulationHistoryService historyService;
104:     private final Clock clock;
105: 
106:     @Autowired
107:     public SimulationController(ObjectMapper mapper, SimulationHistoryService historyService,
108:             @Value("${simulation.endpoint:http://simulation:8080/simulate}") URI endpoint,
109:             @Value("${simulation.connect-timeout-ms:2000}") int connectMs,
110:             @Value("${simulation.request-timeout-ms:5000}") int requestMs) {
111:         this(mapper, historyService, endpoint, connectMs, requestMs, Clock.systemUTC());
112:     }
113: 
114:     SimulationController(ObjectMapper mapper, SimulationHistoryService historyService,
115:             URI endpoint, int connectMs, int requestMs, Clock clock) {
116:         this.mapper = mapper;
117:         this.historyService = historyService;
118:         this.client = new SimulationClient(endpoint, Duration.ofMillis(connectMs), Duration.ofMillis(requestMs));
119:         this.clock = clock;
120:     }
121: 
122:     @PostMapping("/run")
123:     @PreAuthorize("hasAuthority('SIMULATION_ENGINEER') and principal.id != null and principal.tenantId != null and !principal.tenantId.isNullUid()")
124:     public ResponseEntity<?> run(
125:             @RequestHeader(value = HttpHeaders.CONTENT_TYPE, required = false) String contentType,
126:             @RequestBody(required = false) byte[] input,
127:             @AuthenticationPrincipal SecurityUser user) {
128:         if (!isJson(contentType)) {
129:             return error(UNSUPPORTED_MEDIA_TYPE);
130:         }
131:         return handle(input, user.getTenantId(), user.getId());
132:     }
133: 
134:     ResponseEntity<?> handle(byte[] input, TenantId tenantId, UserId userId) {
135:         if (input == null || input.length == 0) {
136:             return error(INVALID_INPUT);
137:         }
138:         if (input.length > MAX_REQUEST_BYTES) {
139:             return error(PAYLOAD_TOO_LARGE);
140:         }
141: 
142:         JsonNode request = parseStrictJson(input);
143:         if (request == null || !request.isObject()
144:                 || !((request.size() == 1 && request.has("caseId"))
145:                 || (request.size() == 2 && request.has("caseId") && request.has("loadFactor")))) {
146:             return error(INVALID_INPUT);
147:         }
148:         JsonNode caseNode = request.get("caseId");
149:         if (!caseNode.isTextual() || caseNode.textValue().isBlank()) {
150:             return error(INVALID_INPUT);
151:         }
152:         if (!CASE_ID.equals(caseNode.textValue())) {
153:             return error(UNKNOWN_CASE);
154:         }
155: 
156:         double loadFactor = DEFAULT_LOAD_FACTOR;
157:         if (request.has("loadFactor")) {
158:             Double parsed = finiteNumber(request.get("loadFactor"));
159:             if (parsed == null || parsed < MIN_LOAD_FACTOR || parsed > MAX_LOAD_FACTOR) {
160:                 return error(INVALID_INPUT);
161:             }
162:             loadFactor = parsed;
163:         }
164: 
165:         ObjectNode internalRequest = mapper.createObjectNode().put("caseId", CASE_ID);
166:         if (request.has("loadFactor")) {
167:             internalRequest.put("loadFactor", loadFactor);
168:         }
169: 
170:         UUID runId = UUID.randomUUID();
171:         long createdAt = clock.millis();
172:         logAccepted(runId);
173:         long startedNanos = System.nanoTime();
174:         Outcome outcome;
175:         try {
176:             SimulationClient.Response response = client.run(internalRequest.toString());
177:             outcome = mapResponse(response, runId, loadFactor);
178:         } catch (HttpTimeoutException e) {
179:             logDownstreamFailure(runId, failureType(e), startedNanos);
180:             outcome = failure(SIMULATION_TIMEOUT);
181:         } catch (InterruptedException e) {
182:             Thread.currentThread().interrupt();
183:             logDownstreamFailure(runId, "INTERRUPTED", startedNanos);
184:             outcome = failure(SIMULATION_UNAVAILABLE);
185:         } catch (IOException e) {
186:             logDownstreamFailure(runId, failureType(e), startedNanos);
187:             outcome = failure(SIMULATION_UNAVAILABLE);
188:         } catch (RuntimeException e) {
189:             logDownstreamFailure(runId, "RESPONSE_PROCESSING_ERROR", startedNanos);
190:             outcome = failure(SIMULATION_BAD_RESPONSE);
191:         }
192:         return finish(outcome, runId, createdAt, loadFactor, tenantId, userId);
193:     }
194: 
195:     private Outcome mapResponse(SimulationClient.Response response, UUID runId, double loadFactor) {
196:         int status = response.statusCode();
197:         if (status == 200) {
198:             return success(response.body(), runId, loadFactor);
199:         }
200:         if (status == 503) {
201:             return failure(SIMULATION_UNAVAILABLE);
202:         }
203:         if (status == 500) {
204:             return failure(SIMULATION_BAD_RESPONSE);
205:         }
206: 
207:         String code = controlledDownstreamCode(response.body());
208:         if (status == 400 && "INVALID_INPUT".equals(code)) {
209:             return failure(INVALID_INPUT);
210:         }
211:         if (status == 404 && "UNKNOWN_CASE".equals(code)) {
212:             return failure(UNKNOWN_CASE);
213:         }
214:         if (status == 413 && "PAYLOAD_TOO_LARGE".equals(code)) {
215:             return failure(PAYLOAD_TOO_LARGE);
216:         }
217:         if (status == 415 && "UNSUPPORTED_MEDIA_TYPE".equals(code)) {
218:             return failure(UNSUPPORTED_MEDIA_TYPE);
219:         }
220:         if (status == 422 && "NOT_CONVERGED".equals(code)) {
221:             return failure(NOT_CONVERGED);
222:         }
223:         return failure(SIMULATION_BAD_RESPONSE);
224:     }
225: 
226:     private Outcome success(String body, UUID runId, double loadFactor) {
227:         JsonNode result = parseStrictJson(body.getBytes(StandardCharsets.UTF_8));
228:         if (!hasExactFields(result, "caseId", "converged", "buses", "lines")
229:                 || !CASE_ID.equals(result.path("caseId").textValue())
230:                 || !result.path("converged").isBoolean()
231:                 || !result.path("converged").booleanValue()) {
232:             return failure(SIMULATION_BAD_RESPONSE);
233:         }
234:         List<BusResult> buses = buses(result.get("buses"));
235:         List<LineResult> lines = lines(result.get("lines"));
236:         if (buses == null || lines == null) {
237:             return failure(SIMULATION_BAD_RESPONSE);
238:         }
239:         RunResponse response = new RunResponse(runId, CASE_ID, loadFactor, true, buses, lines);
240:         return new SuccessOutcome(ResponseEntity.ok(response), mapper.valueToTree(response).toString());
241:     }
242: 
243:     private FailureOutcome failure(ErrorSpec error) {
244:         return new FailureOutcome(error(error), SimulationRunStatus.valueOf(error.code()));
245:     }
246: 
247:     private ResponseEntity<?> finish(Outcome outcome, UUID runId, long createdAt, double loadFactor,
248:                                      TenantId tenantId, UserId userId) {
249:         if (outcome instanceof SuccessOutcome success) {
250:             historyService.save(new SimulationHistoryRecord(runId, tenantId.getId(), userId.getId(), CASE_ID,
251:                     loadFactor, createdAt, SimulationRunStatus.SUCCESS, success.resultJson(), null));
252:             logCompleted(runId, success.response());
253:             return success.response();
254:         }
255:         FailureOutcome failure = (FailureOutcome) outcome;
256:         historyService.save(new SimulationHistoryRecord(runId, tenantId.getId(), userId.getId(), CASE_ID,
257:                 loadFactor, createdAt, failure.status(), null, failure.status().name()));
258:         logCompleted(runId, failure.response());
259:         return failure.response();
260:     }
261: 
262:     private List<BusResult> buses(JsonNode records) {
263:         if (!records.isArray() || records.size() != BUS_IDS.size()) {
264:             return null;
265:         }
266:         List<BusResult> buses = new ArrayList<>(records.size());
267:         Set<String> ids = new HashSet<>();
268:         for (JsonNode record : records) {
269:             if (!hasExactFields(record, "id", "voltagePu") || !record.get("id").isTextual()) {
270:                 return null;
271:             }
272:             String id = record.get("id").textValue();
273:             Double value = finiteNumber(record.get("voltagePu"));
274:             if (!BUS_IDS.contains(id) || !ids.add(id) || value == null) {
275:                 return null;
276:             }
277:             buses.add(new BusResult(id, value));
278:         }
279:         return ids.equals(BUS_IDS) ? buses : null;
280:     }
281: 
282:     private List<LineResult> lines(JsonNode records) {
283:         if (!records.isArray() || records.size() != LINE_IDS.size()) {
284:             return null;
285:         }
286:         List<LineResult> lines = new ArrayList<>(records.size());
287:         Set<String> ids = new HashSet<>();
288:         for (JsonNode record : records) {
289:             if (!hasExactFields(record, "id", "loadingPercent") || !record.get("id").isTextual()) {
290:                 return null;
291:             }
292:             String id = record.get("id").textValue();
293:             Double value = finiteNumber(record.get("loadingPercent"));
294:             if (!LINE_IDS.contains(id) || !ids.add(id) || value == null) {
295:                 return null;
296:             }
297:             lines.add(new LineResult(id, value));
298:         }
299:         return ids.equals(LINE_IDS) ? lines : null;
300:     }
301: 
302:     private boolean hasExactFields(JsonNode node, String... expected) {
303:         if (node == null || !node.isObject() || node.size() != expected.length) {
304:             return false;
305:         }
306:         for (String field : expected) {
307:             if (!node.has(field)) {
308:                 return false;
309:             }
310:         }
311:         return true;
312:     }
313: 
314:     private boolean isJson(String contentType) {
315:         if (contentType == null || contentType.isBlank()) {
316:             return false;
317:         }
318:         try {
319:             return MediaType.parseMediaType(contentType).equalsTypeAndSubtype(MediaType.APPLICATION_JSON);
320:         } catch (IllegalArgumentException e) {
321:             return false;
322:         }
323:     }
324: 
325:     private Double finiteNumber(JsonNode node) {
326:         if (node == null || !node.isNumber()) {
327:             return null;
328:         }
329:         double value = node.doubleValue();
330:         return Double.isFinite(value) ? value : null;
331:     }
332: 
333:     private String controlledDownstreamCode(String body) {
334:         if (body.length() > MAX_REQUEST_BYTES) {
335:             return null;
336:         }
337:         JsonNode root = parseStrictJson(body.getBytes(StandardCharsets.UTF_8));
338:         JsonNode code = root == null ? null : root.path("error").path("code");
339:         if (code == null || !code.isTextual() || !DOWNSTREAM_CODES.contains(code.textValue())) {
340:             return null;
341:         }
342:         return code.textValue();
343:     }
344: 
345:     private JsonNode parseStrictJson(byte[] input) {
346:         try (JsonParser parser = mapper.getFactory().createParser(input)) {
347:             parser.enable(JsonParser.Feature.STRICT_DUPLICATE_DETECTION);
348:             JsonNode node = mapper.readTree(parser);
349:             return node != null && parser.nextToken() == null ? node : null;
350:         } catch (IOException | RuntimeException e) {
351:             return null;
352:         }
353:     }
354: 
355:     private ResponseEntity<ErrorResponse> error(ErrorSpec error) {
356:         return ResponseEntity.status(error.status()).body(
357:                 new ErrorResponse(new ErrorDetail(error.code(), error.message())));
358:     }
359: 
360:     private void logAccepted(UUID runId) {
361:         log.info("Simulation run accepted: runId={}", runId);
362:     }
363: 
364:     private void logCompleted(UUID runId, ResponseEntity<?> response) {
365:         String code = response.getBody() instanceof ErrorResponse error ? error.error().code() : "OK";
366:         log.info("Simulation run completed: runId={}, status={}, code={}",
367:                 runId, response.getStatusCode().value(), code);
368:     }
369: 
370:     private void logDownstreamFailure(UUID runId, String failureType, long startedNanos) {
371:         log.warn("Simulation run downstream failure: runId={}, failureType={}, elapsedMs={}", runId, failureType,
372:                 Duration.ofNanos(System.nanoTime() - startedNanos).toMillis());
373:     }
374: 
375:     static String failureType(Throwable failure) {
376:         if (failure instanceof HttpConnectTimeoutException) {
377:             return "CONNECT_TIMEOUT";
378:         }
379:         if (failure instanceof HttpTimeoutException) {
380:             return "REQUEST_TIMEOUT";
381:         }
382:         for (Throwable current = failure; current != null; current = current.getCause()) {
383:             if (current instanceof UnknownHostException || current instanceof UnresolvedAddressException) {
384:                 return "DNS_RESOLUTION_FAILED";
385:             }
386:             if (current instanceof java.net.NoRouteToHostException) {
387:                 return "NO_ROUTE_TO_HOST";
388:             }
389:             if (current instanceof ConnectException) {
390:                 String message = current.getMessage();
391:                 // The JDK asynchronous client reports a closed loopback port as ConnectException(null) with a
392:                 // ClosedChannelException cause. Preserve that as refused for diagnostics; explicit other connect
393:                 // errors such as "network is unreachable" remain CONNECTION_FAILED.
394:                 return message == null || message.toLowerCase(java.util.Locale.ROOT).contains("refused")
395:                         ? "CONNECTION_REFUSED" : "CONNECTION_FAILED";
396:             }
397:             if (current.getCause() == current) {
398:                 break;
399:             }
400:         }
401:         return "IO_FAILURE";
402:     }
403: }

(End of file - total 403 lines)
</content>
```

## 工具调用 · `read`

调用 ID：`call_00_GOiYlKhjRlV7BxMlrqxt4673`

```text
{
  "file_path": "app/deliverable/core/src/application/src/test/java/com/sconnect/server/controller/BaseControllerExceptionMappingTest.java"
}
```

## 工具调用 · `read`

调用 ID：`call_01_pDEeZxTjLO3WMX3qBGrl4375`

```text
{
  "file_path": "app/deliverable/core/src/application/src/test/java/com/sconnect/server/exception/UnreadableRequestBodyHandlerTest.java"
}
```

## 工具调用 · `read`

调用 ID：`call_02_ac0WeGnNdfOleSqM7P1v8657`

```text
{
  "file_path": "app/deliverable/core/src/application/src/test/java/com/sconnect/server/service/simulation/SimulationClientTest.java"
}
```

### 实际结果 · `read` · `call_00_GOiYlKhjRlV7BxMlrqxt4673`

```text
<path>/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab/app/deliverable/core/src/application/src/test/java/com/sconnect/server/controller/BaseControllerExceptionMappingTest.java</path>
<type>file</type>
<content>
1: package com.sconnect.server.controller;
2: 
3: import com.sconnect.server.common.data.exception.SconnectErrorCode;
4: import com.sconnect.server.common.data.exception.SconnectException;
5: import org.junit.jupiter.api.Test;
6: import org.springframework.http.HttpInputMessage;
7: import org.springframework.http.converter.HttpMessageNotReadableException;
8: 
9: import static org.junit.jupiter.api.Assertions.assertEquals;
10: import static org.mockito.Mockito.mock;
11: 
12: class BaseControllerExceptionMappingTest {
13:     private static class ProbeController extends BaseController {
14:     }
15: 
16:     @Test
17:     void classTypingFailureIsAStableClientErrorInsteadOf500WithParserDetails() {
18:         HttpMessageNotReadableException parserFailure = new HttpMessageNotReadableException(
19:                 "JSON parse error: TextNode cannot be cast to ObjectNode at internal.parser.Location",
20:                 mock(HttpInputMessage.class));
21: 
22:         SconnectException mapped = new ProbeController().handleException(parserFailure);
23: 
24:         assertEquals(SconnectErrorCode.BAD_REQUEST_PARAMS, mapped.getErrorCode());
25:         assertEquals("Invalid request body", mapped.getMessage());
26:     }
27: }

(End of file - total 27 lines)
</content>
```

### 实际结果 · `read` · `call_01_pDEeZxTjLO3WMX3qBGrl4375`

```text
<path>/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab/app/deliverable/core/src/application/src/test/java/com/sconnect/server/exception/UnreadableRequestBodyHandlerTest.java</path>
<type>file</type>
<content>
1: package com.sconnect.server.exception;
2: 
3: import com.sconnect.server.common.data.User;
4: import org.junit.jupiter.api.BeforeAll;
5: import org.junit.jupiter.api.Test;
6: import org.springframework.http.MediaType;
7: import org.springframework.test.web.servlet.MockMvc;
8: import org.springframework.test.web.servlet.setup.MockMvcBuilders;
9: import org.springframework.web.bind.annotation.PostMapping;
10: import org.springframework.web.bind.annotation.RequestBody;
11: import org.springframework.web.bind.annotation.RequestMapping;
12: import org.springframework.web.bind.annotation.RestController;
13: 
14: import static org.hamcrest.Matchers.containsString;
15: import static org.hamcrest.Matchers.not;
16: import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
17: import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;
18: import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
19: import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;
20: 
21: class UnreadableRequestBodyHandlerTest {
22:     private static final String TENANT = "11111111-1111-1111-1111-111111111111";
23:     private static MockMvc mvc;
24: 
25:     @RestController
26:     @RequestMapping("/api")
27:     static class UserBodyProbeController {
28:         @PostMapping("/user")
29:         User save(@RequestBody User user) {
30:             return user;
31:         }
32:     }
33: 
34:     @BeforeAll
35:     static void setUp() {
36:         mvc = MockMvcBuilders.standaloneSetup(new UserBodyProbeController())
37:                 .setControllerAdvice(new SconnectErrorResponseHandler()).build();
38:     }
39: 
40:     @Test
41:     void wronglyTypedOrMalformedBodiesReturnOnlyTheStableSafe400Body() throws Exception {
42:         for (String invalid : new String[]{
43:                 "{\"tenantId\":\"" + TENANT + "\"}",
44:                 "{\"tenantId\":123}",
45:                 "{\"tenantId\":[]}",
46:                 "{\"tenantId\":{\"id\":\"not-a-uuid\",\"entityType\":\"TENANT\"}}",
47:                 "{\"tenantId\":",
48:         }) {
49:             mvc.perform(post("/api/user").contentType(MediaType.APPLICATION_JSON).content(invalid))
50:                     .andExpect(status().isBadRequest())
51:                     .andExpect(jsonPath("$.message").value("Invalid request body"))
52:                     .andExpect(jsonPath("$.errorCode").value(31))
53:                     .andExpect(content().string(not(containsString("TextNode"))))
54:                     .andExpect(content().string(not(containsString("ObjectNode"))))
55:                     .andExpect(content().string(not(containsString("Jackson"))))
56:                     .andExpect(content().string(not(containsString("JSON parse error"))));
57:         }
58:     }
59: 
60:     @Test
61:     void correctlyShapedTenantObjectStillReachesTheController() throws Exception {
62:         String valid = "{\"email\":\"ok@example.invalid\",\"authority\":\"SIMULATION_ENGINEER\","
63:                 + "\"tenantId\":{\"id\":\"" + TENANT + "\",\"entityType\":\"TENANT\"}}";
64:         mvc.perform(post("/api/user").contentType(MediaType.APPLICATION_JSON).content(valid))
65:                 .andExpect(status().isOk())
66:                 .andExpect(jsonPath("$.email").value("ok@example.invalid"))
67:                 .andExpect(jsonPath("$.tenantId.id").value(TENANT));
68:     }
69: }

(End of file - total 69 lines)
</content>
```

### 实际结果 · `read` · `call_02_ac0WeGnNdfOleSqM7P1v8657`

```text
<path>/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab/app/deliverable/core/src/application/src/test/java/com/sconnect/server/service/simulation/SimulationClientTest.java</path>
<type>file</type>
<content>
1: package com.sconnect.server.service.simulation;
2: 
3: import com.sun.net.httpserver.HttpServer;
4: import org.junit.jupiter.api.AfterEach;
5: import org.junit.jupiter.api.BeforeEach;
6: import org.junit.jupiter.api.Test;
7: 
8: import java.net.InetSocketAddress;
9: import java.net.ServerSocket;
10: import java.net.URI;
11: import java.net.http.HttpTimeoutException;
12: import java.nio.charset.StandardCharsets;
13: import java.time.Duration;
14: import java.util.concurrent.atomic.AtomicReference;
15: 
16: import static org.junit.jupiter.api.Assertions.*;
17: 
18: class SimulationClientTest {
19:     private final AtomicReference<String> receivedBody = new AtomicReference<>();
20:     private final AtomicReference<String> receivedContentType = new AtomicReference<>();
21:     private HttpServer server;
22:     private volatile int status;
23:     private volatile String body;
24:     private volatile long delayMs;
25: 
26:     @BeforeEach
27:     void setUp() throws Exception {
28:         server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
29:         server.createContext("/simulate", exchange -> {
30:             try (exchange) {
31:                 receivedBody.set(new String(exchange.getRequestBody().readAllBytes(), StandardCharsets.UTF_8));
32:                 receivedContentType.set(exchange.getRequestHeaders().getFirst("Content-Type"));
33:                 if (delayMs > 0) {
34:                     try {
35:                         Thread.sleep(delayMs);
36:                     } catch (InterruptedException e) {
37:                         Thread.currentThread().interrupt();
38:                         return;
39:                     }
40:                 }
41:                 byte[] bytes = body.getBytes(StandardCharsets.UTF_8);
42:                 exchange.sendResponseHeaders(status, bytes.length);
43:                 exchange.getResponseBody().write(bytes);
44:             }
45:         });
46:         server.start();
47:         status = 200;
48:         body = "{\"ok\":true}";
49:         delayMs = 0;
50:     }
51: 
52:     @AfterEach
53:     void tearDown() {
54:         server.stop(0);
55:     }
56: 
57:     @Test
58:     void preservesEveryHttpStatusAndBodyInsteadOfCollapsingNon200Results() throws Exception {
59:         for (int statusCode : new int[]{200, 400, 404, 413, 415, 422, 500, 503}) {
60:             status = statusCode;
61:             body = "{\"marker\":" + statusCode + "}";
62:             var response = client(1000, 1000).run("{\"caseId\":\"two-bus-20kv-v1\"}");
63:             assertEquals(statusCode, response.statusCode());
64:             assertEquals(body, response.body());
65:         }
66:         assertEquals("{\"caseId\":\"two-bus-20kv-v1\"}", receivedBody.get());
67:         assertTrue(receivedContentType.get().startsWith("application/json"));
68:     }
69: 
70:     @Test
71:     void identifiesTimeoutSeparatelyFromOtherIoFailures() throws Exception {
72:         delayMs = 500;
73:         assertThrows(HttpTimeoutException.class, () -> client(1000, 100).run("{}"));
74: 
75:         delayMs = 0;
76:         int closedPort;
77:         try (ServerSocket socket = new ServerSocket(0)) {
78:             closedPort = socket.getLocalPort();
79:         }
80:         var unreachable = new SimulationClient(URI.create("http://127.0.0.1:" + closedPort + "/simulate"),
81:                 Duration.ofMillis(500), Duration.ofSeconds(1));
82:         var unavailable = assertThrows(SimulationClient.UnavailableException.class, () -> unreachable.run("{}"));
83:         assertInstanceOf(java.net.ConnectException.class, unavailable.getCause());
84:     }
85: 
86:     @Test
87:     void totalTimeoutIncludesTheWholeResponseBodyRead() throws Exception {
88:         byte[] result = "{\"caseId\":\"two-bus-20kv-v1\",\"converged\":true}".getBytes(StandardCharsets.UTF_8);
89:         server.createContext("/slow-body", exchange -> {
90:             try (exchange) {
91:                 exchange.getRequestBody().readAllBytes();
92:                 exchange.sendResponseHeaders(200, result.length);
93:                 var output = exchange.getResponseBody();
94:                 output.write(result, 0, 1);
95:                 output.flush();
96:                 try {
97:                     Thread.sleep(700);
98:                 } catch (InterruptedException e) {
99:                     Thread.currentThread().interrupt();
100:                     return;
101:                 }
102:                 output.write(result, 1, result.length - 1);
103:                 output.flush();
104:             }
105:         });
106:         var uri = URI.create("http://127.0.0.1:" + server.getAddress().getPort() + "/slow-body");
107:         var slowBodyClient = new SimulationClient(uri, Duration.ofMillis(1000), Duration.ofMillis(100));
108:         long started = System.nanoTime();
109:         assertThrows(HttpTimeoutException.class, () -> slowBodyClient.run("{}"));
110:         long elapsedMs = Duration.ofNanos(System.nanoTime() - started).toMillis();
111:         assertTrue(elapsedMs < 450, "request timeout waited for the delayed body: " + elapsedMs + " ms");
112:         System.out.println("PASS total response timeout returned in " + elapsedMs + " ms");
113:     }
114: 
115:     private SimulationClient client(int connectMs, int requestMs) {
116:         URI uri = URI.create("http://127.0.0.1:" + server.getAddress().getPort() + "/simulate");
117:         return new SimulationClient(uri, Duration.ofMillis(connectMs), Duration.ofMillis(requestMs));
118:     }
119: }

(End of file - total 119 lines)
</content>
```

## 工具调用 · `read`

调用 ID：`call_00_PA9j9lF7Qy4qQvSied806827`

```text
{
  "file_path": "app/deliverable/core/src/application/src/test/java/com/sconnect/server/controller/SimulationControllerTest.java"
}
```

## 工具调用 · `read`

调用 ID：`call_01_taTRqkYaQE54fpPeVvWF5536`

```text
{
  "file_path": "app/deliverable/core/src/application/src/test/java/com/sconnect/server/controller/UserRoleAssignmentTest.java"
}
```

### 实际结果 · `read` · `call_00_PA9j9lF7Qy4qQvSied806827`

```text
<path>/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab/app/deliverable/core/src/application/src/test/java/com/sconnect/server/controller/SimulationControllerTest.java</path>
<type>file</type>
<content>
1: package com.sconnect.server.controller;
2: 
3: import com.fasterxml.jackson.databind.JsonNode;
4: import com.fasterxml.jackson.databind.ObjectMapper;
5: import com.sun.net.httpserver.HttpServer;
6: import com.sconnect.server.common.data.id.TenantId;
7: import com.sconnect.server.common.data.id.UserId;
8: import com.sconnect.server.common.data.security.Authority;
9: import com.sconnect.server.common.data.page.PageData;
10: import com.sconnect.server.common.data.simulation.SimulationHistoryRecord;
11: import com.sconnect.server.common.data.simulation.SimulationRunStatus;
12: import com.sconnect.server.dao.simulation.SimulationHistoryDao;
13: import com.sconnect.server.service.security.model.SecurityUser;
14: import com.sconnect.server.service.simulation.InMemorySimulationHistoryDao;
15: import com.sconnect.server.service.simulation.SimulationClient;
16: import com.sconnect.server.service.simulation.SimulationHistoryPersistenceException;
17: import com.sconnect.server.service.simulation.SimulationHistoryService;
18: import org.junit.jupiter.api.AfterEach;
19: import org.junit.jupiter.api.BeforeEach;
20: import org.junit.jupiter.api.Test;
21: import org.springframework.aop.framework.ProxyFactory;
22: import org.springframework.http.MediaType;
23: import org.springframework.http.ResponseEntity;
24: import org.springframework.security.access.AccessDeniedException;
25: import org.springframework.security.authentication.TestingAuthenticationToken;
26: import org.springframework.security.authorization.method.AuthorizationManagerBeforeMethodInterceptor;
27: import org.springframework.security.core.context.SecurityContextHolder;
28: 
29: import java.net.ConnectException;
30: import java.net.InetSocketAddress;
31: import java.net.NoRouteToHostException;
32: import java.net.URI;
33: import java.net.UnknownHostException;
34: import java.net.http.HttpConnectTimeoutException;
35: import java.net.http.HttpTimeoutException;
36: import java.nio.channels.UnresolvedAddressException;
37: import java.nio.charset.StandardCharsets;
38: import java.time.Clock;
39: import java.time.Instant;
40: import java.time.ZoneOffset;
41: import java.util.Arrays;
42: import java.util.List;
43: import java.util.UUID;
44: import java.util.concurrent.atomic.AtomicReference;
45: 
46: import static org.junit.jupiter.api.Assertions.*;
47: 
48: class SimulationControllerTest {
49:     private static final String CASE = "two-bus-20kv-v1";
50:     private static final String REQUEST = "{\"caseId\":\"" + CASE + "\"}";
51:     private static final TenantId TENANT = TenantId.fromUUID(UUID.randomUUID());
52:     private static final UserId USER = new UserId(UUID.randomUUID());
53:     private static final long CREATED_AT = Instant.parse("2026-12-17T02:00:00Z").toEpochMilli();
54:     private static final Clock CLOCK = Clock.fixed(Instant.ofEpochMilli(CREATED_AT), ZoneOffset.UTC);
55:     private static final String VALID = """
56:             {"caseId":"two-bus-20kv-v1","converged":true,
57:              "buses":[{"id":"BUS-LOAD","voltagePu":0.9991989968543008},
58:                       {"id":"BUS-SLACK","voltagePu":1.0}],
59:              "lines":[{"id":"LINE-1","loadingPercent":30.16272930776498}]}
60:             """;
61: 
62:     private final ObjectMapper mapper = new ObjectMapper();
63:     private final InMemorySimulationHistoryDao historyDao = new InMemorySimulationHistoryDao();
64:     private final SimulationHistoryService history = new SimulationHistoryService(historyDao);
65:     private final AtomicReference<String> sentBody = new AtomicReference<>();
66:     private HttpServer downstream;
67:     private SimulationController controller;
68:     private SecurityUser engineer;
69:     private volatile String response;
70:     private volatile int calls;
71:     private volatile int status;
72:     private volatile long delayMs;
73:     private volatile long bodyDelayMs;
74: 
75:     @BeforeEach
76:     void setup() throws Exception {
77:         downstream = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
78:         downstream.createContext("/run", exchange -> {
79:             try (exchange) {
80:                 calls++;
81:                 sentBody.set(new String(exchange.getRequestBody().readAllBytes(), StandardCharsets.UTF_8));
82:                 if (delayMs > 0) {
83:                     try {
84:                         Thread.sleep(delayMs);
85:                     } catch (InterruptedException e) {
86:                         Thread.currentThread().interrupt();
87:                         return;
88:                     }
89:                 }
90:                 byte[] bytes = response.getBytes(StandardCharsets.UTF_8);
91:                 exchange.sendResponseHeaders(status, bytes.length);
92:                 var output = exchange.getResponseBody();
93:                 if (bodyDelayMs > 0 && bytes.length > 0) {
94:                     output.write(bytes, 0, 1);
95:                     output.flush();
96:                     try {
97:                         Thread.sleep(bodyDelayMs);
98:                     } catch (InterruptedException e) {
99:                         Thread.currentThread().interrupt();
100:                         return;
101:                     }
102:                     output.write(bytes, 1, bytes.length - 1);
103:                 } else {
104:                     output.write(bytes);
105:                 }
106:                 output.flush();
107:             }
108:         });
109:         downstream.start();
110:         status = 200;
111:         response = VALID;
112:         delayMs = 0;
113:         bodyDelayMs = 0;
114:         historyDao.clear();
115:         engineer = principal(TENANT);
116:         controller = controllerFor(1000, 2000);
117:     }
118: 
119:     @AfterEach
120:     void stop() {
121:         Thread.interrupted();
122:         SecurityContextHolder.clearContext();
123:         downstream.stop(0);
124:     }
125: 
126:     private SecurityUser principal(TenantId tenantId) {
127:         var user = new SecurityUser(USER);
128:         user.setTenantId(tenantId);
129:         user.setAuthority(Authority.SIMULATION_ENGINEER);
130:         user.setEmail("engineer@example.invalid");
131:         return user;
132:     }
133: 
134:     private SimulationController controllerFor(int connectMs, int requestMs) {
135:         URI uri = URI.create("http://127.0.0.1:" + downstream.getAddress().getPort() + "/run");
136:         return new SimulationController(mapper, history, uri, connectMs, requestMs, CLOCK);
137:     }
138: 
139:     private ResponseEntity<?> run(String json) {
140:         return controller.handle(json.getBytes(StandardCharsets.UTF_8), TENANT, USER);
141:     }
142: 
143:     private JsonNode body(ResponseEntity<?> response) {
144:         return mapper.valueToTree(response.getBody());
145:     }
146: 
147:     private void assertError(ResponseEntity<?> actual, int expectedStatus, String expectedCode, String expectedMessage) {
148:         assertEquals(expectedStatus, actual.getStatusCode().value());
149:         JsonNode body = body(actual);
150:         assertEquals(1, body.size());
151:         assertTrue(body.has("error"));
152:         assertEquals(expectedCode, body.at("/error/code").asText());
153:         assertEquals(expectedMessage, body.at("/error/message").asText());
154:         String serialized = body.toString();
155:         assertFalse(serialized.contains("internal.invalid"));
156:         assertFalse(serialized.contains("secret-token"));
157:         assertFalse(serialized.contains("http://"));
158:     }
159: 
160:     private static String errorBody(String code) {
161:         return "{\"error\":{\"code\":\"" + code
162:                 + "\",\"message\":\"internal.invalid secret-token http://downstream\"}}";
163:     }
164: 
165:     @Test
166:     void methodSecurityAllowsOnlyTenantBoundEngineerBeforeDispatch() {
167:         var factory = new ProxyFactory(controller);
168:         factory.setProxyTargetClass(true);
169:         factory.addAdvisor(AuthorizationManagerBeforeMethodInterceptor.preAuthorize());
170:         var secured = (SimulationController) factory.getProxy();
171:         byte[] request = REQUEST.getBytes(StandardCharsets.UTF_8);
172:         for (String role : new String[]{"CUSTOMER_USER", "SYS_ADMIN", "TENANT_ADMIN"}) {
173:             SecurityContextHolder.getContext().setAuthentication(new TestingAuthenticationToken(engineer, null, role));
174:             assertThrows(AccessDeniedException.class,
175:                     () -> secured.run(MediaType.APPLICATION_JSON_VALUE, request, engineer));
176:         }
177:         var invalidTenant = principal(TenantId.SYS_TENANT_ID);
178:         SecurityContextHolder.getContext().setAuthentication(
179:                 new TestingAuthenticationToken(invalidTenant, null, "SIMULATION_ENGINEER"));
180:         assertThrows(AccessDeniedException.class,
181:                 () -> secured.run(MediaType.APPLICATION_JSON_VALUE, request, invalidTenant));
182:         assertEquals(0, calls);
183: 
184:         SecurityContextHolder.getContext().setAuthentication(
185:                 new TestingAuthenticationToken(engineer, null, "SIMULATION_ENGINEER"));
186:         assertEquals(200, secured.run(MediaType.APPLICATION_JSON_VALUE, request, engineer).getStatusCode().value());
187:         assertEquals(1, calls);
188:     }
189: 
190:     @Test
191:     void fixedCaseReturnsPublicShapeDistinctRunIdsAndDefaultLoadFactor() {
192:         var first = controller.handle(REQUEST.getBytes(StandardCharsets.UTF_8), TENANT, USER);
193:         var second = controller.handle(REQUEST.getBytes(StandardCharsets.UTF_8), TENANT, USER);
194: 
195:         assertEquals(200, first.getStatusCode().value());
196:         JsonNode body = body(first);
197:         assertEquals(6, body.size());
198:         for (String field : List.of("runId", "caseId", "loadFactor", "converged", "buses", "lines")) {
199:             assertTrue(body.has(field));
200:         }
201:         UUID firstRun = UUID.fromString(body.get("runId").asText());
202:         UUID secondRun = UUID.fromString(body(second).get("runId").asText());
203:         assertNotEquals(firstRun, secondRun);
204:         assertEquals(CASE, body.get("caseId").asText());
205:         assertEquals(1.0, body.get("loadFactor").asDouble());
206:         assertTrue(body.get("converged").booleanValue());
207:         assertEquals(2, body.get("buses").size());
208:         assertEquals(1, body.get("lines").size());
209:         assertEquals("{\"caseId\":\"two-bus-20kv-v1\"}", sentBody.get());
210:         assertFalse(body.has("diagnostics"));
211:         assertEquals(2, historyDao.all().size());
212:         assertEquals(SimulationRunStatus.SUCCESS, historyDao.all().get(0).status());
213:     }
214: 
215:     @Test
216:     void loadFactorDefaultsAndInclusiveBoundsAreAcceptedAndForwarded() throws Exception {
217:         for (var value : new Object[][]{{0.5, 0.5}, {1, 1.0}, {1.25, 1.25}, {1.5, 1.5}}) {
218:             String json = "{\"caseId\":\"" + CASE + "\",\"loadFactor\":" + value[0] + "}";
219:             var actual = run(json);
220:             assertEquals(200, actual.getStatusCode().value(), json);
221:             assertEquals((double) value[1], body(actual).get("loadFactor").asDouble());
222:             assertEquals((double) value[1], mapper.readTree(sentBody.get()).get("loadFactor").asDouble());
223:         }
224:         assertEquals(4, calls);
225:         assertEquals(4, historyDao.all().size());
226:         assertTrue(historyDao.all().stream().allMatch(r -> r.status() == SimulationRunStatus.SUCCESS));
227:     }
228: 
229:     @Test
230:     void requestAcceptsOnlyKnownObjectAndValidLoadFactor() {
231:         for (String invalid : new String[]{
232:                 "", " ", "null", "[]", "1", "\"two-bus-20kv-v1\"", "{}",
233:                 "{\"caseId\":null}", "{\"caseId\":1}", "{\"caseId\":true}", "{\"caseId\":\"\"}",
234:                 "{\"caseId\":\"   \"}",
235:                 "{\"caseId\":\"" + CASE + "\",\"tenantId\":\"forged\"}",
236:                 "{\"caseId\":\"" + CASE + "\",\"userId\":\"forged\"}",
237:                 "{\"caseId\":\"" + CASE + "\",\"loadFactor\":0.49}",
238:                 "{\"caseId\":\"" + CASE + "\",\"loadFactor\":1.51}",
239:                 "{\"caseId\":\"" + CASE + "\",\"loadFactor\":true}",
240:                 "{\"caseId\":\"" + CASE + "\",\"loadFactor\":\"1.0\"}",
241:                 "{\"caseId\":\"" + CASE + "\",\"loadFactor\":null}",
242:                 "{\"caseId\":\"" + CASE + "\",\"loadFactor\":{}}",
243:                 "{\"caseId\":\"" + CASE + "\",\"loadFactor\":[]}",
244:                 "{\"caseId\":\"" + CASE + "\",\"loadFactor\":1e400}",
245:                 "{\"caseId\":\"" + CASE + "\",\"loadFactor\":NaN}",
246:                 "{\"caseId\":\"" + CASE + "\",\"loadFactor\":Infinity}",
247:                 "{\"caseId\":\"" + CASE + "\",\"loadFactor\":1.0,\"loadFactor\":1.0}",
248:                 "{\"caseId\":\"" + CASE + "\",\"loadFactor\":1.0,\"extra\":1}",
249:                 "{\"caseId\":\"" + CASE + "\"} {}",
250:                 "{\"caseId\":\"" + CASE + "\"}}",
251:                 "{\"caseId\":\"" + CASE + "\",}",
252:         }) {
253:             assertError(run(invalid), 400, "INVALID_INPUT", "输入参数错误");
254:         }
255:         assertError(controller.handle(null, TENANT, USER), 400, "INVALID_INPUT", "输入参数错误");
256:         assertError(controller.handle(new byte[]{(byte) 0xC3, (byte) 0x28}, TENANT, USER),
257:                 400, "INVALID_INPUT", "输入参数错误");
258:         assertError(run("{\"caseId\":\"missing\"}"), 404, "UNKNOWN_CASE", "算例不存在");
259:         assertError(run("{\"caseId\":\"TWO-BUS-20KV-V1\"}"), 404, "UNKNOWN_CASE", "算例不存在");
260:         assertError(run("{\"caseId\":\" " + CASE + "\"}"), 404, "UNKNOWN_CASE", "算例不存在");
261:         assertEquals(0, calls);
262:         assertTrue(historyDao.all().isEmpty(), "rejected requests must not create history");
263:     }
264: 
265:     @Test
266:     void enforcesExactly4096RequestBytes() {
267:         byte[] canonical = REQUEST.getBytes(StandardCharsets.UTF_8);
268:         byte[] atLimit = new byte[4096];
269:         System.arraycopy(canonical, 0, atLimit, 0, canonical.length);
270:         Arrays.fill(atLimit, canonical.length, atLimit.length, (byte) ' ');
271:         assertEquals(200, controller.handle(atLimit, TENANT, USER).getStatusCode().value());
272:         assertEquals(1, calls);
273: 
274:         byte[] overLimit = Arrays.copyOf(atLimit, 4097);
275:         overLimit[4096] = ' ';
276:         assertError(controller.handle(overLimit, TENANT, USER), 413, "PAYLOAD_TOO_LARGE", "请求体过大");
277:         assertEquals(1, calls);
278:         assertEquals(1, historyDao.all().size());
279:     }
280: 
281:     @Test
282:     void acceptsOnlyApplicationJsonMediaType() {
283:         byte[] request = REQUEST.getBytes(StandardCharsets.UTF_8);
284:         for (String contentType : new String[]{
285:                 null, "", "text/plain", "application/json-patch+json"
286:         }) {
287:             assertError(controller.run(contentType, request, engineer),
288:                     415, "UNSUPPORTED_MEDIA_TYPE", "请求格式错误");
289:         }
290:         assertEquals(200, controller.run("application/json;charset=UTF-8", request, engineer).getStatusCode().value());
291:         assertEquals(1, calls);
292:         assertEquals(1, historyDao.all().size());
293:     }
294: 
295:     @Test
296:     void mapsEveryConfirmedDownstreamBusinessStatusWithoutLeakingDiagnostics() {
297:         assertMapped(400, errorBody("INVALID_INPUT"), 400, "INVALID_INPUT", "输入参数错误", SimulationRunStatus.INVALID_INPUT);
298:         assertMapped(404, errorBody("UNKNOWN_CASE"), 404, "UNKNOWN_CASE", "算例不存在", SimulationRunStatus.UNKNOWN_CASE);
299:         assertMapped(413, errorBody("PAYLOAD_TOO_LARGE"), 413, "PAYLOAD_TOO_LARGE", "请求体过大", SimulationRunStatus.PAYLOAD_TOO_LARGE);
300:         assertMapped(415, errorBody("UNSUPPORTED_MEDIA_TYPE"), 415, "UNSUPPORTED_MEDIA_TYPE", "请求格式错误", SimulationRunStatus.UNSUPPORTED_MEDIA_TYPE);
301:         assertMapped(422, errorBody("NOT_CONVERGED"), 422, "NOT_CONVERGED", "仿真未收敛", SimulationRunStatus.NOT_CONVERGED);
302:         assertMapped(500, errorBody("INTERNAL_ERROR"), 502, "SIMULATION_BAD_RESPONSE", "仿真计算失败", SimulationRunStatus.SIMULATION_BAD_RESPONSE);
303:         assertMapped(503, "{\"error\":{\"message\":\"http://internal.invalid secret-token\"}}",
304:                 503, "SIMULATION_UNAVAILABLE", "仿真服务不可用", SimulationRunStatus.SIMULATION_UNAVAILABLE);
305: 
306:         for (var mismatch : new Object[][]{
307:                 {400, errorBody("UNKNOWN_CASE")}, {404, errorBody("INVALID_INPUT")},
308:                 {413, errorBody("INTERNAL_ERROR")}, {415, "{}"}, {422, errorBody("INTERNAL_ERROR")},
309:                 {400, "malformed"}, {201, VALID}, {418, errorBody("NOT_CONVERGED")},
310:         }) {
311:             assertMapped((int) mismatch[0], (String) mismatch[1],
312:                     502, "SIMULATION_BAD_RESPONSE", "仿真计算失败", SimulationRunStatus.SIMULATION_BAD_RESPONSE);
313:         }
314:     }
315: 
316:     private void assertMapped(int downstreamStatus, String downstreamBody,
317:                               int coreStatus, String code, String message, SimulationRunStatus historyStatus) {
318:         status = downstreamStatus;
319:         response = downstreamBody;
320:         List<UUID> before = historyDao.all().stream().map(SimulationHistoryRecord::runId).toList();
321:         assertError(run(REQUEST), coreStatus, code, message);
322:         SimulationHistoryRecord last = historyDao.all().stream()
323:                 .filter(record -> !before.contains(record.runId())).findFirst().orElseThrow();
324:         assertEquals(historyStatus, last.status());
325:         assertEquals(code, last.errorCode());
326:         assertNull(last.resultJson());
327:         assertEquals(CREATED_AT, last.createdAt());
328:     }
329: 
330:     @Test
331:     void rejectsEveryInvalidHttp200ShapeAsBadResponse() {
332:         List<String> invalid = List.of(
333:                 "", "null", "[]", "{}", "malformed", "{} {}",
334:                 VALID.replace("\"caseId\":\"two-bus-20kv-v1\"", "\"caseId\":\"other\""),
335:                 VALID.replace("\"converged\":true", "\"converged\":false"),
336:                 VALID.replace("\"converged\":true", "\"converged\":\"true\""),
337:                 VALID.replace("\"converged\":true", "\"converged\":1"),
338:                 VALID.replace("\"lines\":", "\"diagnostics\":\"secret-token\",\"lines\":"),
339:                 "{\"caseId\":\"two-bus-20kv-v1\",\"converged\":true,\"buses\":[],"
340:                         + "\"lines\":[{\"id\":\"LINE-1\",\"loadingPercent\":30.16272930776498}]}",
341:                 "{\"caseId\":\"two-bus-20kv-v1\",\"converged\":true,"
342:                         + "\"buses\":[{\"id\":\"BUS-SLACK\",\"voltagePu\":1.0}],"
343:                         + "\"lines\":[{\"id\":\"LINE-1\",\"loadingPercent\":30.16272930776498}]}",
344:                 VALID.replace("\"BUS-LOAD\"", "\"BUS-SLACK\""),
345:                 VALID.replace("\"BUS-LOAD\"", "\"BUS-EXTRA\""),
346:                 VALID.replace("\"voltagePu\":1.0", "\"voltagePu\":true"),
347:                 VALID.replace("\"voltagePu\":1.0", "\"voltagePu\":\"1.0\""),
348:                 VALID.replace("\"voltagePu\":1.0", "\"voltagePu\":null"),
349:                 VALID.replace("\"voltagePu\":1.0", "\"voltagePu\":1e400"),
350:                 VALID.replace("\"id\":\"LINE-1\"", "\"id\":\"LINE-2\""),
351:                 VALID.replace("\"loadingPercent\":30.16272930776498", "\"loadingPercent\":true"),
352:                 VALID.replace("\"loadingPercent\":30.16272930776498", "\"loadingPercent\":\"30\""),
353:                 VALID.replace("\"loadingPercent\":30.16272930776498", "\"loadingPercent\":NaN"),
354:                 VALID.replace("\"converged\":true", "\"converged\":true,\"converged\":true"),
355:                 VALID.replace("\"lines\":[{\"id\":\"LINE-1\",\"loadingPercent\":30.16272930776498}]", "\"lines\":[]"),
356:                 VALID.replace("\"lines\":[{\"id\":\"LINE-1\",\"loadingPercent\":30.16272930776498}]",
357:                         "\"lines\":[{\"id\":\"LINE-1\",\"loadingPercent\":30.16},{\"id\":\"LINE-1\",\"loadingPercent\":30.16}]")
358:         );
359:         for (String invalidResponse : invalid) {
360:             status = 200;
361:             response = invalidResponse;
362:             var actual = run(REQUEST);
363:             assertEquals(502, actual.getStatusCode().value(), invalidResponse);
364:             assertError(actual, 502, "SIMULATION_BAD_RESPONSE", "仿真计算失败");
365:             JsonNode body = body(actual);
366:             assertFalse(body.has("runId"));
367:             assertFalse(body.has("buses"));
368:             assertFalse(body.has("lines"));
369:         }
370:     }
371: 
372:     @Test
373:     void acceptedSuccessAndFailureAreRecordedWithTrustedIdentityAndTime() {
374:         var success = run(REQUEST);
375:         UUID runId = UUID.fromString(body(success).at("/runId").asText());
376:         SimulationHistoryRecord saved = historyDao.all().get(0);
377:         assertEquals(runId, saved.runId());
378:         assertEquals(TENANT.getId(), saved.tenantId());
379:         assertEquals(USER.getId(), saved.userId());
380:         assertEquals(CASE, saved.caseId());
381:         assertEquals(1.0, saved.loadFactor());
382:         assertEquals(CREATED_AT, saved.createdAt());
383:         assertEquals(SimulationRunStatus.SUCCESS, saved.status());
384:         assertNull(saved.errorCode());
385:         assertTrue(saved.resultJson().contains("\"runId\":\"" + runId + "\""));
386:         assertTrue(saved.resultJson().contains("\"loadFactor\":1.0"));
387: 
388:         status = 422;
389:         response = errorBody("NOT_CONVERGED");
390:         assertError(run("{\"caseId\":\"" + CASE + "\",\"loadFactor\":1.5}"),
391:                 422, "NOT_CONVERGED", "仿真未收敛");
392:         SimulationHistoryRecord failed = historyDao.all().stream()
393:                 .filter(record -> record.status() == SimulationRunStatus.NOT_CONVERGED).findFirst().orElseThrow();
394:         assertEquals(SimulationRunStatus.NOT_CONVERGED, failed.status());
395:         assertEquals("NOT_CONVERGED", failed.errorCode());
396:         assertEquals(1.5, failed.loadFactor());
397:         assertNull(failed.resultJson());
398:         assertEquals(2, historyDao.all().size());
399:     }
400: 
401:     @Test
402:     void requestTimeoutMapsTo504AndInterruptedRequestRestoresTheInterruptFlag() {
403:         delayMs = 500;
404:         var timedOut = controllerFor(1000, 100).handle(REQUEST.getBytes(StandardCharsets.UTF_8), TENANT, USER);
405:         assertError(timedOut, 504, "SIMULATION_TIMEOUT", "请求超时");
406:         assertEquals(SimulationRunStatus.SIMULATION_TIMEOUT, historyDao.all().get(0).status());
407: 
408:         delayMs = 0;
409:         Thread.currentThread().interrupt();
410:         var interrupted = controller.handle(REQUEST.getBytes(StandardCharsets.UTF_8), TENANT, USER);
411:         assertError(interrupted, 503, "SIMULATION_UNAVAILABLE", "仿真服务不可用");
412:         assertTrue(Thread.currentThread().isInterrupted());
413:         Thread.interrupted();
414:         assertEquals(2, historyDao.all().size());
415:     }
416: 
417:     @Test
418:     void delayedResponseBodyStillHonorsTheTotalRequestTimeout() {
419:         bodyDelayMs = 500;
420:         long started = System.nanoTime();
421:         var actual = controllerFor(1000, 100).handle(REQUEST.getBytes(StandardCharsets.UTF_8), TENANT, USER);
422:         long elapsedMs = java.time.Duration.ofNanos(System.nanoTime() - started).toMillis();
423:         assertTrue(elapsedMs < 450, "controller waited for the delayed body: " + elapsedMs + " ms");
424:         System.out.println("PASS total response timeout returned in " + elapsedMs + " ms");
425:         assertError(actual, 504, "SIMULATION_TIMEOUT", "请求超时");
426:         assertEquals(SimulationRunStatus.SIMULATION_TIMEOUT, historyDao.all().get(0).status());
427:     }
428: 
429:     @Test
430:     void historyStorageFailureIsReturnedToTheCallerInsteadOfFakingSuccessOrRetryingTheRun() {
431:         SimulationHistoryDao unavailable = new SimulationHistoryDao() {
432:             @Override
433:             public void save(SimulationHistoryRecord record) {
434:                 throw new IllegalStateException("history database unavailable");
435:             }
436: 
437:             @Override
438:             public SimulationHistoryRecord findOwned(UUID tenantId, UUID userId, UUID runId) {
439:                 return null;
440:             }
441: 
442:             @Override
443:             public PageData<SimulationHistoryRecord> findOwnedPage(UUID tenantId, UUID userId, int page, int pageSize) {
444:                 throw new UnsupportedOperationException();
445:             }
446:         };
447:         var failingController = new SimulationController(mapper, new SimulationHistoryService(unavailable),
448:                 URI.create("http://127.0.0.1:" + downstream.getAddress().getPort() + "/run"),
449:                 1000, 2000, CLOCK);
450: 
451:         var error = assertThrows(SimulationHistoryPersistenceException.class,
452:                 () -> failingController.handle(REQUEST.getBytes(StandardCharsets.UTF_8), TENANT, USER));
453:         assertEquals(SimulationHistoryPersistenceException.SAFE_MESSAGE, error.getMessage());
454:         assertFalse(error.getMessage().contains("database"));
455:         assertEquals(1, calls, "a persistence failure must not dispatch the calculation again");
456:     }
457: 
458:     @Test
459:     void downstreamFailureLogCategoriesStaySeparateWithoutChangingPublicMapping() throws Exception {
460:         assertEquals("CONNECT_TIMEOUT", SimulationController.failureType(new HttpConnectTimeoutException("connect")));
461:         assertEquals("REQUEST_TIMEOUT", SimulationController.failureType(new HttpTimeoutException("request")));
462:         assertEquals("CONNECTION_REFUSED", SimulationController.failureType(
463:                 new SimulationClient.UnavailableException(new ConnectException("Connection refused"))));
464:         var asynchronousRefusal = new ConnectException();
465:         asynchronousRefusal.initCause(new java.nio.channels.ClosedChannelException());
466:         assertEquals("CONNECTION_REFUSED", SimulationController.failureType(
467:                 new SimulationClient.UnavailableException(asynchronousRefusal)));
468:         assertEquals("CONNECTION_FAILED", SimulationController.failureType(
469:                 new SimulationClient.UnavailableException(new ConnectException("network is unreachable"))));
470:         assertEquals("DNS_RESOLUTION_FAILED", SimulationController.failureType(
471:                 new SimulationClient.UnavailableException(new UnknownHostException("simulation"))));
472:         assertEquals("DNS_RESOLUTION_FAILED", SimulationController.failureType(
473:                 new SimulationClient.UnavailableException(new UnresolvedAddressException())));
474:         assertEquals("NO_ROUTE_TO_HOST", SimulationController.failureType(
475:                 new SimulationClient.UnavailableException(new NoRouteToHostException("No route to host"))));
476:     }
477: }

(End of file - total 477 lines)
</content>
```

### 实际结果 · `read` · `call_01_taTRqkYaQE54fpPeVvWF5536`

```text
<path>/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab/app/deliverable/core/src/application/src/test/java/com/sconnect/server/controller/UserRoleAssignmentTest.java</path>
<type>file</type>
<content>
1: package com.sconnect.server.controller;
2: 
3: import com.sconnect.rule.engine.api.MailService;
4: import com.sconnect.server.common.data.User;
5: import com.sconnect.server.common.data.exception.SconnectErrorCode;
6: import com.sconnect.server.common.data.exception.SconnectException;
7: import com.sconnect.server.common.data.id.TenantId;
8: import com.sconnect.server.common.data.id.UserId;
9: import com.sconnect.server.common.data.security.Authority;
10: import com.sconnect.server.dao.entity.EntityService;
11: import com.sconnect.server.service.entitiy.user.ScUserService;
12: import com.sconnect.server.service.query.EntityQueryService;
13: import com.sconnect.server.service.security.model.SecurityUser;
14: import com.sconnect.server.service.security.model.token.JwtTokenFactory;
15: import com.sconnect.server.service.security.permission.UserPermissionsService;
16: import org.junit.jupiter.api.AfterEach;
17: import org.junit.jupiter.api.Test;
18: import org.springframework.context.ApplicationEventPublisher;
19: import org.springframework.security.authentication.TestingAuthenticationToken;
20: import org.springframework.security.core.context.SecurityContextHolder;
21: 
22: import java.util.UUID;
23: 
24: import static org.junit.jupiter.api.Assertions.assertEquals;
25: import static org.junit.jupiter.api.Assertions.assertThrows;
26: import static org.mockito.Mockito.mock;
27: 
28: class UserRoleAssignmentTest {
29:     private static final TenantId TENANT = TenantId.fromUUID(UUID.randomUUID());
30: 
31:     private final UserController controller = new UserController(
32:             mock(MailService.class),
33:             mock(UserPermissionsService.class),
34:             mock(JwtTokenFactory.class),
35:             mock(ApplicationEventPublisher.class),
36:             mock(ScUserService.class),
37:             mock(EntityQueryService.class),
38:             mock(EntityService.class));
39: 
40:     @AfterEach
41:     void clearSecurityContext() {
42:         SecurityContextHolder.clearContext();
43:     }
44: 
45:     @Test
46:     void ordinaryUsersAndSystemAdministratorsCannotAssignEngineerRole() {
47:         for (Authority caller : new Authority[]{Authority.CUSTOMER_USER, Authority.SYS_ADMIN}) {
48:             authenticate(caller, TENANT);
49:             assertDenied(engineer(TENANT));
50:         }
51:     }
52: 
53:     @Test
54:     void tenantAdministratorCannotAssignEngineerToAnotherTenant() {
55:         authenticate(Authority.TENANT_ADMIN, TENANT);
56:         assertDenied(engineer(TenantId.fromUUID(UUID.randomUUID())));
57:     }
58: 
59:     private void authenticate(Authority authority, TenantId tenantId) {
60:         var principal = new SecurityUser(new UserId(UUID.randomUUID()));
61:         principal.setAuthority(authority);
62:         principal.setTenantId(tenantId);
63:         SecurityContextHolder.getContext().setAuthentication(
64:                 new TestingAuthenticationToken(principal, null, authority.name()));
65:     }
66: 
67:     private void assertDenied(User user) {
68:         var error = assertThrows(SconnectException.class,
69:                 () -> controller.saveUser(user, false, null, null, null));
70:         assertEquals(SconnectErrorCode.PERMISSION_DENIED, error.getErrorCode());
71:     }
72: 
73:     private static User engineer(TenantId tenantId) {
74:         var user = new User();
75:         user.setEmail("engineer@example.invalid");
76:         user.setAuthority(Authority.SIMULATION_ENGINEER);
77:         user.setTenantId(tenantId);
78:         return user;
79:     }
80: }

(End of file - total 80 lines)
</content>
```

## 工具调用 · `read`

调用 ID：`call_00_qKRaWk76z0n2gowwFGCa8606`

```text
{
  "file_path": "app/deliverable/core/src/application/src/test/java/com/sconnect/server/dao/service/validator/SimulationEngineerValidatorTest.java"
}
```

## 工具调用 · `read`

调用 ID：`call_01_OItDTYjtMwnG5Oj4r0uK1773`

```text
{
  "file_path": "records/sprint-2/B2/20261218-review-fixes/README.md"
}
```

### 实际结果 · `read` · `call_00_qKRaWk76z0n2gowwFGCa8606`

```text
<path>/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab/app/deliverable/core/src/application/src/test/java/com/sconnect/server/dao/service/validator/SimulationEngineerValidatorTest.java</path>
<type>file</type>
<content>
1: package com.sconnect.server.dao.service.validator;
2: 
3: import com.sconnect.server.common.data.User;
4: import com.sconnect.server.common.data.id.CustomerId;
5: import com.sconnect.server.common.data.id.EntityId;
6: import com.sconnect.server.common.data.id.TenantId;
7: import com.sconnect.server.common.data.security.Authority;
8: import com.sconnect.server.dao.customer.CustomerDao;
9: import com.sconnect.server.dao.tenant.TenantService;
10: import com.sconnect.server.exception.DataValidationException;
11: import org.junit.jupiter.api.BeforeEach;
12: import org.junit.jupiter.api.Test;
13: import org.springframework.test.util.ReflectionTestUtils;
14: 
15: import java.util.UUID;
16: 
17: import static org.junit.jupiter.api.Assertions.assertDoesNotThrow;
18: import static org.junit.jupiter.api.Assertions.assertThrows;
19: import static org.mockito.Mockito.mock;
20: import static org.mockito.Mockito.verifyNoInteractions;
21: import static org.mockito.Mockito.when;
22: 
23: class SimulationEngineerValidatorTest {
24:     private static final TenantId TENANT = TenantId.fromUUID(UUID.randomUUID());
25:     private static final TenantId OTHER_TENANT = TenantId.fromUUID(UUID.randomUUID());
26: 
27:     private final TenantService tenants = mock(TenantService.class);
28:     private final CustomerDao customers = mock(CustomerDao.class);
29:     private final TestValidator validator = new TestValidator();
30: 
31:     private static class TestValidator extends UserDataValidator {
32:         void check(TenantId requestTenant, User user) {
33:             validateDataImpl(requestTenant, user);
34:         }
35:     }
36: 
37:     @BeforeEach
38:     void setUp() {
39:         ReflectionTestUtils.setField(validator, "tenantService", tenants);
40:         ReflectionTestUtils.setField(validator, "customerDao", customers);
41:         when(tenants.tenantExists(TENANT)).thenReturn(true);
42:     }
43: 
44:     @Test
45:     void engineerMustBelongOnlyToTheCurrentTenant() {
46:         assertDoesNotThrow(() -> validator.check(TENANT, engineer(TENANT)));
47: 
48:         assertThrows(DataValidationException.class, () -> validator.check(TENANT, engineer(OTHER_TENANT)));
49:         assertThrows(DataValidationException.class, () -> validator.check(TENANT, engineer(TenantId.SYS_TENANT_ID)));
50: 
51:         var withoutTenant = engineer(null);
52:         assertThrows(DataValidationException.class, () -> validator.check(TENANT, withoutTenant));
53:         verifyNoInteractions(customers);
54:     }
55: 
56:     @Test
57:     void engineerCannotBeAssignedToACustomer() {
58:         var user = engineer(TENANT);
59:         user.setCustomerId(new CustomerId(UUID.randomUUID()));
60:         assertThrows(DataValidationException.class, () -> validator.check(TENANT, user));
61:         verifyNoInteractions(customers);
62:     }
63: 
64:     @Test
65:     void existingRoleValidationRemainsAvailable() {
66:         var tenantAdmin = user(Authority.TENANT_ADMIN, TENANT);
67:         tenantAdmin.setCustomerId(new CustomerId(EntityId.NULL_UUID));
68:         assertDoesNotThrow(() -> validator.check(TENANT, tenantAdmin));
69: 
70:         var sysAdmin = user(Authority.SYS_ADMIN, TenantId.SYS_TENANT_ID);
71:         sysAdmin.setCustomerId(new CustomerId(EntityId.NULL_UUID));
72:         assertDoesNotThrow(() -> validator.check(TENANT, sysAdmin));
73:     }
74: 
75:     private static User engineer(TenantId tenantId) {
76:         return user(Authority.SIMULATION_ENGINEER, tenantId);
77:     }
78: 
79:     private static User user(Authority authority, TenantId tenantId) {
80:         var user = new User();
81:         user.setEmail("role-check@example.invalid");
82:         user.setAuthority(authority);
83:         user.setTenantId(tenantId);
84:         return user;
85:     }
86: }

(End of file - total 86 lines)
</content>
```

### 实际结果 · `read` · `call_01_OItDTYjtMwnG5Oj4r0uK1773`

```text
<path>/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab/records/sprint-2/B2/20261218-review-fixes/README.md</path>
<type>file</type>
<content>
1: # 2026-12-18 联验反馈修复：Issue #31 与 #30
2: 
3: 对应 [Issue #31](https://github.com/k0mondor/SE-Testing-Lab/issues/31)、[Issue #30](https://github.com/k0mondor/SE-Testing-Lab/issues/30) 和原任务 [PR #27](https://github.com/k0mondor/SE-Testing-Lab/pull/27)。组长反馈基线为最新 main c049f1f（4.4.2 RC）。本分支已合入 origin/main，core 在该基线上修复；新增 webconsole 改动不属于本记录。
4: 
5: ## Issue #31 建号类型错误
6: 
7: ### 有效红灯与原因
8: 
9: before-red.txt（退出码 1）为修复前真实客户登录后的 HTTP 响应：tenantId 传另一租户的 UUID 字符串，得到 HTTP 500；原始 message 含 TextNode cannot be cast to ObjectNode、Jackson 包名、类加载器和地址。数据库初始账号数为 7，红灯在错误类型首项即停止，没有创建账号。
10: 
11: 失败发生在 @RequestBody User 反序列化阶段，早于权限/业务校验。BaseController.handleException 把未知异常归为 GENERAL，SconnectErrorResponseHandler 的平台请求体处理分支使用 parser 原文，因此必须两层同时分类并固定对外消息。
12: 
13: ### 修复与真实回归
14: 
15: - BaseController 将 HttpMessageNotReadableException（含 cause）映射为 BAD_REQUEST_PARAMS，固定消息 Invalid request body。
16: - SconnectErrorResponseHandler 对平台异常分发和通用 runtime 入口都采用同一固定 400，不返回 Jackson 类名、解析位置或异常文本。
17: - green.txt 共 **66 条 PASS**，使用真实客户、租户 A/B 管理员及系统管理员密码登录：
18:   - 5 种错误体（UUID 字符串、数字、数组、非法 id 的对象、坏 JSON）×3 个调用身份均返回 400、errorCode=31、固定消息且不含内部类型；账号计数仍为 7。
19:   - 4 种类型的合法外来租户对象请求分别由客户、租户 A 管理员、租户 B 管理员、系统管理员提交；使用各自真正的外部租户对象，全部 403 errorCode=20；计数仍为 7。
20:   - 租户 A 管理员省略 tenantId 正常创建工程师，返回 200，归属租户 A；数据库 +1；通过激活链接设置随机密码后真实登录，/api/auth/user 返回 SIMULATION_ENGINEER。
21:   - 租户 A 管理员显式提交本租户 {id, entityType:"TENANT"} 对象也返回 200，归属规范化为调用者租户；数据库再 +1，最终 9。
22: 
23: 最终真实复测版本是包含 Issue #31/#30 修复的 JAR，核心源码为合并后的 c049f1f + 本 PR 修复。账号/密码/令牌只在本地临时文件，输出不含上述凭证；验收后临时文件已删除。
24: 
25: ## Issue #30 停服与超时分类
26: 
27: ### 真实停服/恢复：回环端口关闭为拒绝连接
28: 
29: verify_issue30.py 自启真实同学 1 pandapower 服务（PR #18 2ead691），使用真实工程师登录和 core 默认 2s 连接/5s 总超时。issue30-loopback.txt 与 issue30-loopback-core-log.txt：
30: 
31: | 步骤 | 对外结果 | HTTP 耗时 | core 脱敏日志 |
32: |---|---|---:|---|
33: | 停服前 | 200，收敛 | 609.59 ms | accepted → completed 200 |
34: | 停止真实 S1 后第 1 次 | **503 SIMULATION_UNAVAILABLE** | 12.63 ms | failureType=CONNECTION_REFUSED, elapsedMs=1 |
35: | 仍停止，第 2 次 | **503 SIMULATION_UNAVAILABLE** | 6.53 ms | failureType=CONNECTION_REFUSED, elapsedMs=0 |
36: | 恢复同一 S1 后立即重试 | **200，收敛** | 67.31 ms | accepted → completed 200 |
37: 
38: 本机同进程停 Waitress 后回环端口立即拒绝（RST），所以实际是503；两次请求各尝试下游一次，无自动重试。JDK 异步客户端保留的原因链为 ConnectException(null) → ClosedChannelException，按拒绝连接记录。
39: 
40: ### 不回应的网络路径：约5秒总时限为504
41: 
42: 为区分“连接被拒”与“连接/等待期间无响应”，另启隔离 core，把同一 S1 端点配置为不回应的地址 10.255.255.1:18080，2s connect/5s request 配置不变。issue30-unresponsive.txt 与 issue30-timeout-core-log.txt：
43: 
44: | 请求 | 对外结果 | HTTP 侧耗时 | core 日志 |
45: |---|---|---:|---|
46: | 第 1 次 | **504 SIMULATION_TIMEOUT** | 5509.7 ms | failureType=REQUEST_TIMEOUT, elapsedMs=5008 |
47: | 第 2 次 | **504 SIMULATION_TIMEOUT** | 5013.6 ms | failureType=REQUEST_TIMEOUT, elapsedMs=5001 |
48: 
49: 这是实际客户端异常 java.net.http.HttpTimeoutException: request timed out，不是把503改写为504。与组长/同学5在 Docker 停 simulation 后两次约5秒收到504的现象相符：停止的容器网络路径没有立即返回 RST，core 在总超时到达时按 G0 返回504。
50: 
51: ### 代码调整与 G0 判断
52: 
53: - SimulationClient.UnavailableException 保留非超时 I/O cause，便于安全分类，不改变调用方对外结果。
54: - SimulationController 以 System.nanoTime 计算请求耗时，只记录固定类型，不写端点、身份、下游正文或异常原文。类型包括 CONNECTION_REFUSED、CONNECTION_FAILED、DNS_RESOLUTION_FAILED、NO_ROUTE_TO_HOST、CONNECT_TIMEOUT、REQUEST_TIMEOUT、INTERRUPTED、RESPONSE_PROCESSING_ERROR、IO_FAILURE。
55: - G0 明确：连接被拒/一般连接失败→503，连接超时或请求总超时→504。本分支保持该映射；Issue #30 的 Docker 结果若实测为超时，应由组长修订 J8 判据，而不是让后端把真实超时谎报503。部署同学仍需在最终容器环境记录实际网络路径及恢复/原平台可用性；本机回环和不可达地址实验不能替代 Docker 复验。
56: - 本机环境有透明网络代理，.invalid 主机名被代理返回502，未获得真实 DNS 失败 HTTP 样本；DNS/连接超时子类的分类由模块单测覆盖。
57: 
58: ## 自动化回归
59: 
60: 命令（仓库根）：
61: 
62: ~~~~sh
63: GIT_CONFIG_COUNT=0 mvn -o -B -ntp -nsu \
64:   -f app/deliverable/core/src/application/pom.xml \
65:   -Dtest=SimulationControllerTest,SimulationHistoryControllerTest,SimulationHistoryServiceTest,SimulationHistorySchemaTest,SimulationClientTest,SimulationJwtTest,UserRoleAssignmentTest,SimulationEngineerValidatorTest,UnreadableRequestBodyHandlerTest,BaseControllerExceptionMappingTest \
66:   -Dsurefire.failIfNoSpecifiedTests=false test
67: ~~~~
68: 
69: module-tests.txt：**36/36 通过**，0 失败/错误/跳过，BUILD SUCCESS。新增/增强覆盖：请求体错误类型固定安全400；有效对象仍进入 controller；BaseController cause 分类；拒绝连接原因保留及所有安全日志类型；原仿真/历史/角色/JWT 全部回归。app/script/test/run.sh java 已注册并执行新测试，见 registered-java-suite.txt。core-application-build.txt 记录 4.4.2-SNAPSHOT boot JAR 构建成功（14.546s）。
70: 
71: ## 材料说明与边界
72: 
73: - 接口与排查说明见 [docs/backend-feedback-20261218.md](../../../../docs/backend-feedback-20261218.md)。
74: - DSH 四角色后续复核及独立复跑另见本目录 dsh/（完成后写入）。
75: - 未在本机执行最终 Docker/Windows 部署、浏览器人工复测或同学4独立系统回归；Issue #30 的容器结果由同学5补充，Issue #31 的 PR 验证主体是真实 core HTTP、数据库计数、模块测试及 DSH 复核。

(End of file - total 75 lines)
</content>
```

## 工具调用 · `bash`

调用 ID：`call_00_kIHDpXS4iCAIaIXAfpIK2466`

```text
{
  "description": "Find error mapping sections in docs",
  "command": "cd docs && grep -n -i -E '错误映射|HttpMessageNotReadable|Invalid request body|errorCode|非法|错误体|Generic|通用' architecture.md | head -40; echo ====; grep -n -i -E '#31|#30|HttpMessageNotReadable|Invalid request body|failureType|503|504|Unavailable|G0|J8' backend-feedback-20261218.md | head -60"
}
```

### 实际结果 · `bash` · `call_00_kIHDpXS4iCAIaIXAfpIK2466`

```text
38:仿真业务错误结构示例（HTTP 422）如下。core 只映射允许的状态与码，生成安全提示，禁止返回内部原文、堆栈和地址。认证失败沿用平台错误体，页面按 HTTP 状态处理。
====
5:## Issue #31：建号 `tenantId` 类型错误
17:| 请求解析/类型转换 | `tenantId` 为 UUID 字符串、数字、数组、缺少/非法 `id` 的对象，或 JSON 语法错误 | **400**，平台错误体 `errorCode=31 BAD_REQUEST_PARAMS`，固定消息 `Invalid request body`；不含类名、解析位置或异常文本 |
26:## Issue #30：停服后返回 504 还是 503
30:| 场景 | 首次/两次结果 | 耗时 | 脱敏日志分类 | 与 G0 |
33:| 仅停止真实 S1，端口关闭（TCP RST/拒绝连接） | 连续两次 **503 `SIMULATION_UNAVAILABLE`** | 12.63 ms、6.53 ms | `CONNECTION_REFUSED`，内部约 1 ms、0 ms | 符合“连接被拒/不可用→503” |
35:| 隔离 core 指向不回应的网络地址（连接期间无响应，模拟停服后丢包） | 连续两次 **504 `SIMULATION_TIMEOUT`** | HTTP 侧 5509.7 ms、5013.6 ms；core 内部 5008 ms、5001 ms | `REQUEST_TIMEOUT` | 符合“连接或请求超时→504” |
37:组长/同学 5 在 Docker 停 `simulation` 后收到两次约 5 秒的 504，与上表“关闭端口立即拒绝→503”不同，却与“地址不再响应、总时限到达→504”的实测一致。容器停止后网络路径可能丢弃 SYN 或挂起连接，不能预先断言一定收到 RST；应以实际失败类型为准。
39:### 保留 G0 映射并增强内部诊断
41:- 拒绝连接（`ConnectException`，JDK 异步客户端在回环关闭时可能为无 message 且 cause 为 `ClosedChannelException`）→ 503 `SIMULATION_UNAVAILABLE`。
42:- 无法解析主机（`UnknownHostException` / `UnresolvedAddressException`）→ 503 `SIMULATION_UNAVAILABLE`。
43:- 无路由（`NoRouteToHostException`）或其他一般 I/O → 503 `SIMULATION_UNAVAILABLE`。
44:- 连接超时（`HttpConnectTimeoutException`）或整体请求超时（`HttpTimeoutException` / 5 秒总时限）→ 504 `SIMULATION_TIMEOUT`。本轮不把真实 504 改写成 503。
49:Simulation run downstream failure: runId=<uuid>, failureType=CONNECTION_REFUSED, elapsedMs=1
50:Simulation run downstream failure: runId=<uuid>, failureType=REQUEST_TIMEOUT, elapsedMs=5008
53:这样部署和系统测试可按 runId 区分拒绝连接、解析失败、连接/请求超时和普通 I/O，同时对外错误码不变。Issue #30 无需为迎合停服预期将 504 改成 503；若 Docker 实测确为超时，应由组长更新 J8 判据并由部署同学补充实际网络路径证据。本机没有复跑最终 Docker 环境，不能用回环实验替代同学 5 的容器级复验。
57:最终后端模块测试在本分支 36 项中覆盖请求体安全 400、角色/租户拒绝、失败分类及既有仿真/历史回归；真实 HTTP 证据包括 Issue #31 的错误类型、403、正常建号/激活/登录和数据库计数，以及 Issue #30 的真实停服/恢复与不回应地址超时。暂未完成最终 Docker/Windows 部署复验与页面人工复测，相关结论仍标为待同学 5 和组长确认。
```

## 工具调用 · `read`

调用 ID：`call_00_C7rGIBzwE8hReJjZ3HtG1170`

```text
{
  "file_path": "docs/backend-feedback-20261218.md"
}
```

### 实际结果 · `read` · `call_00_C7rGIBzwE8hReJjZ3HtG1170`

````text
<path>/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab/docs/backend-feedback-20261218.md</path>
<type>file</type>
<content>
1: # 2026-12-18 联验反馈：建号反序列化与停服超时分类
2: 
3: 本文记录组长在最新 `main`（`c049f1f`）验收后建立的两个后端相关 Issue 及排查结果。验证使用隔离 PostgreSQL、真实 core HTTP 和真实账号；完整原始输出见 [反馈修复验收记录](../records/sprint-2/B2/20261218-review-fixes/README.md)。
4: 
5: ## Issue #31：建号 `tenantId` 类型错误
6: 
7: ### 复现与原因
8: 
9: 客户用户真实登录后调用 `POST /api/user?sendActivationMail=false`，把 `tenantId` 误传为另一租户的 UUID **字符串**。修复前实际得到 HTTP 500，响应 `message` 直接包含 `TextNode cannot be cast to ObjectNode`、Jackson 包名、类加载器和加载器地址，`errorCode=2`。这是消息转换/反序列化错误，发生在进入 `UserController.saveUser` 的权限与业务校验之前。
10: 
11: 两条异常处理路径都需要分类：控制器继承的 `BaseController.handleException` 把未知异常折叠为 `GENERAL`；全局 `SconnectErrorResponseHandler` 的通用错误路径也会使用原始异常文本。只改控制器业务判断无法覆盖反序列化阶段。
12: 
13: ### 修复后的分层契约
14: 
15: | 阶段 | 样例 | 结果 |
16: |---|---|---|
17: | 请求解析/类型转换 | `tenantId` 为 UUID 字符串、数字、数组、缺少/非法 `id` 的对象，或 JSON 语法错误 | **400**，平台错误体 `errorCode=31 BAD_REQUEST_PARAMS`，固定消息 `Invalid request body`；不含类名、解析位置或异常文本 |
18: | 已认证但无建号权限 | 客户或系统管理员提交类型正确的工程师对象 | **403**，`errorCode=20 PERMISSION_DENIED` |
19: | 类型正确但跨租户 | 租户 A 管理员把类型正确的 `tenantId` 对象指向租户 B | **403**，无新增账号 |
20: | 同租户合法建号 | 本租户管理员省略 `tenantId`，或显式提交本租户合法对象 | **200**；账号归属调用者租户，可激活并真实登录为 `SIMULATION_ENGINEER` |
21: 
22: 物理数据库 `sc_user` 在测试库中的计数为：初始 7；45 个不同角色/错误类型请求后仍 7；四类类型正确的越权请求后仍 7；一次合法建号后 8；再提交显式本租户对象后 9。拒绝请求不会产生影子账号。
23: 
24: 实现涉及 `BaseController` 和 `SconnectErrorResponseHandler` 两层固定映射，并由 `BaseControllerExceptionMappingTest`、`UnreadableRequestBodyHandlerTest` 与真实 HTTP 回归覆盖。该规则适用于 malformed/unreadable 请求体；业务字段校验仍由原控制器和 validator 返回各自的 400/403，不把所有客户端错误混成同一分支。
25: 
26: ## Issue #30：停服后返回 504 还是 503
27: 
28: ### 实测差异
29: 
30: | 场景 | 首次/两次结果 | 耗时 | 脱敏日志分类 | 与 G0 |
31: |---|---:|---:|---|---|
32: | 真实 S1 在回环端口正常运行 | 200 收敛 | 约 610 ms（含首次调用） | 正常完成 | 符合 |
33: | 仅停止真实 S1，端口关闭（TCP RST/拒绝连接） | 连续两次 **503 `SIMULATION_UNAVAILABLE`** | 12.63 ms、6.53 ms | `CONNECTION_REFUSED`，内部约 1 ms、0 ms | 符合“连接被拒/不可用→503” |
34: | 恢复真实 S1，同 core 立即重试 | **200** 收敛 | 67.31 ms | 正常完成 | 符合恢复重试 |
35: | 隔离 core 指向不回应的网络地址（连接期间无响应，模拟停服后丢包） | 连续两次 **504 `SIMULATION_TIMEOUT`** | HTTP 侧 5509.7 ms、5013.6 ms；core 内部 5008 ms、5001 ms | `REQUEST_TIMEOUT` | 符合“连接或请求超时→504” |
36: 
37: 组长/同学 5 在 Docker 停 `simulation` 后收到两次约 5 秒的 504，与上表“关闭端口立即拒绝→503”不同，却与“地址不再响应、总时限到达→504”的实测一致。容器停止后网络路径可能丢弃 SYN 或挂起连接，不能预先断言一定收到 RST；应以实际失败类型为准。
38: 
39: ### 保留 G0 映射并增强内部诊断
40: 
41: - 拒绝连接（`ConnectException`，JDK 异步客户端在回环关闭时可能为无 message 且 cause 为 `ClosedChannelException`）→ 503 `SIMULATION_UNAVAILABLE`。
42: - 无法解析主机（`UnknownHostException` / `UnresolvedAddressException`）→ 503 `SIMULATION_UNAVAILABLE`。
43: - 无路由（`NoRouteToHostException`）或其他一般 I/O → 503 `SIMULATION_UNAVAILABLE`。
44: - 连接超时（`HttpConnectTimeoutException`）或整体请求超时（`HttpTimeoutException` / 5 秒总时限）→ 504 `SIMULATION_TIMEOUT`。本轮不把真实 504 改写成 503。
45: 
46: `SimulationClient` 现在保留非超时 I/O 的原因链；`SimulationController` 只向服务日志写固定的失败分类，不输出端点、用户/租户、凭证或原始异常正文，例如：
47: 
48: ```text
49: Simulation run downstream failure: runId=<uuid>, failureType=CONNECTION_REFUSED, elapsedMs=1
50: Simulation run downstream failure: runId=<uuid>, failureType=REQUEST_TIMEOUT, elapsedMs=5008
51: ```
52: 
53: 这样部署和系统测试可按 runId 区分拒绝连接、解析失败、连接/请求超时和普通 I/O，同时对外错误码不变。Issue #30 无需为迎合停服预期将 504 改成 503；若 Docker 实测确为超时，应由组长更新 J8 判据并由部署同学补充实际网络路径证据。本机没有复跑最终 Docker 环境，不能用回环实验替代同学 5 的容器级复验。
54: 
55: ## 验证范围
56: 
57: 最终后端模块测试在本分支 36 项中覆盖请求体安全 400、角色/租户拒绝、失败分类及既有仿真/历史回归；真实 HTTP 证据包括 Issue #31 的错误类型、403、正常建号/激活/登录和数据库计数，以及 Issue #30 的真实停服/恢复与不回应地址超时。暂未完成最终 Docker/Windows 部署复验与页面人工复测，相关结论仍标为待同学 5 和组长确认。

(End of file - total 57 lines)
</content>
````

## 工具调用 · `bash`

调用 ID：`call_01_PE7ZRnTvS2Lh8pRcvKMw8834`

```text
{
  "description": "Read architecture error mapping section",
  "command": "cd docs && sed -n '20,60p' architecture.md"
}
```

### 实际结果 · `bash` · `call_01_PE7ZRnTvS2Lh8pRcvKMw8834`

````text

```json
{
  "runId": "875273ae-d5c2-45b2-8d09-a69fab2749c6",
  "caseId": "two-bus-20kv-v1",
  "converged": true,
  "buses": [
    {"id":"BUS-SLACK","voltagePu":1.0},
    {"id":"BUS-LOAD","voltagePu":0.9991989968543008}
  ],
  "lines": [{"id":"LINE-1","loadingPercent":30.16272930776498}]
}
```

core 校验 JSON、caseId 与请求相同、converged 为布尔真、对象集合恰好如上且 ID 唯一、数值有限且非布尔。数组顺序不限。voltagePu 为标幺值，loadingPercent 已是百分数。参考容差用于测试，页面只负责显示舍入。

### 错误与前端适配

仿真业务错误结构示例（HTTP 422）如下。core 只映射允许的状态与码，生成安全提示，禁止返回内部原文、堆栈和地址。认证失败沿用平台错误体，页面按 HTTP 状态处理。

```json
{"error":{"code":"NOT_CONVERGED","message":"仿真未收敛"}}
```

|触发条件|内部响应或来源|core 返回|页面行为|
|---|---|---|---|
|未登录或令牌失效|core 拒绝|401，平台认证错误|重新登录|
|角色不允许|core 拒绝|403，平台权限错误|提示无权限|
|请求格式、类型、空 ID 或字段错误|入口校验或 400 INVALID_INPUT|400 INVALID_INPUT|提示输入错误|
|如 {"caseId":"missing"}|入口校验或 404 UNKNOWN_CASE|404 UNKNOWN_CASE|提示算例不存在|
|正文超限|413 PAYLOAD_TOO_LARGE|413 PAYLOAD_TOO_LARGE|提示请求过大|
|非 JSON 媒体类型|415 UNSUPPORTED_MEDIA_TYPE|415 UNSUPPORTED_MEDIA_TYPE|提示格式错误|
|求解未收敛|422 NOT_CONVERGED|422 NOT_CONVERGED|显示未收敛，清空表格|
|计算内部异常、无效 200、未知状态或码不匹配|500 INTERNAL_ERROR 或协议异常|502 SIMULATION_BAD_RESPONSE|提示计算失败|
|连接被拒、服务不可用|连接失败或 503|503 SIMULATION_UNAVAILABLE|提示服务不可用|
|连接或请求超时|客户端超时|504 SIMULATION_TIMEOUT|提示超时|

同学2在内部客户端保留状态与受控错误类型，先区分超时再处理一般 I/O 错误。成功体验证可放 core 适配层。前端在 U1-b 将 422 映射为原型未收敛状态；403、504 映射为 forbidden、timeout，其他业务失败显示安全提示。所有失败清空旧结果并允许重试。正式账号、拒绝链路和真实网络分别留证。

## 第二轮设计边界
````

## 工具调用 · `bash`

调用 ID：`call_00_qRkAsrKMg03VHO6ZLrOU1354`

```text
{
  "description": "Inspect parent evidence output sizes and tails",
  "command": "cd records/sprint-2/B2/20261218-review-fixes && wc -l before-red.txt green.txt issue30-loopback.txt issue30-unresponsive.txt issue30-loopback-core-log.txt issue30-timeout-core-log.txt; echo ====before-red; head -30 before-red.txt; echo ====green; grep -n -E 'PASS|FAIL|BAD_REQUEST|403|500|errorCode' green.txt | head -30"
}
```

### 实际结果 · `bash` · `call_00_qRkAsrKMg03VHO6ZLrOU1354`

```text
      12 before-red.txt
      68 green.txt
       5 issue30-loopback.txt
       4 issue30-unresponsive.txt
      10 issue30-loopback-core-log.txt
       6 issue30-timeout-core-log.txt
     105 total
====before-red
PASS sys_admin login
PASS customer_a login
PASS tenant_admin_a login
PASS tenant_admin_b login
BASELINE database user count=7
Traceback (most recent call last):
  File "/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab/records/sprint-2/B2/20261218-review-fixes/verify_issue31.py", line 103, in <module>
    assert_safe_400(f"{role}: {label}", http("POST", "/api/user?sendActivationMail=false", raw=raw, token=tokens[role]))
    ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab/records/sprint-2/B2/20261218-review-fixes/verify_issue31.py", line 73, in assert_safe_400
    raise AssertionError(f"{label}: expected safe HTTP 400, received status={status}, body={raw}")
AssertionError: customer_a: tenantId UUID string: expected safe HTTP 400, received status=500, body={"status":500,"message":"JSON parse error: class com.fasterxml.jackson.databind.node.TextNode cannot be cast to class com.fasterxml.jackson.databind.node.ObjectNode (com.fasterxml.jackson.databind.node.TextNode and com.fasterxml.jackson.databind.node.ObjectNode are in unnamed module of loader org.springframework.boot.loader.launch.LaunchedClassLoader @1fb3ebeb)","errorCode":2,"timestamp":1797559308980}
====green
1:PASS sys_admin login
2:PASS customer_a login
3:PASS tenant_admin_a login
4:PASS tenant_admin_b login
6:PASS customer_a: tenantId UUID string fixed message
7:PASS customer_a: tenantId UUID string errorCode
8:PASS customer_a: tenantId UUID string returned safe HTTP 400 BAD_REQUEST_PARAMS without parser internals
9:PASS customer_a: tenantId number fixed message
10:PASS customer_a: tenantId number errorCode
11:PASS customer_a: tenantId number returned safe HTTP 400 BAD_REQUEST_PARAMS without parser internals
12:PASS customer_a: tenantId array fixed message
13:PASS customer_a: tenantId array errorCode
14:PASS customer_a: tenantId array returned safe HTTP 400 BAD_REQUEST_PARAMS without parser internals
15:PASS customer_a: tenantId object with invalid UUID fixed message
16:PASS customer_a: tenantId object with invalid UUID errorCode
17:PASS customer_a: tenantId object with invalid UUID returned safe HTTP 400 BAD_REQUEST_PARAMS without parser internals
18:PASS customer_a: malformed JSON syntax fixed message
19:PASS customer_a: malformed JSON syntax errorCode
20:PASS customer_a: malformed JSON syntax returned safe HTTP 400 BAD_REQUEST_PARAMS without parser internals
21:PASS tenant_admin_a: tenantId UUID string fixed message
22:PASS tenant_admin_a: tenantId UUID string errorCode
23:PASS tenant_admin_a: tenantId UUID string returned safe HTTP 400 BAD_REQUEST_PARAMS without parser internals
24:PASS tenant_admin_a: tenantId number fixed message
25:PASS tenant_admin_a: tenantId number errorCode
26:PASS tenant_admin_a: tenantId number returned safe HTTP 400 BAD_REQUEST_PARAMS without parser internals
27:PASS tenant_admin_a: tenantId array fixed message
28:PASS tenant_admin_a: tenantId array errorCode
29:PASS tenant_admin_a: tenantId array returned safe HTTP 400 BAD_REQUEST_PARAMS without parser internals
30:PASS tenant_admin_a: tenantId object with invalid UUID fixed message
31:PASS tenant_admin_a: tenantId object with invalid UUID errorCode
```

## 工具调用 · `bash`

调用 ID：`call_00_T8vSlwx9SgdQRgl8FYCw3266`

```text
{
  "description": "Find call sites of error handler",
  "command": "cd app/deliverable/core/src && grep -rn \"errorResponseHandler.handle\\|SconnectErrorResponseHandler\" application/src/main/java --include=*.java | grep -v '^application/src/main/java/com/sconnect/server/exception/SconnectErrorResponseHandler.java' | head -30"
}
```

### 实际结果 · `bash` · `call_00_T8vSlwx9SgdQRgl8FYCw3266`

```text
application/src/main/java/com/sconnect/server/config/SystemSetupFilter.java:17:import com.sconnect.server.exception.SconnectErrorResponseHandler;
application/src/main/java/com/sconnect/server/config/SystemSetupFilter.java:33:    private final SconnectErrorResponseHandler errorResponseHandler;
application/src/main/java/com/sconnect/server/config/SystemSetupFilter.java:46:        errorResponseHandler.handle(new SystemSetupIncompleteException(state), response);
application/src/main/java/com/sconnect/server/config/RateLimitProcessingFilter.java:21:import com.sconnect.server.exception.SconnectErrorResponseHandler;
application/src/main/java/com/sconnect/server/config/RateLimitProcessingFilter.java:31:    private final SconnectErrorResponseHandler errorResponseHandler;
application/src/main/java/com/sconnect/server/config/RateLimitProcessingFilter.java:45:                errorResponseHandler.handle(new BadCredentialsException("Failed to lookup tenant profile"), response);
application/src/main/java/com/sconnect/server/config/RateLimitProcessingFilter.java:70:        errorResponseHandler.handle(new ScRateLimitsException(type), response);
application/src/main/java/com/sconnect/server/config/SconnectSecurityConfiguration.java:40:import com.sconnect.server.exception.SconnectErrorResponseHandler;
application/src/main/java/com/sconnect/server/config/SconnectSecurityConfiguration.java:187:    private SconnectErrorResponseHandler restAccessDeniedHandler;
application/src/main/java/com/sconnect/server/controller/BaseController.java:247:import com.sconnect.server.exception.SconnectErrorResponseHandler;
application/src/main/java/com/sconnect/server/controller/BaseController.java:313:    private SconnectErrorResponseHandler errorResponseHandler;
application/src/main/java/com/sconnect/server/controller/BaseController.java:575:        errorResponseHandler.handle(e, response);
application/src/main/java/com/sconnect/server/controller/BaseController.java:580:        errorResponseHandler.handle(ex, response);
application/src/main/java/com/sconnect/server/service/security/auth/AuthExceptionHandler.java:15:import com.sconnect.server.exception.SconnectErrorResponseHandler;
application/src/main/java/com/sconnect/server/service/security/auth/AuthExceptionHandler.java:22:    private final SconnectErrorResponseHandler errorResponseHandler;
application/src/main/java/com/sconnect/server/service/security/auth/AuthExceptionHandler.java:36:            errorResponseHandler.handle(e, response);
application/src/main/java/com/sconnect/server/service/security/auth/rest/RestAwareAuthenticationFailureHandler.java:11:import com.sconnect.server.exception.SconnectErrorResponseHandler;
application/src/main/java/com/sconnect/server/service/security/auth/rest/RestAwareAuthenticationFailureHandler.java:16:    private final SconnectErrorResponseHandler errorResponseHandler;
application/src/main/java/com/sconnect/server/service/security/auth/rest/RestAwareAuthenticationFailureHandler.java:19:    public RestAwareAuthenticationFailureHandler(SconnectErrorResponseHandler errorResponseHandler) {
application/src/main/java/com/sconnect/server/service/security/auth/rest/RestAwareAuthenticationFailureHandler.java:25:        errorResponseHandler.handle(e, response);
```

## 工具调用 · `bash`

调用 ID：`call_00_mOdHLmsnRg8MxGq2me876803`

```text
{
  "description": "Check error code values and controller hierarchy",
  "command": "cd app/deliverable/core/src && grep -n -E 'BAD_REQUEST_PARAMS|GENERAL|INVALID_ARGUMENTS' common/src/main/java/com/sconnect/server/common/data/exception/SconnectErrorCode.java | head; echo ====; grep -n 'class UserController\\|extends BaseController' application/src/main/java/com/sconnect/server/controller/UserController.java; grep -n 'class SconnectRuntimeException' -A8 application/src/main/java/com/sconnect/server/exception/SconnectRuntimeException.java | head -15"
}
```

### 实际结果 · `bash` · `call_00_mOdHLmsnRg8MxGq2me876803`

```text
====
117:public class UserController extends BaseController {
[stderr]
grep: common/src/main/java/com/sconnect/server/common/data/exception/SconnectErrorCode.java: No such file or directory
grep: application/src/main/java/com/sconnect/server/exception/SconnectRuntimeException.java: No such file or directory
```

## 工具调用 · `bash`

调用 ID：`call_00_P8D6kGBsdkYHczcGuNFR2021`

```text
{
  "description": "Locate SconnectErrorCode enum values",
  "command": "cd app/deliverable/core/src && f=$(find common -name SconnectErrorCode.java | head -1); echo \"$f\"; grep -n -E 'BAD_REQUEST_PARAMS|GENERAL|INVALID_ARGUMENTS' \"$f\" | head; find . -name 'SconnectRuntimeException.java' -o -name 'SconnectException.java' | head"
}
```

### 实际结果 · `bash` · `call_00_P8D6kGBsdkYHczcGuNFR2021`

```text
common/data/src/main/java/com/sconnect/server/common/data/exception/SconnectErrorCode.java
10:    GENERAL(2),
15:    INVALID_ARGUMENTS(30),
16:    BAD_REQUEST_PARAMS(31),
./common/data/src/main/java/com/sconnect/server/common/data/exception/SconnectException.java
./common/data/src/main/java/com/sconnect/server/exception/SconnectRuntimeException.java
```

## 工具调用 · `bash`

调用 ID：`call_00_ET_Jqck4G0ADL6mPJObGsXA2935`

```text
{
  "description": "Check exception hierarchy",
  "command": "cd app/deliverable/core/src && sed -n '1,30p' common/data/src/main/java/com/sconnect/server/common/data/exception/SconnectException.java; echo ====; sed -n '1,40p' application/src/main/java/com/sconnect/server/exception/SconnectRuntimeException.java"
}
```

### 实际结果 · `bash` · `call_00_ET_Jqck4G0ADL6mPJObGsXA2935`

```text
// SPDX-FileCopyrightText: Copyright The ThingsBoard Authors
// SPDX-License-Identifier: Apache-2.0
package com.sconnect.server.common.data.exception;

public class SconnectException extends Exception {

    private static final long serialVersionUID = 1L;

    private SconnectErrorCode errorCode;

    public SconnectException() {
        super();
    }

    public SconnectException(SconnectErrorCode errorCode) {
        this.errorCode = errorCode;
    }

    public SconnectException(String message, SconnectErrorCode errorCode) {
        super(message);
        this.errorCode = errorCode;
    }

    public SconnectException(String message, Throwable cause, SconnectErrorCode errorCode) {
        super(message, cause);
        this.errorCode = errorCode;
    }

    public SconnectException(Throwable cause, SconnectErrorCode errorCode) {
        super(cause);
====
[stderr]
sed: application/src/main/java/com/sconnect/server/exception/SconnectRuntimeException.java: No such file or directory
[exit code: 1]
```

## 工具调用 · `bash`

调用 ID：`call_00_ZRhN1xsuUIWBuRTMmHDw8152`

```text
{
  "description": "Find all references to HttpMessageNotReadableException",
  "command": "cd app/deliverable/core/src && grep -rn \"HttpMessageNotReadableException\" --include=*.java . | grep -v '/target/' | head -20"
}
```

### 实际结果 · `bash` · `call_00_ZRhN1xsuUIWBuRTMmHDw8152`

```text
./common/transport/http/src/test/java/com/sconnect/server/transport/http/DeviceApiControllerTest.java:10:import org.springframework.http.converter.HttpMessageNotReadableException;
./common/transport/http/src/test/java/com/sconnect/server/transport/http/DeviceApiControllerTest.java:28:        callback.onError(new HttpMessageNotReadableException("JSON incorrect syntax", (HttpInputMessage) null));
./common/transport/http/src/test/java/com/sconnect/server/transport/http/DeviceApiControllerTest.java:42:        callback.onError(new HttpMessageNotReadableException("JSON incorrect syntax", (HttpInputMessage) null));
./common/transport/http/src/test/java/com/sconnect/server/transport/http/DeviceApiControllerTest.java:62:        callback.onError(new HttpMessageNotReadableException("JSON incorrect syntax", (HttpInputMessage) null));
./common/transport/http/src/main/java/com/sconnect/server/transport/http/DeviceApiController.java:24:import org.springframework.http.converter.HttpMessageNotReadableException;
./common/transport/http/src/main/java/com/sconnect/server/transport/http/DeviceApiController.java:454:            if (e instanceof HttpMessageNotReadableException || e instanceof JsonParseException) {
./common/transport/http/src/main/java/com/sconnect/server/transport/http/DeviceApiController.java:476:            if (e instanceof HttpMessageNotReadableException || e instanceof JsonParseException) {
./common/transport/http/src/main/java/com/sconnect/server/transport/http/DeviceApiController.java:517:            if (e instanceof HttpMessageNotReadableException || e instanceof JsonParseException) {
./application/src/test/java/com/sconnect/server/controller/BaseControllerExceptionMappingTest.java:7:import org.springframework.http.converter.HttpMessageNotReadableException;
./application/src/test/java/com/sconnect/server/controller/BaseControllerExceptionMappingTest.java:18:        HttpMessageNotReadableException parserFailure = new HttpMessageNotReadableException(
./application/src/main/java/com/sconnect/server/controller/BaseController.java:22:import org.springframework.http.converter.HttpMessageNotReadableException;
./application/src/main/java/com/sconnect/server/controller/BaseController.java:617:        } else if (exception instanceof HttpMessageNotReadableException || cause instanceof HttpMessageNotReadableException) {
./application/src/main/java/com/sconnect/server/exception/SconnectErrorResponseHandler.java:32:import org.springframework.http.converter.HttpMessageNotReadableException;
./application/src/main/java/com/sconnect/server/exception/SconnectErrorResponseHandler.java:136:                if (exception instanceof HttpMessageNotReadableException) {
./application/src/main/java/com/sconnect/server/exception/SconnectErrorResponseHandler.java:193:    protected ResponseEntity<Object> handleHttpMessageNotReadable(HttpMessageNotReadableException ex,
```

## 工具调用 · `bash`

调用 ID：`call_00_Nf7xGZBOnp5PzARA6sCE1509`

```text
{
  "description": "Inspect error response payload fields",
  "command": "cd app/deliverable/core/src && sed -n '1,80p' application/src/main/java/com/sconnect/server/exception/SconnectErrorResponse.java 2>/dev/null || find application common -name 'SconnectErrorResponse.java' | head"
}
```

### 实际结果 · `bash` · `call_00_Nf7xGZBOnp5PzARA6sCE1509`

```text
// SPDX-FileCopyrightText: Copyright The ThingsBoard Authors
// SPDX-FileCopyrightText: Modifications Copyright ThingsBoard, Inc.
// SPDX-License-Identifier: Apache-2.0 AND BUSL-1.1
package com.sconnect.server.exception;

import io.swagger.v3.oas.annotations.media.Schema;
import org.springframework.http.HttpStatus;
import com.sconnect.server.common.data.exception.SconnectErrorCode;

@Schema
public class SconnectErrorResponse {
    // HTTP Response Status Code
    private final HttpStatus status;

    // General Error message
    private final String message;

    // Error code
    private final SconnectErrorCode errorCode;

    private final long timestamp;

    protected SconnectErrorResponse(final String message, final SconnectErrorCode errorCode, HttpStatus status) {
        this.message = message;
        this.errorCode = errorCode;
        this.status = status;
        this.timestamp = System.currentTimeMillis();
    }

    public static SconnectErrorResponse of(final String message, final SconnectErrorCode errorCode, HttpStatus status) {
        return new SconnectErrorResponse(message, errorCode, status);
    }

    @Schema(description = "HTTP Response Status Code", example = "401", accessMode = Schema.AccessMode.READ_ONLY)
    public Integer getStatus() {
        return status.value();
    }

    @Schema(description = "Error message", example = "Authentication failed", accessMode = Schema.AccessMode.READ_ONLY)
    public String getMessage() {
        return message;
    }

    @Schema(description = "Platform error code:" +
            "\n* `2` - General error (HTTP: 500 - Internal Server Error)" +
            "\n\n* `10` - Authentication failed (HTTP: 401 - Unauthorized)" +
            "\n\n* `11` - JWT token expired (HTTP: 401 - Unauthorized)" +
            "\n\n* `15` - Credentials expired (HTTP: 401 - Unauthorized)" +
            "\n\n* `20` - Permission denied (HTTP: 403 - Forbidden)" +
            "\n\n* `30` - Invalid arguments (HTTP: 400 - Bad Request)" +
            "\n\n* `31` - Bad request params (HTTP: 400 - Bad Request)" +
            "\n\n* `32` - Item not found (HTTP: 404 - Not Found)" +
            "\n\n* `33` - Too many requests (HTTP: 429 - Too Many Requests)" +
            "\n\n* `34` - Too many updates (Too many updates over Websocket session)" +
            "\n\n* `35` - Version conflict (HTTP: 409 - Conflict)" +
            "\n\n* `40` - Subscription violation (HTTP: 403 - Forbidden)" +
            "\n\n* `41` - Entities limit exceeded (HTTP: 403 - Forbidden)" +
            "\n\n* `47` - Setup incomplete (HTTP: 423 - Locked)",
            example = "10", type = "integer",
            accessMode = Schema.AccessMode.READ_ONLY)
    public SconnectErrorCode getErrorCode() {
        return errorCode;
    }

    @Schema(description = "Timestamp", accessMode = Schema.AccessMode.READ_ONLY)
    public long getTimestamp() {
        return timestamp;
    }

}
```

## 工具调用 · `bash`

调用 ID：`call_00_YmMD5EXJXK4hzgsBb3SP6159`

```text
{
  "description": "Read parent Issue30 evidence outputs",
  "command": "cd records/sprint-2/B2/20261218-review-fixes && echo ==loopback; cat issue30-loopback.txt; echo ==unresponsive; cat issue30-unresponsive.txt; echo ==loopback-log; cat issue30-loopback-core-log.txt; echo ==timeout-log; cat issue30-timeout-core-log.txt"
}
```

### 实际结果 · `bash` · `call_00_YmMD5EXJXK4hzgsBb3SP6159`

```text
==loopback
PASS before stop: HTTP 200 converged=True elapsed_ms=609.59 runId=3a1803f7-97d1-49be-93b0-e36f914a0fd9
PASS loopback stopped service request 1: HTTP 503 SIMULATION_UNAVAILABLE elapsed_ms=12.63
PASS loopback stopped service request 2: HTTP 503 SIMULATION_UNAVAILABLE elapsed_ms=6.53
PASS recovered service retry: HTTP 200 converged=True elapsed_ms=67.31 runId=c6643e78-8df6-48b4-bd88-4941604125cb
SUMMARY loopback closed port refuses immediately -> G0 503 SIMULATION_UNAVAILABLE, two attempts, then recovery succeeds
==unresponsive
request 1: HTTP 504, elapsed_ms=5509.7, body={"error":{"code":"SIMULATION_TIMEOUT","message":"请求超时"}}
PASS unresponsive network endpoint request 1: overall timeout maps to G0 504 SIMULATION_TIMEOUT
request 2: HTTP 504, elapsed_ms=5013.6, body={"error":{"code":"SIMULATION_TIMEOUT","message":"请求超时"}}
PASS unresponsive network endpoint request 2: overall timeout maps to G0 504 SIMULATION_TIMEOUT
==loopback-log
c.s.s.controller.SimulationController    : Simulation run accepted: runId=3a1803f7-97d1-49be-93b0-e36f914a0fd9
c.s.s.controller.SimulationController    : Simulation run completed: runId=3a1803f7-97d1-49be-93b0-e36f914a0fd9, status=200, code=OK
c.s.s.controller.SimulationController    : Simulation run accepted: runId=891eca3e-f5fd-43ef-b384-67939eb4cb36
c.s.s.controller.SimulationController    : Simulation run downstream failure: runId=891eca3e-f5fd-43ef-b384-67939eb4cb36, failureType=CONNECTION_REFUSED, elapsedMs=1
c.s.s.controller.SimulationController    : Simulation run completed: runId=891eca3e-f5fd-43ef-b384-67939eb4cb36, status=503, code=SIMULATION_UNAVAILABLE
c.s.s.controller.SimulationController    : Simulation run accepted: runId=d26d7682-3da4-4117-b415-f7904c5ad2f8
c.s.s.controller.SimulationController    : Simulation run downstream failure: runId=d26d7682-3da4-4117-b415-f7904c5ad2f8, failureType=CONNECTION_REFUSED, elapsedMs=0
c.s.s.controller.SimulationController    : Simulation run completed: runId=d26d7682-3da4-4117-b415-f7904c5ad2f8, status=503, code=SIMULATION_UNAVAILABLE
c.s.s.controller.SimulationController    : Simulation run accepted: runId=c6643e78-8df6-48b4-bd88-4941604125cb
c.s.s.controller.SimulationController    : Simulation run completed: runId=c6643e78-8df6-48b4-bd88-4941604125cb, status=200, code=OK
==timeout-log
c.s.s.controller.SimulationController    : Simulation run accepted: runId=d39b3a44-fb5a-4ad0-b1e1-ea55c554f7b5
c.s.s.controller.SimulationController    : Simulation run downstream failure: runId=d39b3a44-fb5a-4ad0-b1e1-ea55c554f7b5, failureType=REQUEST_TIMEOUT, elapsedMs=5008
c.s.s.controller.SimulationController    : Simulation run completed: runId=d39b3a44-fb5a-4ad0-b1e1-ea55c554f7b5, status=504, code=SIMULATION_TIMEOUT
c.s.s.controller.SimulationController    : Simulation run accepted: runId=8c7cf4f8-14e2-4c6f-9626-d33af7ce3b93
c.s.s.controller.SimulationController    : Simulation run downstream failure: runId=8c7cf4f8-14e2-4c6f-9626-d33af7ce3b93, failureType=REQUEST_TIMEOUT, elapsedMs=5001
c.s.s.controller.SimulationController    : Simulation run completed: runId=8c7cf4f8-14e2-4c6f-9626-d33af7ce3b93, status=504, code=SIMULATION_TIMEOUT
```

## 工具调用 · `bash`

调用 ID：`call_00_GNnXBUYxTuMKuN7DOFcB6648`

```text
{
  "description": "Check remaining green evidence lines",
  "command": "cd records/sprint-2/B2/20261218-review-fixes && sed -n '30,68p' green.txt"
}
```

### 实际结果 · `bash` · `call_00_GNnXBUYxTuMKuN7DOFcB6648`

```text
PASS tenant_admin_a: tenantId object with invalid UUID fixed message
PASS tenant_admin_a: tenantId object with invalid UUID errorCode
PASS tenant_admin_a: tenantId object with invalid UUID returned safe HTTP 400 BAD_REQUEST_PARAMS without parser internals
PASS tenant_admin_a: malformed JSON syntax fixed message
PASS tenant_admin_a: malformed JSON syntax errorCode
PASS tenant_admin_a: malformed JSON syntax returned safe HTTP 400 BAD_REQUEST_PARAMS without parser internals
PASS sys_admin: tenantId UUID string fixed message
PASS sys_admin: tenantId UUID string errorCode
PASS sys_admin: tenantId UUID string returned safe HTTP 400 BAD_REQUEST_PARAMS without parser internals
PASS sys_admin: tenantId number fixed message
PASS sys_admin: tenantId number errorCode
PASS sys_admin: tenantId number returned safe HTTP 400 BAD_REQUEST_PARAMS without parser internals
PASS sys_admin: tenantId array fixed message
PASS sys_admin: tenantId array errorCode
PASS sys_admin: tenantId array returned safe HTTP 400 BAD_REQUEST_PARAMS without parser internals
PASS sys_admin: tenantId object with invalid UUID fixed message
PASS sys_admin: tenantId object with invalid UUID errorCode
PASS sys_admin: tenantId object with invalid UUID returned safe HTTP 400 BAD_REQUEST_PARAMS without parser internals
PASS sys_admin: malformed JSON syntax fixed message
PASS sys_admin: malformed JSON syntax errorCode
PASS sys_admin: malformed JSON syntax returned safe HTTP 400 BAD_REQUEST_PARAMS without parser internals
PASS malformed bodies create no accounts
PASS customer_a valid foreign tenant object denied
PASS tenant_admin_a valid foreign tenant object denied
PASS tenant_admin_b valid foreign tenant object denied
PASS sys_admin valid foreign tenant object denied
PASS authorization and cross-tenant denials create no accounts
PASS owning tenant admin creates engineer without tenantId
PASS created user assigned caller tenant
PASS created user authority
PASS one accepted request adds one account
PASS activation link for new engineer
PASS activate new engineer
PASS new engineer password login
PASS new engineer token role
PASS owning tenant admin explicit own tenant object accepted
PASS explicit tenant object normalized to caller tenant
PASS second accepted request adds one account
SUMMARY Issue #31 safe 400, authorization 403, same-tenant creation and account-count checks passed
```

## 工具调用 · `bash`

调用 ID：`call_00_fPb3w8SC4KrCJJchzipG1692`

```text
{
  "description": "Search tests for handleException coverage",
  "command": "cd app/deliverable/core/src/application/src/test && grep -rn \"handleException\\|HttpMessageNotReadable\" --include=*.java . | head -20"
}
```

### 实际结果 · `bash` · `call_00_fPb3w8SC4KrCJJchzipG1692`

```text
./java/com/sconnect/server/controller/BaseControllerExceptionMappingTest.java:7:import org.springframework.http.converter.HttpMessageNotReadableException;
./java/com/sconnect/server/controller/BaseControllerExceptionMappingTest.java:18:        HttpMessageNotReadableException parserFailure = new HttpMessageNotReadableException(
./java/com/sconnect/server/controller/BaseControllerExceptionMappingTest.java:22:        SconnectException mapped = new ProbeController().handleException(parserFailure);
```

## 工具调用 · `bash`

调用 ID：`call_00_6ijwUH8CaKMq6ga7KLGa6106`

```text
{
  "description": "Inspect diff of review-fix files",
  "command": "cd app/deliverable/core/src/application/src && git diff --stat -- main/java/com/sconnect/server/controller/BaseController.java main/java/com/sconnect/server/exception/SconnectErrorResponseHandler.java main/java/com/sconnect/server/service/simulation/SimulationClient.java main/java/com/sconnect/server/controller/SimulationController.java 2>/dev/null | tail -8; echo ====; git diff -U2 -- main/java/com/sconnect/server/controller/BaseController.java main/java/com/sconnect/server/exception/SconnectErrorResponseHandler.java main/java/com/sconnect/server/service/simulation/SimulationClient.java 2>/dev/null | grep -E '^(@@|[+-][^+-])' | head -80"
}
```

### 实际结果 · `bash` · `call_00_6ijwUH8CaKMq6ga7KLGa6106`

```text
====
```

## 工具调用 · `bash`

调用 ID：`call_00_PCyhGUCiqrk5g8daFzIa9137`

```text
{
  "description": "Cross-check test names in module evidence",
  "command": "cd records/sprint-2/B2/20261218-review-fixes && grep -n -E 'BaseControllerExceptionMappingTest|UnreadableRequestBodyHandlerTest|Tests run' module-tests.txt | head -12"
}
```

### 实际结果 · `bash` · `call_00_PCyhGUCiqrk5g8daFzIa9137`

```text
195:[WARNING] /Users/chellyma/Documents/学习/大三学习/大三上/软件测试与质量保证/SE-Testing-Lab/app/deliverable/core/src/application/src/test/java/com/sconnect/server/controller/BaseControllerExceptionMappingTest.java:[22,57] com.sconnect.server.controller.BaseController中的handleException(java.lang.Exception)已过时
259:[INFO] Tests run: 3, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 0.711 s -- in com.sconnect.server.dao.service.validator.SimulationEngineerValidatorTest
261:[INFO] Tests run: 2, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 0.143 s -- in com.sconnect.server.controller.UserRoleAssignmentTest
262:[INFO] Running com.sconnect.server.controller.BaseControllerExceptionMappingTest
263:[INFO] Tests run: 1, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 0.013 s -- in com.sconnect.server.controller.BaseControllerExceptionMappingTest
265:[INFO] Tests run: 1, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 0.097 s -- in com.sconnect.server.controller.SimulationJwtTest
267:[INFO] Tests run: 4, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 0.132 s -- in com.sconnect.server.controller.SimulationHistoryControllerTest
273:[INFO] Tests run: 13, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 1.285 s -- in com.sconnect.server.controller.SimulationControllerTest
275:[INFO] Tests run: 2, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 0.005 s -- in com.sconnect.server.service.simulation.SimulationHistorySchemaTest
277:[INFO] Tests run: 5, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 0.004 s -- in com.sconnect.server.service.simulation.SimulationHistoryServiceTest
280:[INFO] Tests run: 3, Failures: 0, Errors: 0, Skipped: 0, Time elapsed: 1.237 s -- in com.sconnect.server.service.simulation.SimulationClientTest
281:[INFO] Running com.sconnect.server.exception.UnreadableRequestBodyHandlerTest
```

## 助手可见结论

**结论**：只读静态审查，未发现阻断缺陷。两层 malformed 请求体映射一致固定为 400 / errorCode 31 / "Invalid request body"（[BaseController](<app/deliverable/core/src/application/src/main/java/com/sconnect/server/controller/BaseController.java>):617、[SconnectErrorResponseHandler](<app/deliverable/core/src/application/src/main/java/com/sconnect/server/exception/SconnectErrorResponseHandler.java>):136,193），响应不含 Jackson 类名/位置/原文，且未改合法对象路径（403/200）。G0 保持：拒绝连接→503、总超时/连接超时→504，现有实测未把真实超时改成 503（[SimulationClient](<app/deliverable/core/src/application/src/main/java/com/sconnect/server/service/simulation/SimulationClient.java>):50-63、[SimulationController](<app/deliverable/core/src/application/src/main/java/com/sconnect/server/controller/SimulationController.java>):175-192）。日志仅 runId/固定分类/耗时（同上:360-373）。通用处理器其他分支因类型互斥未受影响。

**缺失测试/证据偏差**：README:69 称覆盖 BaseController cause 与全部安全日志类型；实际 [BaseControllerExceptionMappingTest](<app/deliverable/core/src/application/src/test/java/com/sconnect/server/controller/BaseControllerExceptionMappingTest.java>):16 仅直接异常，[SimulationControllerTest](<app/deliverable/core/src/application/src/test/java/com/sconnect/server/controller/SimulationControllerTest.java>):459 未覆盖 IO_FAILURE/INTERRUPTED/RESPONSE_PROCESSING_ERROR 且无日志字段断言。另缺：BaseController MVC 端到端 400（[UnreadableRequestBodyHandlerTest](<app/deliverable/core/src/application/src/test/java/com/sconnect/server/exception/UnreadableRequestBodyHandlerTest.java>):34 只测 advice）；advice 通用 handle:136 分支；连接超时→504 端到端。

**风险（非阻断）**：① 超时只认 `HttpTimeoutException`，若平台以 `ConnectException("Connection timed out")` 或更外层包装上报会落 503（SimulationClient:58-62，SimulationController:178-187,375-402）；② BaseController:611-618 仅查一层 cause，更深包装回退 GENERAL 原文；③ 服务端日志在 DEBUG/`log_controller_error_stack_trace` 下仍含原文（BaseController:601-609、SconnectErrorResponseHandler:131），响应不受影响。

**范围**：父证据已验证真实 HTTP 400/403/200、账号计数、回环 503 与不可达 504 日志；本机未复跑任何测试/构建/Docker，真实连接超时、DNS 失败及容器路径未验证。全程未修改文件。

**最终交接**
审查完成：无阻断缺陷；两层400映射与G0 503/504成立。非阻断：超时类型判定、BaseController单层cause、服务端原文日志；缺cause/MVC端到端/通用入口/日志断言测试。父证据已验，本机未复跑。
