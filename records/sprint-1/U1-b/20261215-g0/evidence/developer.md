# DSH 可见记录 · developer

会话 `cad9356f-5e47-4935-9e5d-c43c92e6076b`。来自 DSH 0.2.2-rc.5 本地持久化记录的可见投影。

## 任务输入

你是 developer 角色（developer），参与 U1-b 独立只读复核。任务根：[U1-b 工作目录]。

严格只读：不得创建、修改、删除任何文件，不得运行测试，不得进行 Git 操作或发送外部消息。

仅审查以下六个现有文件，针对接口、路由、会话认证与失败清理报告实际发现：
app/deliverable/webconsole/src/apps/console/src/api/console/simulation.ts
app/deliverable/webconsole/src/apps/console/router/routes/modules/simulation.ts
app/deliverable/webconsole/src/apps/console/store/auth.ts
app/deliverable/webconsole/src/apps/console/api/core/user.ts
app/deliverable/webconsole/src/apps/console/views/console/simulation/index.vue
app/deliverable/webconsole/src/apps/console/views/console/simulation/fixed-case.vue

（以上路径相对任务根，实际按任务根下 app/deliverable/webconsole/src/apps/console 定位；能精确匹配时无需扫描其余目录。）

核对基线：POST /api/simulation/run；固定 {caseId:"two-bus-20kv-v1"}；SIMULATION_ENGINEER；页面超时 10 秒；显示 runId、电压 6 位、负载率 4 位；401、403、422、503、504 及其他失败清除旧结果。只报告代码中确有依据的内容、缺口与风险，谨慎区分“看到了”和“未验证”。

不要读取 U1-b/README 或 types/simulation.ts，不运行测试，不重复其他角色工作。最终只返回 ≤100 字中文交接，附最关键的文件与行号；不落盘、不使用 runner。
Your final answer is delivered automatically if your parent is still online. Include the result and relevant evidence in that answer; the parent does not receive your full transcript, tool output, or reasoning. If your last action is a message to your parent, the completion notice omits your final answer; include the result and relevant evidence in that message.

## 工具调用 read

调用 ID `call_00_zGPut1WRBMjmC8yxi9em4241`

````text
{"file_path": "[U1-b 工作目录]/app/deliverable/webconsole/src/apps/console/src/api/console/simulation.ts"}
````

## 工具调用 read

调用 ID `call_01_uqUJRQJ91ha4xgo7KPnM3757`

````text
{"file_path": "[U1-b 工作目录]/app/deliverable/webconsole/src/apps/console/router/routes/modules/simulation.ts"}
````

## 工具调用 read

调用 ID `call_02_Cv9MSb3072DgsBSUHzh76963`

````text
{"file_path": "[U1-b 工作目录]/app/deliverable/webconsole/src/apps/console/store/auth.ts"}
````

## 工具调用 read

调用 ID `call_03_EjJVg7CtibyuzUa2rGHH5713`

````text
{"file_path": "[U1-b 工作目录]/app/deliverable/webconsole/src/apps/console/api/core/user.ts"}
````

## 工具调用 read

调用 ID `call_04_aNpjcbLVyp30fQSiivwk1589`

````text
{"file_path": "[U1-b 工作目录]/app/deliverable/webconsole/src/apps/console/views/console/simulation/index.vue"}
````

## 工具调用 read

调用 ID `call_05_slhC1fhZi9P5gpsSfpKK8166`

````text
{"file_path": "[U1-b 工作目录]/app/deliverable/webconsole/src/apps/console/views/console/simulation/fixed-case.vue"}
````

## 工具结果

调用 ID `call_00_zGPut1WRBMjmC8yxi9em4241`，错误状态 `false`。

````text
<path>[U1-b 工作目录]/app/deliverable/webconsole/src/apps/console/src/api/console/simulation.ts</path>
<type>file</type>
<content>
1: import type {
2:   SimulationResult,
3:   SimulationRun,
4:   SimulationRunError,
5: } from '#/types/simulation';
6:
7: import { requestClient } from '#/api/request';
8: import { FIXED_CASE_ID } from '#/types/simulation';
9:
10: const requestTimeout = 10_000;
11: const errorByStatus: Partial<Record<number, SimulationRunError>> = {
12:   400: 'invalidInput',
13:   401: 'loginRequired',
14:   403: 'forbidden',
15:   404: 'unknownCase',
16:   413: 'payloadTooLarge',
17:   415: 'unsupportedMediaType',
18:   503: 'unavailable',
19:   504: 'timeout',
20: };
21:
22: function isRecord(value: unknown): value is Record<string, unknown> {
23:   return !!value && typeof value === 'object' && !Array.isArray(value);
24: }
25:
26: function hasExpectedRows(
27:   value: unknown,
28:   ids: readonly string[],
29:   measurement: string,
30: ) {
31:   return (
32:     Array.isArray(value) &&
33:     value.length === ids.length &&
34:     ids.every((id) =>
35:       value.some(
36:         (row) =>
37:           isRecord(row) &&
38:           row.id === id &&
39:           typeof row[measurement] === 'number' &&
40:           Number.isFinite(row[measurement]),
41:       ),
42:     )
43:   );
44: }
45:
46: function isFixedCaseResult(value: unknown): value is SimulationResult {
47:   return (
48:     isRecord(value) &&
49:     value.caseId === FIXED_CASE_ID &&
50:     value.converged === true &&
51:     typeof value.runId === 'string' &&
52:     /^[\da-f]{8}-[\da-f]{4}-4[\da-f]{3}-[89ab][\da-f]{3}-[\da-f]{12}$/i.test(
53:       value.runId,
54:     ) &&
55:     hasExpectedRows(value.buses, ['BUS-SLACK', 'BUS-LOAD'], 'voltagePu') &&
56:     hasExpectedRows(value.lines, ['LINE-1'], 'loadingPercent')
57:   );
58: }
59:
60: export async function runFixedCase(signal: AbortSignal): Promise<SimulationRun> {
61:   const controller = new AbortController();
62:   const cancel = () => controller.abort();
63:   if (signal.aborted) return { error: 'failed' };
64:   signal.addEventListener('abort', cancel, { once: true });
65:
66:   let timer: ReturnType<typeof setTimeout> | undefined;
67:   // The page deadline also covers time spent refreshing an expired token.
68:   const deadline = new Promise<SimulationRun>((resolve) => {
69:     timer = setTimeout(() => {
70:       resolve({ error: 'timeout' });
71:       controller.abort();
72:     }, requestTimeout);
73:   });
74:
75:   try {
76:     const response = requestClient
77:       .post<{ data: unknown; status: number }>(
78:         '/simulation/run',
79:         { caseId: FIXED_CASE_ID },
80:         {
81:           responseReturn: 'raw',
82:           signal: controller.signal,
83:           skipErrorHandler: true,
84:           timeout: requestTimeout,
85:         },
86:       )
87:       .then(({ data, status }): SimulationRun =>
88:         status === 200 && isFixedCaseResult(data) ? data : { error: 'failed' },
89:       );
90:     return await Promise.race([response, deadline]);
91:   } catch (error: unknown) {
92:     const response = isRecord(error) ? error.response : undefined;
93:     const status = isRecord(response) ? response.status : undefined;
94:     if (status === 422 && isRecord(response)) {
95:       const data = response.data;
96:       if (
97:         isRecord(data) &&
98:         isRecord(data.error) &&
99:         data.error.code === 'NOT_CONVERGED'
100:       ) {
101:         return { buses: [], converged: false, lines: [] };
102:       }
103:     }
104:     if (typeof status === 'number') {
105:       return { error: errorByStatus[status] ?? 'failed' };
106:     }
107:     const timedOut =
108:       isRecord(error) &&
109:       (error.code === 'ECONNABORTED' || error.code === 'ETIMEDOUT');
110:     return { error: timedOut ? 'timeout' : 'failed' };
111:   } finally {
112:     clearTimeout(timer);
113:     signal.removeEventListener('abort', cancel);
114:   }
115: }

(End of file - total 115 lines)
</content>
````

## 工具结果

调用 ID `call_01_uqUJRQJ91ha4xgo7KPnM3757`，错误状态 `true`。

````text
Error: cannot read "[U1-b 工作目录]/app/deliverable/webconsole/src/apps/console/router/routes/modules/simulation.ts": not found
````

## 工具结果

调用 ID `call_02_Cv9MSb3072DgsBSUHzh76963`，错误状态 `true`。

````text
Error: cannot read "[U1-b 工作目录]/app/deliverable/webconsole/src/apps/console/store/auth.ts": not found
````

## 工具结果

调用 ID `call_03_EjJVg7CtibyuzUa2rGHH5713`，错误状态 `true`。

````text
Error: cannot read "[U1-b 工作目录]/app/deliverable/webconsole/src/apps/console/api/core/user.ts": not found
````

## 工具结果

调用 ID `call_04_aNpjcbLVyp30fQSiivwk1589`，错误状态 `true`。

````text
Error: cannot read "[U1-b 工作目录]/app/deliverable/webconsole/src/apps/console/views/console/simulation/index.vue": not found
````

## 工具结果

调用 ID `call_05_slhC1fhZi9P5gpsSfpKK8166`，错误状态 `true`。

````text
Error: cannot read "[U1-b 工作目录]/app/deliverable/webconsole/src/apps/console/views/console/simulation/fixed-case.vue": not found
````

## 工具调用 glob

调用 ID `call_00_zTrszUJX6AiUHdlOSZoH1156`

````text
{"pattern": "**/router/routes/modules/simulation.ts", "path": "[U1-b 工作目录]/app/deliverable/webconsole/src/apps/console"}
````

## 工具调用 glob

调用 ID `call_01_95YyWCZrhDKAeCZdYAsG7422`

````text
{"pattern": "**/store/auth.ts", "path": "[U1-b 工作目录]/app/deliverable/webconsole/src/apps/console"}
````

## 工具调用 glob

调用 ID `call_02_LL5NH2qrdWybS5uG4jOe4930`

````text
{"pattern": "**/api/core/user.ts", "path": "[U1-b 工作目录]/app/deliverable/webconsole/src/apps/console"}
````

## 工具调用 glob

调用 ID `call_03_HEHHO23RUhyDVFP7tEOx1828`

````text
{"pattern": "**/views/console/simulation/*.vue", "path": "[U1-b 工作目录]/app/deliverable/webconsole/src/apps/console"}
````

## 工具结果

调用 ID `call_00_zTrszUJX6AiUHdlOSZoH1156`，错误状态 `false`。

````text
app/deliverable/webconsole/src/apps/console/src/router/routes/modules/simulation.ts
````

## 工具结果

调用 ID `call_01_95YyWCZrhDKAeCZdYAsG7422`，错误状态 `false`。

````text
app/deliverable/webconsole/src/apps/console/src/store/auth.ts
````

## 工具结果

调用 ID `call_02_LL5NH2qrdWybS5uG4jOe4930`，错误状态 `false`。

````text
app/deliverable/webconsole/src/apps/console/src/api/core/user.ts
````

## 工具结果

调用 ID `call_03_HEHHO23RUhyDVFP7tEOx1828`，错误状态 `false`。

````text
app/deliverable/webconsole/src/apps/console/src/views/console/simulation/index.vue
app/deliverable/webconsole/src/apps/console/src/views/console/simulation/fixed-case.vue
````

## 工具调用 read

调用 ID `call_00_EtwlnhkNHDTRokNGz8nk8145`

````text
{"file_path": "[U1-b 工作目录]/app/deliverable/webconsole/src/apps/console/src/router/routes/modules/simulation.ts"}
````

## 工具调用 read

调用 ID `call_01_0cr9635f15oHpwyt0UH37079`

````text
{"file_path": "[U1-b 工作目录]/app/deliverable/webconsole/src/apps/console/src/store/auth.ts"}
````

## 工具调用 read

调用 ID `call_02_f21roqLI9vXXqSoQ606W4077`

````text
{"file_path": "[U1-b 工作目录]/app/deliverable/webconsole/src/apps/console/src/api/core/user.ts"}
````

## 工具调用 read

调用 ID `call_03_g4LQsK7Tx1LqVxqfM49l3417`

````text
{"file_path": "[U1-b 工作目录]/app/deliverable/webconsole/src/apps/console/src/views/console/simulation/index.vue"}
````

## 工具调用 read

调用 ID `call_04_tHbxcG5j7KOTZZUb1cSW9216`

````text
{"file_path": "[U1-b 工作目录]/app/deliverable/webconsole/src/apps/console/src/views/console/simulation/fixed-case.vue"}
````

## 工具结果

调用 ID `call_00_EtwlnhkNHDTRokNGz8nk8145`，错误状态 `false`。

````text
<path>[U1-b 工作目录]/app/deliverable/webconsole/src/apps/console/src/router/routes/modules/simulation.ts</path>
<type>file</type>
<content>
1: import type { RouteRecordRaw } from 'vue-router';
2:
3: import { Authority } from '#/enums';
4: import { $t } from '#/locales';
5: import { FIXED_CASE_PATH } from '#/types/simulation';
6:
7: const routes: RouteRecordRaw[] = [
8:   {
9:     name: 'SimulationFixedCase',
10:     path: FIXED_CASE_PATH,
11:     component: () => import('#/views/console/simulation/index.vue'),
12:     meta: {
13:       authority: [Authority.SIMULATION_ENGINEER],
14:       icon: 'lucide:activity',
15:       title: $t('console.simulation.fixedCase'),
16:     },
17:   },
18: ];
19:
20: export default routes;

(End of file - total 20 lines)
</content>
````

## 工具结果

调用 ID `call_01_0cr9635f15oHpwyt0UH37079`，错误状态 `false`。

````text
<path>[U1-b 工作目录]/app/deliverable/webconsole/src/apps/console/src/store/auth.ts</path>
<type>file</type>
<content>
1: import type { Recordable } from '@vben/types';
2:
3: import type { LoginResponse } from '#/api/console/auth';
4:
5: import { ref } from 'vue';
6: import { useRouter } from 'vue-router';
7:
8: import { LOGIN_PATH } from '@vben/constants';
9: import { loadLocaleMessages } from '@vben/locales';
10: import { updatePreferences } from '@vben/preferences';
11: import { resetAllStores, useAccessStore, useUserStore } from '@vben/stores';
12:
13: import { message, notification } from 'antdv-next';
14: import { defineStore } from 'pinia';
15:
16: import { getUserInfoApi } from '#/api';
17: import { loginApi, logoutApi } from '#/api/console/auth';
18: import { getUserToken } from '#/api/console/user';
19: import { Authority } from '#/enums';
20: import { $t } from '#/locales';
21: import { resetRoutes } from '#/router';
22: import { getLoginRedirect, getTokenClaims } from '#/utils/auth';
23:
24: import { useSystemStore } from './system';
25:
26: const loginAuthorities: readonly string[] = [
27:   Authority.CUSTOMER_USER,
28:   Authority.SIMULATION_ENGINEER,
29:   Authority.SYS_ADMIN,
30:   Authority.TENANT_ADMIN,
31: ];
32:
33: export const useAuthStore = defineStore('auth', () => {
34:   const accessStore = useAccessStore();
35:   const userStore = useUserStore();
36:   const router = useRouter();
37:   const loginLoading = ref(false);
38:   // 会话重置时递增；异步请求返回后比较版本，防止旧账号的响应覆盖新会话。
39:   const sessionVersion = ref(0);
40:   // 2FA 临时凭据，仅存内存，不写入正式登录令牌；认证完成或取消后清除。
41:   // PRE_VERIFICATION_TOKEN 表示待验证，MFA_CONFIGURATION_TOKEN 表示待绑定认证方式。
42:   const challenge = ref<{ token: string; scope: string }>();
43:
44:   async function fetchUserInfo() {
45:     const version = sessionVersion.value;
46:     const userInfo = await getUserInfoApi();
47:     if (version !== sessionVersion.value) {
48:       throw new Error('Session changed');
49:     }
50:     const lang = userInfo.scUser.additionalInfo?.lang;
51:     const browserLocale = navigator.language.toLowerCase().startsWith('zh')
52:       ? 'zh_CN'
53:       : 'en_US';
54:     const locale = lang === 'zh_CN' || lang === 'en_US' ? lang : browserLocale;
55:     await loadLocaleMessages(locale);
56:     if (version !== sessionVersion.value) {
57:       throw new Error('Session changed');
58:     }
59:     updatePreferences({ app: { locale } });
60:     await useSystemStore().loadSystemParams();
61:     if (version !== sessionVersion.value) {
62:       throw new Error('Session changed');
63:     }
64:     userStore.setUserInfo(userInfo);
65:     accessStore.setAccessCodes(userInfo.roles ?? []);
66:     return userInfo;
67:   }
68:
69:   /** 登录、账号激活与用户切换共用会话初始化，清理上一个用户的路由和缓存。 */
70:   async function loginWithToken(pair: LoginResponse) {
71:     const claims = getTokenClaims(pair.token);
72:     const scope = claims.scopes[0];
73:     const restricted =
74:       scope === 'PRE_VERIFICATION_TOKEN' || scope === 'MFA_CONFIGURATION_TOKEN';
75:     if (
76:       !scope ||
77:       claims.exp * 1000 <= Date.now() ||
78:       (pair.scope && pair.scope !== scope) ||
79:       (!restricted &&
80:         (!pair.refreshToken || !loginAuthorities.includes(scope)))
81:     )
82:       throw new Error($t('authentication.session.invalid'));
83:     resetRoutes();
84:     resetAllStores();
85:     if (restricted) {
86:       challenge.value = { token: pair.token, scope };
87:       return null;
88:     }
89:     const version = sessionVersion.value;
90:     loginLoading.value = true;
91:     try {
92:       accessStore.setAccessToken(pair.token);
93:       accessStore.setRefreshToken(pair.refreshToken ?? '');
94:       const userInfo = await fetchUserInfo();
95:       accessStore.setLoginExpired(false);
96:       return userInfo;
97:     } catch (error) {
98:       if (version === sessionVersion.value) {
99:         resetRoutes();
100:         resetAllStores();
101:       }
102:       throw error;
103:     } finally {
104:       if (version === sessionVersion.value) loginLoading.value = false;
105:     }
106:   }
107:
108:   async function completeLogin(pair: LoginResponse) {
109:     const expired = accessStore.loginExpired;
110:     const redirect = router.currentRoute.value.query.redirect;
111:     const userInfo = await loginWithToken(pair);
112:     if (!userInfo) {
113:       await router.replace({
114:         path: '/auth/two-factor',
115:         query: {
116:           redirect: typeof redirect === 'string' ? redirect : undefined,
117:         },
118:       });
119:       return;
120:     }
121:     await router.replace(
122:       getLoginRedirect(
123:         expired ? undefined : redirect,
124:         userInfo.homePath || '/home',
125:       ),
126:     );
127:     notification.success({
128:       title: $t('authentication.loginSuccess'),
129:       description: userInfo.realName,
130:     });
131:   }
132:
133:   async function authLogin(params: Recordable<any>) {
134:     if (loginLoading.value) return;
135:     const version = sessionVersion.value;
136:     loginLoading.value = true;
137:     try {
138:       const pair = await loginApi({
139:         username: params.username.trim(),
140:         password: params.password,
141:       });
142:       if (version !== sessionVersion.value) return;
143:       await completeLogin(pair);
144:     } catch (error: any) {
145:       if (!error.response && error.message !== 'Session changed')
146:         message.error(error.message || $t('authentication.session.invalid'));
147:     } finally {
148:       if (version === sessionVersion.value) loginLoading.value = false;
149:     }
150:   }
151:   async function logout(redirect = true, notifyServer = true) {
152:     const version = sessionVersion.value;
153:     const currentPath = router.currentRoute.value.fullPath;
154:     try {
155:       if (notifyServer && accessStore.accessToken) await logoutApi();
156:     } catch {
157:       /* Local logout must succeed even if the backend is unavailable. */
158:     }
159:     if (version !== sessionVersion.value) return;
160:     resetRoutes();
161:     resetAllStores();
162:     accessStore.setLoginExpired(false);
163:     await router.replace({
164:       path: LOGIN_PATH,
165:       query: redirect ? { redirect: encodeURIComponent(currentPath) } : {},
166:     });
167:   }
168:   async function userLogin(userId: string) {
169:     const version = sessionVersion.value;
170:     const pair = await getUserToken(userId);
171:     if (version !== sessionVersion.value) return;
172:     const userInfo = await loginWithToken(pair);
173:     await router.replace(
174:       userInfo ? userInfo.homePath || '/home' : '/auth/two-factor',
175:     );
176:   }
177:   return {
178:     $reset: () => {
179:       ++sessionVersion.value;
180:       challenge.value = undefined;
181:       loginLoading.value = false;
182:     },
183:     authLogin,
184:     challenge,
185:     completeLogin,
186:     fetchUserInfo,
187:     loginLoading,
188:     loginWithToken,
189:     logout,
190:     sessionVersion,
191:     userLogin,
192:   };
193: });

(End of file - total 193 lines)
</content>
````

## 工具结果

调用 ID `call_02_f21roqLI9vXXqSoQ606W4077`，错误状态 `false`。

````text
<path>[U1-b 工作目录]/app/deliverable/webconsole/src/apps/console/src/api/core/user.ts</path>
<type>file</type>
<content>
1: import type { UserInfo } from '@vben/types';
2:
3: import type { ScUser } from '#/types/console';
4:
5: import { requestClient } from '#/api/request';
6: import { Authority } from '#/enums';
7: import { FIXED_CASE_PATH } from '#/types/simulation';
8:
9: /** 携带 SConnect 原始用户实体的 UserInfo */
10: export type ScUserInfo = UserInfo & { scUser: ScUser };
11:
12: /**
13:  * 获取当前登录用户(GET /api/auth/user),并映射为 vben UserInfo
14:  */
15: export async function getUserInfoApi(): Promise<ScUserInfo> {
16:   const user = await requestClient.get<ScUser>('/auth/user');
17:   const realName =
18:     [user.firstName, user.lastName].filter(Boolean).join(' ') ||
19:     user.name ||
20:     user.email;
21:   return {
22:     avatar: user.additionalInfo?.avatar ?? '',
23:     desc: user.additionalInfo?.description ?? '',
24:     homePath:
25:       user.authority === Authority.SIMULATION_ENGINEER
26:         ? FIXED_CASE_PATH
27:         : '/home',
28:     realName,
29:     roles: [user.authority],
30:     scUser: user,
31:     token: '',
32:     userId: user.id?.id ?? '',
33:     username: user.email,
34:   };
35: }

(End of file - total 35 lines)
</content>
````

## 工具结果

调用 ID `call_03_g4LQsK7Tx1LqVxqfM49l3417`，错误状态 `false`。

````text
<path>[U1-b 工作目录]/app/deliverable/webconsole/src/apps/console/src/views/console/simulation/index.vue</path>
<type>file</type>
<content>
1: <script setup lang="ts">
2: import { runFixedCase } from '#/api/console/simulation';
3: import { useAuthStore } from '#/store';
4: import { FIXED_CASE_ID } from '#/types/simulation';
5:
6: import FixedCase from './fixed-case.vue';
7:
8: const authStore = useAuthStore();
9: </script>
10:
11: <template>
12:   <FixedCase
13:     :key="authStore.sessionVersion"
14:     :case-name="`固定两节点算例（${FIXED_CASE_ID}）`"
15:     :run-case="runFixedCase"
16:   />
17: </template>

(End of file - total 17 lines)
</content>
````

## 工具结果

调用 ID `call_04_tHbxcG5j7KOTZZUb1cSW9216`，错误状态 `false`。

````text
<path>[U1-b 工作目录]/app/deliverable/webconsole/src/apps/console/src/views/console/simulation/fixed-case.vue</path>
<type>file</type>
<content>
1: <script setup lang="ts">
2: import type {
3:   SimulationResult,
4:   SimulationRun,
5:   SimulationRunError,
6: } from '../../../types/simulation';
7:
8: import { computed, onScopeDispose, ref } from 'vue';
9:
10: import { Alert, Button, Card, Table } from 'antdv-next';
11:
12: const props = defineProps<{
13:   caseName: string;
14:   runCase: (signal: AbortSignal) => Promise<SimulationRun>;
15: }>();
16:
17: const busColumns = [
18:   { dataIndex: 'id', title: '节点' },
19:   { dataIndex: 'voltagePu', title: '电压（p.u.）' },
20: ];
21: const lineColumns = [
22:   { dataIndex: 'id', title: '线路' },
23:   { dataIndex: 'loadingPercent', title: '负载率（%）' },
24: ];
25: const errorMessages: Record<SimulationRunError, string> = {
26:   failed: '仿真运行失败，请重试。',
27:   forbidden: '当前账号没有运行仿真的权限。',
28:   invalidInput: '算例请求参数有误，请刷新页面后重试。',
29:   loginRequired: '登录已失效，请重新登录后运行仿真。',
30:   payloadTooLarge: '仿真请求过大，请刷新页面后重试。',
31:   timeout: '仿真请求超时，请重试。',
32:   unavailable: '仿真服务暂不可用，请稍后重试。',
33:   unknownCase: '该算例不可用，请联系小组维护人员。',
34:   unsupportedMediaType: '仿真请求格式有误，请刷新页面后重试。',
35: };
36:
37: const running = ref(false);
38: const result = ref<SimulationResult>();
39: const error = ref<SimulationRunError>();
40: const busRows = computed(() =>
41:   result.value?.buses.map(({ id, voltagePu }) => ({
42:     id,
43:     voltagePu: voltagePu.toFixed(6),
44:   })),
45: );
46: const lineRows = computed(() =>
47:   result.value?.lines.map(({ id, loadingPercent }) => ({
48:     id,
49:     loadingPercent: loadingPercent.toFixed(4),
50:   })),
51: );
52:
53: let activeRun: AbortController | undefined;
54: onScopeDispose(() => activeRun?.abort());
55:
56: async function handleRun() {
57:   if (running.value) return;
58:
59:   running.value = true;
60:   result.value = undefined;
61:   error.value = undefined;
62:
63:   const controller = new AbortController();
64:   activeRun = controller;
65:   try {
66:     const response = await props.runCase(controller.signal);
67:     if (controller.signal.aborted) return;
68:     if ('error' in response) {
69:       error.value = response.error;
70:     } else {
71:       result.value = response;
72:     }
73:   } catch {
74:     if (!controller.signal.aborted) error.value = 'failed';
75:   } finally {
76:     activeRun = undefined;
77:     running.value = false;
78:   }
79: }
80: </script>
81:
82: <template>
83:   <Card title="固定电网算例">
84:     <div class="fixed-case">
85:       <div>
86:         <p>{{ caseName }}</p>
87:         <Button
88:           type="primary"
89:           :disabled="running"
90:           :loading="running"
91:           @click="handleRun"
92:         >
93:           运行仿真
94:         </Button>
95:       </div>
96:
97:       <div aria-live="polite">
98:         <Alert v-if="running" message="正在运行仿真" type="info" show-icon />
99:         <Alert
100:           v-else-if="error"
101:           :message="errorMessages[error]"
102:           type="error"
103:           show-icon
104:         />
105:         <Alert
106:           v-else-if="result"
107:           :message="result.converged ? '仿真已收敛。' : '仿真未收敛。'"
108:           :type="result.converged ? 'success' : 'warning'"
109:           show-icon
110:         />
111:       </div>
112:
113:       <template v-if="result?.converged">
114:         <p v-if="result.runId" class="run-id">
115:           运行编号 <code>{{ result.runId }}</code>
116:         </p>
117:         <section aria-labelledby="simulation-node-voltages">
118:           <h2 id="simulation-node-voltages">节点电压</h2>
119:           <Table
120:             :columns="busColumns"
121:             :data-source="busRows"
122:             :pagination="false"
123:             row-key="id"
124:             size="small"
125:           />
126:         </section>
127:         <section aria-labelledby="simulation-line-loading">
128:           <h2 id="simulation-line-loading">线路负载率</h2>
129:           <Table
130:             :columns="lineColumns"
131:             :data-source="lineRows"
132:             :pagination="false"
133:             row-key="id"
134:             size="small"
135:           />
136:         </section>
137:       </template>
138:     </div>
139:   </Card>
140: </template>
141:
142: <style scoped>
143: .fixed-case {
144:   display: grid;
145:   gap: 16px;
146: }
147:
148: .run-id {
149:   margin: 0;
150:   overflow-wrap: anywhere;
151: }
152:
153: .fixed-case h2 {
154:   margin: 0 0 8px;
155:   font-size: 16px;
156:   font-weight: 600;
157: }
158: </style>

(End of file - total 158 lines)
</content>
````

## 可见回复

风险：`api/console/simulation.ts:78` 请求 `/simulation/run`，但 `/api` 前缀未验证；`:52` 中 runId 不是 UUIDv4 会判为 failed；`:94` 把 422 NOT_CONVERGED 当作未收敛结果而非失败；`fixed-case.vue:29` 中收到 401 只提示、不登出，`:59` 在运行前清旧结果。其余失败映射、10 秒超时、显示 6 位电压和 4 位负载率、runId 展示、路由 meta 限工程师已见；权限守卫、常量值、请求拦截器未验证。
