import assert from 'node:assert/strict';
import { readFile, writeFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { join } from 'node:path';

// U3-70-LATE-RESPONSE: same account, two SUCCESS history records A (two-bus) and B (three-bus).
// Normal control x3 (A fully rendered, then B) and out-of-order x3 (A's real 200 held, B clicked
// while A loads, B rendered, then A released). No list refresh, pagination, simulation or reload.
const { chromium } = createRequire(import.meta.url)(process.env.PLAYWRIGHT_PACKAGE || 'playwright');
const accounts = JSON.parse(await readFile(process.env.ACCOUNTS_FILE, 'utf8'));
const account = accounts.engineer_a1;
const base = process.env.U3_CONSOLE_URL;
const evidenceDir = process.env.U3_EVIDENCE_DIR;
assert.ok(account, 'engineer_a1 account is missing');
assert.ok(base, 'U3_CONSOLE_URL is missing');
assert.ok(evidenceDir, 'U3_EVIDENCE_DIR is missing');

const simulationPath = '/simulation/fixed-case';
const historyPath = '/api/simulation/history';
const runPath = '/api/simulation/run';
const TWO_BUS = 'two-bus-20kv-v1';
const THREE_BUS = 'three-bus-20kv-v1';
const ERROR_TEXTS = [
  '读取历史记录失败，请重试。',
  '当前账号没有查看仿真历史的权限。',
  '历史查询参数有误。',
  '登录已失效，请重新登录后查看仿真历史。',
  '历史记录不存在。',
  '历史查询超时，请重试。',
];
const NORMAL_ROUNDS = 3;
const OUT_OF_ORDER_ROUNDS = 3;
const MAX_ATTEMPTS_PER_SLOT = 3;
const pathOf = (url) => new URL(url).pathname;
const t0 = performance.now();
const now = () => Math.round((performance.now() - t0) * 10) / 10;
const round1 = (value) => Math.round(value * 10) / 10;
const formatTime = (value) => value.replace('T', ' ').slice(0, -1);

const browser = await chromium.launch({
  executablePath: process.env.PLAYWRIGHT_EXECUTABLE || undefined,
});
const page = await browser.newPage({ locale: 'zh-CN', viewport: { width: 1440, height: 2200 } });
page.setDefaultTimeout(20_000);

const action = (name) => page.getByRole('button', { name, exact: true });
const table = page.getByRole('table', { name: '仿真历史列表' });
const detailSection = page.getByRole('region', { name: '运行详情' });
const loadingDetail = page.getByText('正在加载运行详情', { exact: true });
const loadingList = page.getByText('正在加载仿真历史', { exact: true });
const timeoutDetail = page.getByText('历史查询超时，请重试。', { exact: true });
const retryDetail = action('重试详情');

// ---------------------------------------------------------------------------
// Small helpers
// ---------------------------------------------------------------------------
async function waitFor(predicate, timeoutMs, label = 'condition', interval = 20) {
  const deadline = performance.now() + timeoutMs;
  let lastError;
  while (performance.now() < deadline) {
    try {
      if (await predicate()) return true;
    } catch (error) {
      lastError = error;
    }
    await new Promise((resolve) => setTimeout(resolve, interval));
  }
  if (lastError) console.error('waitFor last error for ' + label + ':', lastError.message);
  return false;
}

function countOf(text, value) {
  if (!value) return 0;
  return text.split(value).length - 1;
}

async function login(uiAccount) {
  await page.goto(base + '/auth/login');
  await page.locator('input[name=username]').fill(uiAccount.email);
  await page.locator('input[name=password]').fill(uiAccount.password);
  const profile = page.waitForResponse((item) => pathOf(item.url()) === '/api/auth/user');
  await page.getByRole('button').filter({ hasText: '登录' }).click();
  const response = await profile;
  assert.equal(response.status(), 200);
  assert.equal((await response.json()).authority, uiAccount.authority);
  await page.getByRole('menuitem', { name: /固定电网仿真/ }).waitFor();
}

// Read-only real Core reads via API for stable expected A/B values (never logged).
let coreToken;
async function coreGet(pathname) {
  if (!coreToken) {
    const loginResponse = await fetch(base + '/api/auth/login', {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify({ username: account.email, password: account.password }),
    });
    assert.equal(loginResponse.status, 200, 'setup API login failed');
    const { token } = await loginResponse.json();
    assert.ok(token, 'setup API token missing');
    coreToken = token;
  }
  const response = await fetch(base + pathname, {
    headers: { authorization: 'Bearer ' + coreToken },
  });
  assert.equal(response.status, 200, 'setup Core read failed: ' + pathname.split('?')[0]);
  return response.json();
}
const fetchCoreList = () => coreGet(historyPath + '?page=0&pageSize=20');
const fetchCoreDetail = (runId) => coreGet(historyPath + '/' + runId);

function expectedBDetail(detail) {
  const buses = detail.result.buses;
  const lines = detail.result.lines;
  const row = (id, value) => [id, value];
  let topology = null;
  if (detail.caseId === THREE_BUS) {
    const nodeIds = ['BUS-SLACK', 'BUS-A', 'BUS-B'];
    const lineIds = ['LINE-1', 'LINE-2'];
    topology = [];
    nodeIds.forEach((nodeId, index) => {
      const bus = buses.find((item) => item.id === nodeId);
      topology.push(row(nodeId, bus.voltagePu.toFixed(6) + ' p.u.'));
      const lineId = lineIds[index];
      if (lineId) {
        const line = lines.find((item) => item.id === lineId);
        topology.push(row(lineId, line.loadingPercent.toFixed(4) + ' %'));
      }
    });
  }
  return {
    runId: detail.runId,
    caseId: detail.caseId,
    modelText: detail.loads ? '三节点 · 双负载' : '双节点 · ' + detail.loadFactor + ' 倍',
    timeText: formatTime(detail.createdAt),
    loadRows: detail.loads
      ? detail.loads.map((load) => ({
          key: load.busId,
          value: 'P = ' + load.pMw + ' MW，Q = ' + load.qMvar + ' Mvar',
        }))
      : [],
    loadFactorText: detail.loads ? null : String(detail.loadFactor),
    voltageRows: buses.map((bus) => row(bus.id, bus.voltagePu.toFixed(6))),
    lineRows: lines.map((line) => row(line.id, line.loadingPercent.toFixed(4))),
    topology,
  };
}

function fieldMapOf(entries) {
  const map = new Map();
  for (const entry of entries || []) map.set(entry.key, entry.value);
  return map;
}

async function readDetail() {
  const count = await detailSection.count();
  if (count === 0) {
    return {
      present: false,
      sectionCount: 0,
      visible: false,
      text: '',
      entries: [],
      tables: {},
      topology: null,
      hasLoading: false,
      errorAlertCount: 0,
      retryButton: false,
      closeButton: false,
    };
  }
  const state = await detailSection.first().evaluate((section) => {
    const entries = [];
    section.querySelectorAll('dl > dt').forEach((dt) => {
      const dd = dt.nextElementSibling;
      entries.push({ key: dt.textContent.trim(), value: dd ? dd.textContent.trim() : null });
    });
    const tables = {};
    section.querySelectorAll('table[aria-label]').forEach((tableElement) => {
      tables[tableElement.getAttribute('aria-label')] = [...tableElement.querySelectorAll('tbody tr')].map(
        (tr) => [...tr.querySelectorAll('td')].map((td) => td.textContent.trim()),
      );
    });
    const topology = section.querySelector('section[aria-label="三节点拓扑"]');
    return {
      text: section.innerText,
      entries,
      tables,
      topology: topology
        ? [...topology.querySelectorAll('li')].map((li) => [
            li.querySelector('strong')?.textContent.trim(),
            li.querySelector('span')?.textContent.trim(),
          ])
        : null,
      errorAlertCount: section.querySelectorAll('.ant-alert-error').length,
      retryButton: [...section.querySelectorAll('button')].some(
        (button) => button.textContent.trim() === '重试详情',
      ),
      closeButton: [...section.querySelectorAll('button')].some(
        (button) => button.textContent.trim() === '关闭详情',
      ),
    };
  });
  const visible = await detailSection.first().isVisible();
  return {
    present: true,
    sectionCount: count,
    visible,
    text: state.text,
    entries: state.entries,
    tables: state.tables,
    topology: state.topology,
    hasLoading: state.text.includes('正在加载运行详情'),
    errorAlertCount: state.errorAlertCount,
    retryButton: state.retryButton,
    closeButton: state.closeButton,
  };
}

async function readListRows() {
  if ((await table.count()) === 0) return [];
  return table.evaluate((tableElement) =>
    [...tableElement.querySelectorAll('tbody tr')].map((tr) =>
      [...tr.querySelectorAll('td')].map((td) => td.textContent.trim()),
    ),
  );
}

async function overlayCount() {
  return page.evaluate(() => {
    return [...document.querySelectorAll('.ant-modal-mask, .ant-drawer-mask')].filter((element) => {
      const rect = element.getBoundingClientRect();
      const style = getComputedStyle(element);
      return (
        rect.width > 0 &&
        rect.height > 0 &&
        style.display !== 'none' &&
        style.visibility !== 'hidden'
      );
    }).length;
  });
}

// ---------------------------------------------------------------------------
// Observations container (no credentials, headers, tokens or account e-mails)
// ---------------------------------------------------------------------------
const observations = {
  test: 'U3-70-LATE-RESPONSE',
  issue: 70,
  baseline: '77d23d4',
  pageUrl: base + simulationPath,
  account: 'engineer_a1',
  timebase:
    'all t / *At values are milliseconds of performance.now() relative to script start (monotonic)',
  plan: {
    normalControlRounds: NORMAL_ROUNDS,
    outOfOrderRounds: OUT_OF_ORDER_ROUNDS,
    maxAttemptsPerOutOfOrderSlot: MAX_ATTEMPTS_PER_SLOT,
    aMustBe: 'two-bus SUCCESS on history page 1 (prefer loadFactor != 1)',
    bMustBe: 'three-bus SUCCESS on history page 1 (prefer non-default loads)',
    hold:
      'only A detail URL is intercepted once; route.fetch() takes the real 200 and waits; B and list pass through',
  },
  selection: null,
  exclusiveCandidates: [],
  normalRounds: [],
  outOfOrderAttempts: [],
  outOfOrderRounds: [],
  screenshots: [],
  summary: null,
  updatedAt: null,
};

function buildSummary() {
  const counts = { 'A 已取消': 0, 'A 返回但被忽略': 0, 'A 覆盖 B': 0, '时序未验证': 0 };
  for (const attempt of observations.outOfOrderAttempts) {
    counts[attempt.classification] = (counts[attempt.classification] || 0) + 1;
  }
  const normalPassed = observations.normalRounds.filter((round) => round.passed).length;
  const selected = observations.outOfOrderRounds;
  const selectedPassed = selected.filter((round) => round.passed).length;
  return {
    normal: {
      required: NORMAL_ROUNDS,
      executed: observations.normalRounds.length,
      passed: normalPassed,
    },
    outOfOrder: {
      required: OUT_OF_ORDER_ROUNDS,
      selected: selected.length,
      validPassed: selectedPassed,
      attempts: observations.outOfOrderAttempts.length,
      retries: Math.max(0, observations.outOfOrderAttempts.length - selected.length),
      classificationCounts: counts,
    },
    defectClue:
      observations.normalRounds.some((round) => round.defectClue) ||
      observations.outOfOrderAttempts.some(
        (round) => round.classification === 'A 覆盖 B' || round.defectClue,
      ),
    allPassed:
      observations.normalRounds.length === NORMAL_ROUNDS &&
      normalPassed === NORMAL_ROUNDS &&
      selected.length === OUT_OF_ORDER_ROUNDS &&
      selectedPassed === OUT_OF_ORDER_ROUNDS,
  };
}

async function writeObservations() {
  observations.summary = buildSummary();
  observations.updatedAt = new Date().toISOString();
  await writeFile(join(evidenceDir, 'observations.json'), JSON.stringify(observations, null, 2));
}

async function saveScreenshot(name, round, kind) {
  const card = page.locator('.ant-card').filter({ hasText: '仿真历史' }).first();
  assert.equal(await card.count(), 1, 'history card not found for screenshot');
  // Bring the whole history card (list + detail) into the viewport from its top so the sticky
  // page header / notifications cannot overlap the captured element, then wait a beat.
  await page.evaluate(() => {
    const historyCard = [...document.querySelectorAll('.ant-card')].find((element) =>
      element.textContent.includes('仿真历史'),
    );
    let parent = historyCard?.parentElement;
    while (parent) {
      if (parent.scrollHeight > parent.clientHeight + 5) parent.scrollTop = 0;
      parent = parent.parentElement;
    }
    if (document.scrollingElement) document.scrollingElement.scrollTop = 0;
  });
  await page.waitForTimeout(350);
  assert.equal(
    await page.locator('.ant-notification-notice:visible').count(),
    0,
    'a notification is visible; refusing to screenshot account e-mail',
  );
  assert.equal(await page.getByText('登录成功').count(), 0, 'login-success text still present');
  const cardText = await card.innerText();
  assert.ok(!cardText.includes('@'), 'history card unexpectedly contains @ (possible e-mail); refusing screenshot');
  const box = await card.boundingBox();
  assert.ok(
    box && box.y >= 0 && box.y + box.height <= 2200 && box.x >= 0 && box.x + box.width <= 1440,
    'history card is not fully inside the viewport: ' + JSON.stringify(box),
  );
  await card.screenshot({ path: join(evidenceDir, name), timeout: 5000 });
  observations.screenshots.push({
    file: name,
    kind,
    round: round?.label ?? null,
    scope:
      '仿真历史 Card only (list + detail), scrolled to card top; page header and login notification excluded; no account e-mail',
    takenAt: now(),
  });
  await writeObservations();
}

// ---------------------------------------------------------------------------
// Browser-side network evidence: page events + CDP network events
// ---------------------------------------------------------------------------
let currentRound = null;
const globalInFlight = { A: 0, B: 0 };
const cdpMap = new Map();
let targetA = null;
let targetB = null;

function targetOf(rawUrl) {
  let url;
  try {
    url = new URL(rawUrl);
  } catch {
    return null;
  }
  if (url.pathname === targetA) return 'A';
  if (url.pathname === targetB) return 'B';
  if (url.pathname === historyPath) return 'LIST';
  if (url.pathname === runPath) return 'RUN';
  return null;
}

function pushEvent(round, source, event, target, extra = {}) {
  const entry = { t: now(), source, event, target, ...extra };
  round.timeline.push(entry);
  return entry;
}

function attachNetworkEvidence() {
  page.on('request', (request) => {
    const target = targetOf(request.url());
    if (!target) return;
    if (target === 'A' || target === 'B') globalInFlight[target]++;
    const round = currentRound;
    if (!round) return;
    pushEvent(round, 'page', 'request', target, {
      method: request.method(),
      resourceType: request.resourceType(),
    });
    if (target === 'A' || target === 'B') {
      round.counters.requests[target]++;
      round.counters.inFlight[target]++;
    } else if (target === 'LIST') {
      round.counters.listRequests++;
    } else if (target === 'RUN') {
      round.counters.runRequests++;
    }
  });
  page.on('response', (response) => {
    const target = targetOf(response.url());
    if (!target) return;
    const round = currentRound;
    if (!round) return;
    pushEvent(round, 'page', 'response', target, { status: response.status() });
    if (target === 'A' || target === 'B') round.counters.responses[target]++;
  });
  page.on('requestfinished', (request) => {
    const target = targetOf(request.url());
    if (!target) return;
    if (target === 'A' || target === 'B') globalInFlight[target] = Math.max(0, globalInFlight[target] - 1);
    const round = currentRound;
    if (!round) return;
    pushEvent(round, 'page', 'requestfinished', target, {});
    if (target === 'A' || target === 'B') {
      round.counters.finished[target]++;
      round.counters.inFlight[target] = Math.max(0, round.counters.inFlight[target] - 1);
    }
  });
  page.on('requestfailed', (request) => {
    const target = targetOf(request.url());
    if (!target) return;
    if (target === 'A' || target === 'B') globalInFlight[target] = Math.max(0, globalInFlight[target] - 1);
    const round = currentRound;
    if (!round) return;
    const errorText = request.failure()?.errorText ?? 'unknown';
    pushEvent(round, 'page', 'requestfailed', target, { errorText });
    if (target === 'A' || target === 'B') {
      round.counters.failed[target]++;
      round.counters.inFlight[target] = Math.max(0, round.counters.inFlight[target] - 1);
    }
  });
  page.on('framenavigated', (frame) => {
    const round = currentRound;
    if (!round || frame !== page.mainFrame()) return;
    round.counters.navigations++;
    pushEvent(round, 'page', 'framenavigated', 'PAGE', { urlPath: pathOf(frame.url()) });
  });
}

async function attachCdp() {
  const cdp = await page.context().newCDPSession(page);
  await cdp.send('Network.enable');
  cdp.on('Network.requestWillBeSent', (event) => {
    const target = targetOf(event.request.url);
    if (!target) return;
    const round = currentRound;
    if (!round) return;
    cdpMap.set(event.requestId, { target, round });
    pushEvent(round, 'cdp', 'requestWillBeSent', target, { requestId: event.requestId });
  });
  cdp.on('Network.responseReceived', (event) => {
    const info = cdpMap.get(event.requestId);
    if (!info) return;
    pushEvent(info.round, 'cdp', 'responseReceived', info.target, {
      requestId: event.requestId,
      status: event.response.status,
    });
  });
  cdp.on('Network.loadingFinished', (event) => {
    const info = cdpMap.get(event.requestId);
    if (!info) return;
    pushEvent(info.round, 'cdp', 'loadingFinished', info.target, { requestId: event.requestId });
    if (info.target === 'A' || info.target === 'B') {
      info.round.counters.cdpFinished[info.target]++;
    }
  });
  cdp.on('Network.loadingFailed', (event) => {
    const info = cdpMap.get(event.requestId);
    if (!info) return;
    pushEvent(info.round, 'cdp', 'loadingFailed', info.target, {
      requestId: event.requestId,
      errorText: event.errorText,
      canceled: !!event.canceled,
    });
    if (info.target === 'A' || info.target === 'B') {
      info.round.counters.cdpFailed[info.target]++;
      if (event.canceled || /ERR_ABORTED/.test(event.errorText || '')) {
        info.round.counters.cdpCanceled[info.target]++;
      }
    }
  });
}

// ---------------------------------------------------------------------------
// Setup: login, pick A/B from page 1 of engineer_a1, fetch real Core details
// ---------------------------------------------------------------------------
let A;
let B;
let detailPathA;
let detailPathB;
let buttonA;
let buttonB;
let exclusiveCandidates = [];

async function selectRecords() {
  await login(account);
  // Login may land on the simulation page by itself (the history list loads during that
  // auto-navigation, before a menu click). Otherwise open the page from the menu.
  const landed = await waitFor(
    async () =>
      pathOf(page.url()) === simulationPath ||
      (await page.getByRole('menuitem', { name: /固定电网仿真/ }).isVisible().catch(() => false)),
    8000,
    'post-login navigation',
  );
  assert.ok(landed, 'post-login navigation did not settle');
  if (pathOf(page.url()) !== simulationPath) {
    await page.getByRole('menuitem', { name: /固定电网仿真/ }).click();
    await page.waitForURL('**' + simulationPath);
  }
  await table.waitFor();
  assert.ok(
    await waitFor(async () => (await loadingList.count()) === 0, 8000, 'initial history list loaded'),
    'history list did not finish loading',
  );
  // The login-success notification shows the account e-mail; dismiss it before any evidence
  // capture (its text is never read or logged here).
  await waitFor(
    async () => (await page.locator('.ant-notification-notice').count()) > 0,
    2000,
    'login notification appears',
  ).catch(() => false);
  const noticeCount = await page.locator('.ant-notification-notice').count();
  if (noticeCount > 0) {
    const noticeClose = page.locator('.ant-notification-notice-close');
    assert.ok((await noticeClose.count()) > 0, 'login notification has no close button');
    await noticeClose.first().click();
    assert.ok(
      await waitFor(
        async () =>
          (await page.locator('.ant-notification-notice').count()) === 0 &&
          (await page.getByText('登录成功').count()) === 0,
        3000,
        'login notification dismissed',
      ),
      'login notification was not dismissed; refusing to continue with account e-mail visible',
    );
  }
  observations.loginNotificationDismissed = noticeCount > 0;
  // Real Core page 0 (UI page 1, pageSize=20). The UI table rows are verified below.
  const page1 = await fetchCoreList();
  assert.ok(Array.isArray(page1.data) && page1.data.length > 0, 'history page 1 is empty');
  assert.equal(page1.data.length, Math.min(20, page1.totalElements), 'history page size check');

  const twoBus = page1.data.filter((item) => item.caseId === TWO_BUS && item.status === 'SUCCESS');
  const threeBus = page1.data.filter(
    (item) => item.caseId === THREE_BUS && item.status === 'SUCCESS' && Array.isArray(item.loads),
  );
  const aItem = twoBus.find((item) => item.loadFactor !== 1) ?? twoBus[0];
  const isDefault = (item) => {
    const byBus = Object.fromEntries(item.loads.map((load) => [load.busId, load]));
    return (
      byBus['BUS-A']?.pMw === 1 &&
      byBus['BUS-A']?.qMvar === 0.3 &&
      byBus['BUS-B']?.pMw === 1 &&
      byBus['BUS-B']?.qMvar === 0.3
    );
  };
  const isBoundary = (item) => {
    const byBus = Object.fromEntries(item.loads.map((load) => [load.busId, load]));
    return (
      (byBus['BUS-A']?.pMw === 0 && byBus['BUS-A']?.qMvar === 0) ||
      (byBus['BUS-B']?.pMw === 2 && byBus['BUS-B']?.qMvar === 0.6)
    );
  };
  // Prefer the documented readable pair (BUS-A 1/0.3, BUS-B 1.5/0.5), then any non-boundary
  // non-default three-bus record, then any non-default, then the first three-bus SUCCESS.
  const preferredThree = threeBus.find((item) => {
    const byBus = Object.fromEntries(item.loads.map((load) => [load.busId, load]));
    return (
      byBus['BUS-A']?.pMw === 1 &&
      byBus['BUS-A']?.qMvar === 0.3 &&
      byBus['BUS-B']?.pMw === 1.5 &&
      byBus['BUS-B']?.qMvar === 0.5
    );
  });
  const bItem =
    preferredThree ??
    threeBus.find((item) => !isDefault(item) && !isBoundary(item)) ??
    threeBus.find((item) => !isDefault(item)) ??
    threeBus[0];
  assert.ok(aItem, 'no two-bus SUCCESS record on history page 1 for A');
  assert.ok(bItem, 'no three-bus SUCCESS record on history page 1 for B');
  assert.notEqual(aItem.runId, bItem.runId, 'A/B runId must differ');
  assert.notEqual(aItem.caseId, bItem.caseId, 'A/B models must differ');

  A = { ...aItem, detail: await fetchCoreDetail(aItem.runId) };
  B = { ...bItem, detail: await fetchCoreDetail(bItem.runId) };
  assert.equal(A.detail.runId, A.runId, 'A detail identity');
  assert.equal(B.detail.runId, B.runId, 'B detail identity');
  assert.equal(A.detail.caseId, TWO_BUS, 'A detail model');
  assert.equal(B.detail.caseId, THREE_BUS, 'B detail model');
  assert.ok(A.detail.result, 'A detail result missing');
  assert.ok(B.detail.result, 'B detail result missing');
  assert.ok(A.detail.loadFactor !== undefined, 'A must be two-bus with loadFactor');
  assert.ok(Array.isArray(B.detail.loads), 'B must be three-bus with loads');

  detailPathA = historyPath + '/' + A.runId;
  detailPathB = historyPath + '/' + B.runId;
  targetA = detailPathA;
  targetB = detailPathB;
  buttonA = action('查看运行详情 ' + A.runId);
  buttonB = action('查看运行详情 ' + B.runId);

  observations.selection = {
    source:
      'real Core history page 0 (pageSize=20, displayed as UI page 1); A/B buttons and model cells verified on the real UI table',
    totalElements: page1.totalElements,
    pageItems: page1.data.length,
    a: {
      runId: A.runId,
      caseId: A.caseId,
      loadFactor: A.loadFactor,
      createdAt: A.createdAt,
      status: A.status,
      result: A.detail.result,
    },
    b: {
      runId: B.runId,
      caseId: B.caseId,
      loads: B.loads,
      createdAt: B.createdAt,
      status: B.status,
      result: B.detail.result,
    },
    distinctModels: A.caseId !== B.caseId,
  };

  const bExpected = expectedBDetail(B.detail);
  const bUniverse = [
    bExpected.runId,
    bExpected.caseId,
    bExpected.timeText,
    '运行编号',
    '算例',
    '受理时间（UTC）',
    '状态',
    '成功',
    ...bExpected.voltageRows.flat(),
    ...bExpected.lineRows.flat(),
    ...(bExpected.topology ? bExpected.topology.flat() : []),
    ...bExpected.loadRows.flatMap((row) => [row.key, row.value]),
  ].join(' | ');
  const aBuses = A.detail.result.buses;
  const aLines = A.detail.result.lines;
  const aBusLoad = aBuses.find((bus) => bus.id === 'BUS-LOAD');
  const aLine1 = aLines.find((line) => line.id === 'LINE-1');
  const rawCandidates = [
    { key: 'aRunId', label: 'A.runId', value: A.runId },
    { key: 'aCaseId', label: 'A.caseId', value: A.caseId },
    { key: 'loadFactorLabel', label: '负载倍率 label', value: '负载倍率' },
    { key: 'aAcceptedAt', label: 'A accepted time', value: formatTime(A.detail.createdAt) },
    { key: 'aBusLoadId', label: 'A BUS-LOAD node', value: 'BUS-LOAD' },
    { key: 'aBusLoadVoltage', label: 'A BUS-LOAD voltage', value: aBusLoad.voltagePu.toFixed(6) },
    { key: 'aLine1Loading', label: 'A LINE-1 loading', value: aLine1.loadingPercent.toFixed(4) },
  ];
  exclusiveCandidates = rawCandidates.map((item) => ({
    ...item,
    collidesWithB: bUniverse.includes(item.value),
  }));
  observations.exclusiveCandidates = exclusiveCandidates;
  assert.ok(
    exclusiveCandidates.filter((item) => !item.collidesWithB).length >= 3,
    'not enough A-exclusive values distinct from B display',
  );

  await buttonA.waitFor();
  await buttonB.waitFor();
  assert.ok(await buttonA.isEnabled(), 'A detail button disabled');
  assert.ok(await buttonB.isEnabled(), 'B detail button disabled');
  assert.equal(await buttonA.getAttribute('aria-expanded'), 'false', 'A expanded on initial page');
  assert.equal(await buttonB.getAttribute('aria-expanded'), 'false', 'B expanded on initial page');
  const initialRows = await readListRows();
  const initialARow = initialRows.find((row) => row[1] === A.runId);
  const initialBRow = initialRows.find((row) => row[1] === B.runId);
  assert.equal(initialRows.length, page1.data.length, 'UI page 1 row count equals Core page items');
  assert.ok(initialARow, 'A row not on UI history page 1');
  assert.ok(initialBRow, 'B row not on UI history page 1');
  assert.equal(initialARow[2], '双节点 · ' + A.loadFactor + ' 倍', 'UI A model cell');
  assert.equal(initialBRow[2], '三节点 · 双负载', 'UI B model cell');
  assert.equal(initialARow[3], '成功', 'UI A status cell');
  assert.equal(initialBRow[3], '成功', 'UI B status cell');
  observations.selection.ui = {
    rowCount: initialRows.length,
    aRow: initialARow,
    bRow: initialBRow,
  };

  console.log(
    'SETUP A=' + A.runId + ' (' + A.caseId + ', loadFactor=' + A.loadFactor + ') B=' + B.runId +
      ' (' + B.caseId + ', loads=' + JSON.stringify(B.detail.loads) + ') totalPage1=' + page1.data.length,
  );
}

function exclusiveCounts(text) {
  const result = {};
  for (const candidate of exclusiveCandidates) {
    result[candidate.key] = countOf(text, candidate.value);
  }
  return result;
}

function hasAContent(text) {
  return exclusiveCandidates
    .filter((candidate) => !candidate.collidesWithB)
    .some((candidate) => countOf(text, candidate.value) > 0);
}

function failedChecks(round) {
  return round.checks.filter((check) => !check.pass).map((check) => check.id + ':' + check.name);
}

function summarizeRound(round) {
  const fields = fieldMapOf(round.finalDom?.fields);
  return {
    label: round.label,
    kind: round.kind,
    slot: round.slot,
    attempt: round.attempt,
    classification: round.classification,
    passed: round.passed,
    defectClue: round.defectClue === true,
    finalRunId: fields.get('运行编号') ?? null,
    finalCaseId: fields.get('算例') ?? null,
    timingValid: round.timing?.valid ?? null,
    failedChecks: failedChecks(round),
  };
}

// ---------------------------------------------------------------------------
// Normal control round: A completes, then B is clicked; nothing is held.
// ---------------------------------------------------------------------------
async function resetToRepeatableState() {
  if ((await detailSection.count()) > 0) {
    const close = action('关闭详情');
    if ((await close.count()) > 0) await close.first().click();
    await waitFor(async () => (await detailSection.count()) === 0, 3000, 'detail closed');
  }
  const clean = await waitFor(
    async () =>
      (await detailSection.count()) === 0 &&
      (await loadingDetail.count()) === 0 &&
      (await loadingList.count()) === 0 &&
      globalInFlight.A === 0 &&
      globalInFlight.B === 0,
    3000,
    'clean repeatable state',
  );
  assert.ok(clean, 'could not reset detail area to a clean repeatable state');
  assert.ok(await table.isVisible(), 'history list not visible during reset');
  assert.ok(await buttonA.isVisible(), 'A button not visible during reset');
  assert.ok(await buttonB.isVisible(), 'B button not visible during reset');
  assert.ok(await buttonA.isEnabled(), 'A button disabled during reset');
  assert.ok(await buttonB.isEnabled(), 'B button disabled during reset');
  assert.equal(await buttonA.getAttribute('aria-expanded'), 'false', 'A expanded during reset');
  assert.equal(await buttonB.getAttribute('aria-expanded'), 'false', 'B expanded during reset');
}

function aRendered(detailSnapshot, expected) {
  const fields = fieldMapOf(detailSnapshot.entries);
  if (detailSnapshot.sectionCount !== 1 || detailSnapshot.hasLoading) return false;
  if (fields.get('运行编号') !== expected.runId) return false;
  if (fields.get('算例') !== expected.caseId) return false;
  if (expected.loads) {
    return false;
  }
  if (fields.get('负载倍率') !== expected.loadFactorText) return false;
  if (JSON.stringify(detailSnapshot.tables['历史节点电压']) !== JSON.stringify(expected.voltageRows)) {
    return false;
  }
  if (JSON.stringify(detailSnapshot.tables['历史线路负载率']) !== JSON.stringify(expected.lineRows)) {
    return false;
  }
  return true;
}

function bRendered(detailSnapshot, expected) {
  const fields = fieldMapOf(detailSnapshot.entries);
  if (detailSnapshot.sectionCount !== 1 || detailSnapshot.hasLoading) return false;
  if (fields.get('运行编号') !== expected.runId) return false;
  if (fields.get('算例') !== expected.caseId) return false;
  if (expected.loadRows.length > 0) {
    const loadEntries = detailSnapshot.entries
      .filter((entry) => entry.key === 'BUS-A' || entry.key === 'BUS-B')
      .sort((left, right) => left.key.localeCompare(right.key));
    const expectedLoads = [...expected.loadRows].sort((left, right) => left.key.localeCompare(right.key));
    if (JSON.stringify(loadEntries) !== JSON.stringify(expectedLoads)) return false;
    if (fields.has('负载倍率')) return false;
  } else {
    if (fields.get('负载倍率') !== expected.loadFactorText) return false;
    if (detailSnapshot.entries.some((entry) => entry.key === 'BUS-A' || entry.key === 'BUS-B')) return false;
  }
  if (JSON.stringify(detailSnapshot.tables['历史节点电压']) !== JSON.stringify(expected.voltageRows)) {
    return false;
  }
  if (JSON.stringify(detailSnapshot.tables['历史线路负载率']) !== JSON.stringify(expected.lineRows)) {
    return false;
  }
  if (expected.topology) {
    if (JSON.stringify(detailSnapshot.topology) !== JSON.stringify(expected.topology)) return false;
  } else if (detailSnapshot.topology !== null) {
    return false;
  }
  return true;
}

async function stableWindow(round) {
  round.times.stableStartAt = now();
  pushEvent(round, 'test', 'stable-window-start', 'DOM', { at: round.times.stableStartAt });
  round.stableTextAtStart = (await readDetail()).text;
  const raf = page
    .evaluate(
      () =>
        new Promise((resolve) => {
          requestAnimationFrame(() => requestAnimationFrame(() => resolve(null)));
        }),
    )
    .catch(() => null);
  await page.waitForTimeout(520);
  await Promise.race([raf, page.waitForTimeout(400).then(() => null)]);
  round.times.stableEndAt = now();
  round.stableWindowMs = round1(round.times.stableEndAt - round.times.stableStartAt);
  pushEvent(round, 'test', 'stable-window-end', 'DOM', {
    at: round.times.stableEndAt,
    durationMs: round.stableWindowMs,
  });
}

// F5 checks on the final DOM, shared by normal and out-of-order rounds.
async function verifyFinal(round, bDetail) {
  const checks = [];
  const add = (id, name, pass, expected, actual) => {
    checks.push({ id, name, pass: !!pass, expected, actual });
    return !!pass;
  };
  const state = await readDetail();
  const expected = expectedBDetail(bDetail);
  const fields = fieldMapOf(state.entries);
  const fieldKeys = state.entries.map((entry) => entry.key);
  const loadingDetailCount = await loadingDetail.count();
  const loadingListCount = await loadingList.count();
  const errorAlertCountAll = await page.locator('.ant-alert-error').count();
  const retryDetailCount = await retryDetail.count();
  const overlay = await overlayCount();
  const closeVisible = await action('关闭详情').isVisible().catch(() => false);
  const ariaA = await buttonA.getAttribute('aria-expanded');
  const ariaB = await buttonB.getAttribute('aria-expanded');
  const listRows = await readListRows();
  const aRow = listRows.find((row) => row[1] === A.runId);
  const bRow = listRows.find((row) => row[1] === B.runId);
  const aButtonStillThere = (await buttonA.count()) === 1;
  const aButtonEnabled = aButtonStillThere ? await buttonA.isEnabled() : false;
  const counts = exclusiveCounts(state.text);
  const aContent = hasAContent(state.text);
  const errorTextFound = ERROR_TEXTS.filter((text) => state.text.includes(text));
  const detailTextLower = state.text;

  add('F5.1a', '详情 section 唯一', state.sectionCount === 1, 1, state.sectionCount);
  add('F5.1b', '详情 section 可见', state.present && state.visible, true, state.visible);
  add('F5.1c', '关闭详情按钮可见', closeVisible, true, closeVisible);
  add('F5.1d', '无遮罩（modal/drawer mask）', overlay === 0, 0, overlay);

  add('F5.2a', '详情运行编号 = B.runId', fields.get('运行编号') === B.runId, B.runId, fields.get('运行编号') ?? null);
  add('F5.2b', '详情区内 A.runId 计数 0', counts.aRunId === 0, 0, counts.aRunId);

  add('F5.3a', '详情算例 = B.caseId', fields.get('算例') === expected.caseId, expected.caseId, fields.get('算例') ?? null);
  add(
    'F5.3b',
    '列表 B 行算例与负载 = B',
    !!bRow && bRow[2] === expected.modelText && bRow[3] === '成功',
    expected.modelText + ' / 成功',
    bRow ? bRow[2] + ' / ' + bRow[3] : 'B row missing',
  );
  add(
    'F5.3c',
    '列表 A 行仍在且为 A 模型',
    !!aRow && aRow[2] === '双节点 · ' + A.loadFactor + ' 倍' && aRow[3] === '成功',
    '双节点 · ' + A.loadFactor + ' 倍 / 成功',
    aRow ? aRow[2] + ' / ' + aRow[3] : 'A row missing',
  );
  add('F5.3d', '详情内 A.caseId 计数 0', counts.aCaseId === 0, 0, counts.aCaseId);

  if (expected.loadRows.length > 0) {
    const loadEntries = state.entries
      .filter((entry) => entry.key === 'BUS-A' || entry.key === 'BUS-B')
      .sort((left, right) => left.key.localeCompare(right.key));
    const expectedLoads = [...expected.loadRows].sort((left, right) => left.key.localeCompare(right.key));
    add(
      'F5.4a',
      '三节点 BUS-A/BUS-B 参数逐值等于 B',
      JSON.stringify(loadEntries) === JSON.stringify(expectedLoads),
      expectedLoads,
      loadEntries,
    );
    add('F5.4b', '详情负载倍率 label 计数 0', counts.loadFactorLabel === 0, 0, counts.loadFactorLabel);
    add('F5.4c', '详情无负载倍率字段', !fieldKeys.includes('负载倍率'), false, fieldKeys.includes('负载倍率'));
  } else {
    add(
      'F5.4a',
      '双节点负载倍率 = B',
      fields.get('负载倍率') === expected.loadFactorText,
      expected.loadFactorText,
      fields.get('负载倍率') ?? null,
    );
    add(
      'F5.4b',
      '详情无 BUS-A/BUS-B 参数行',
      !fieldKeys.includes('BUS-A') && !fieldKeys.includes('BUS-B'),
      false,
      fieldKeys.filter((key) => key === 'BUS-A' || key === 'BUS-B'),
    );
  }

  add(
    'F5.5a',
    '历史节点电压 rows = B detail',
    JSON.stringify(state.tables['历史节点电压']) === JSON.stringify(expected.voltageRows),
    expected.voltageRows,
    state.tables['历史节点电压'] ?? null,
  );
  add(
    'F5.5b',
    '历史线路负载率 rows = B detail',
    JSON.stringify(state.tables['历史线路负载率']) === JSON.stringify(expected.lineRows),
    expected.lineRows,
    state.tables['历史线路负载率'] ?? null,
  );
  if (expected.topology) {
    add('F5.5c', 'B 三节点：三节点拓扑 region 存在', state.topology !== null, true, state.topology !== null);
    add(
      'F5.5d',
      '三节点拓扑值与 B detail 一致',
      JSON.stringify(state.topology) === JSON.stringify(expected.topology),
      expected.topology,
      state.topology,
    );
  }
  const nonColliding = exclusiveCandidates.filter((candidate) => !candidate.collidesWithB);
  add(
    'F5.5e',
    '详情内 A 专属结果/参数值计数 0',
    nonColliding.every((candidate) => counts[candidate.key] === 0),
    Object.fromEntries(nonColliding.map((candidate) => [candidate.key, 0])),
    Object.fromEntries(nonColliding.map((candidate) => [candidate.key, counts[candidate.key]])),
  );

  add('F5.6a', '全页「正在加载运行详情」计数 0', loadingDetailCount === 0, 0, loadingDetailCount);
  add('F5.6b', '全页「正在加载仿真历史」计数 0', loadingListCount === 0, 0, loadingListCount);
  add('F5.6c', '详情无错误 Alert', state.errorAlertCount === 0 && errorAlertCountAll === 0, 0, {
    section: state.errorAlertCount,
    page: errorAlertCountAll,
  });
  add('F5.6d', '详情无「重试详情」', !state.retryButton && retryDetailCount === 0, 0, {
    section: state.retryButton,
    page: retryDetailCount,
  });
  add('F5.6e', '详情状态 = 成功', fields.get('状态') === '成功', '成功', fields.get('状态') ?? null);
  add('F5.6f', '详情无错误码', !fieldKeys.includes('错误码'), false, fieldKeys.includes('错误码'));
  add('F5.6g', '详情无错误文案', errorTextFound.length === 0, [], errorTextFound);

  add('F5.7a', 'B 按钮 aria-expanded=true', ariaB === 'true', 'true', ariaB);
  add('F5.7b', 'A 按钮 aria-expanded=false', ariaA === 'false', 'false', ariaA);
  add('F5.7c', 'A 行仍在列表', !!aRow, true, !!aRow);
  add('F5.7d', 'A 按钮仍在且可用', aButtonStillThere && aButtonEnabled, true, aButtonEnabled);

  const pageDetailRequests = round.timeline.filter(
    (entry) => entry.source === 'page' && entry.event === 'request' && (entry.target === 'A' || entry.target === 'B'),
  );
  const lateRequests = pageDetailRequests.filter((entry) => entry.t > round.times.stableStartAt);
  add(
    'F5.8a',
    '每轮 A/B 详情请求各恰好 1 次（总 2 次）',
    round.counters.requests.A === 1 && round.counters.requests.B === 1 && pageDetailRequests.length === 2,
    { A: 1, B: 1, total: 2 },
    { A: round.counters.requests.A, B: round.counters.requests.B, total: pageDetailRequests.length },
  );
  add(
    'F5.8b',
    '稳定窗口内无新增 A/B 详情请求',
    lateRequests.length === 0,
    0,
    lateRequests.map((entry) => ({ t: entry.t, target: entry.target, event: entry.event })),
  );
  add(
    'F5.8c',
    '无在途 A/B 详情请求',
    round.counters.inFlight.A === 0 && round.counters.inFlight.B === 0 && globalInFlight.A === 0 && globalInFlight.B === 0,
    { A: 0, B: 0 },
    {
      round: { ...round.counters.inFlight },
      global: { ...globalInFlight },
    },
  );
  const stableText = (await readDetail()).text;
  add(
    'F5.8d',
    '稳定窗口内详情保持 B（文本不变）',
    stableText === round.stableTextAtStart && !hasAContent(stableText),
    'identical B detail text',
    { changed: stableText !== round.stableTextAtStart, hasAContent: hasAContent(stableText) },
  );
  add(
    'F5.8e',
    '本轮无列表刷新/仿真请求',
    round.counters.listRequests === 0 && round.counters.runRequests === 0,
    { list: 0, run: 0 },
    { list: round.counters.listRequests, run: round.counters.runRequests },
  );

  add(
    'F5.9a',
    '受理时间 = B detail createdAt 展示文本',
    fields.get('受理时间（UTC）') === expected.timeText,
    expected.timeText,
    fields.get('受理时间（UTC）') ?? null,
  );
  add('F5.9b', '详情内 A 受理时间计数 0', counts.aAcceptedAt === 0, 0, counts.aAcceptedAt);
  add(
    'F5.9c',
    '详情时间节点 datetime = B createdAt',
    detailTextLower.includes(expected.timeText),
    expected.timeText,
    detailTextLower.includes(expected.timeText),
  );

  const contentCheckIds = checks
    .filter((check) => /^F5\.[1-7]|^F5\.9/.test(check.id) && check.id !== 'F5.7d')
    .map((check) => check.id);
  const contentIntact =
    state.sectionCount === 1 &&
    state.visible &&
    fields.get('运行编号') === B.runId &&
    fields.get('算例') === expected.caseId &&
    (expected.loadRows.length > 0
      ? JSON.stringify(
          state.entries
            .filter((entry) => entry.key === 'BUS-A' || entry.key === 'BUS-B')
            .sort((left, right) => left.key.localeCompare(right.key)),
        ) === JSON.stringify([...expected.loadRows].sort((left, right) => left.key.localeCompare(right.key)))
      : fields.get('负载倍率') === expected.loadFactorText) &&
    JSON.stringify(state.tables['历史节点电压']) === JSON.stringify(expected.voltageRows) &&
    JSON.stringify(state.tables['历史线路负载率']) === JSON.stringify(expected.lineRows) &&
    JSON.stringify(state.topology) === JSON.stringify(expected.topology) &&
    loadingDetailCount === 0 &&
    loadingListCount === 0 &&
    state.errorAlertCount === 0 &&
    !state.retryButton &&
    fields.get('状态') === '成功' &&
    !fieldKeys.includes('错误码') &&
    fields.get('受理时间（UTC）') === expected.timeText &&
    contentCheckIds.length > 0;

  const finalDom = {
    sectionCount: state.sectionCount,
    sectionVisible: state.visible,
    fields: state.entries,
    fieldKeys,
    tables: state.tables,
    topology: state.topology,
    loadingDetailCount,
    loadingListCount,
    errorAlertCount: { section: state.errorAlertCount, page: errorAlertCountAll },
    retryDetail: { section: state.retryButton, page: retryDetailCount },
    overlayCount: overlay,
    ariaExpanded: { a: ariaA, b: ariaB },
    aRow: aRow ?? null,
    bRow: bRow ?? null,
    aButtonStillThere,
    aButtonEnabled,
    exclusiveCounts: counts,
    hasAContent: aContent,
    contentIntact,
    stableTextChanged: stableText !== round.stableTextAtStart,
    detailText: state.text,
  };
  round.finalDom = finalDom;
  round.checks.push(...checks);
  round.f5Passed = checks.every((check) => check.pass);
  round.hasAContent = aContent;
  round.contentIntact = contentIntact;
  return { checks, finalDom, contentIntact, hasAContent: aContent };
}

async function runNormalRound(slot) {
  await resetToRepeatableState();
  const round = {
    label: 'normal-' + slot,
    kind: 'normal-control',
    slot,
    attempt: 1,
    startedAt: now(),
    a: { runId: A.runId, caseId: A.caseId, loadFactor: A.loadFactor },
    b: { runId: B.runId, caseId: B.caseId, loads: B.loads },
    timeline: [],
    counters: {
      requests: { A: 0, B: 0 },
      responses: { A: 0, B: 0 },
      finished: { A: 0, B: 0 },
      failed: { A: 0, B: 0 },
      cdpFinished: { A: 0, B: 0 },
      cdpFailed: { A: 0, B: 0 },
      cdpCanceled: { A: 0, B: 0 },
      inFlight: { A: 0, B: 0 },
      listRequests: 0,
      runRequests: 0,
      navigations: 0,
    },
    times: {},
    checks: [],
    errors: [],
    urlBefore: pathOf(page.url()),
  };
  currentRound = round;
  try {
    const aResponsePromise = page.waitForResponse((response) => pathOf(response.url()) === detailPathA, {
      timeout: 8000,
    });
    round.times.clickAAt = now();
    pushEvent(round, 'test', 'click-A', 'A', {});
    await buttonA.click();
    const aResponse = await aResponsePromise;
    round.aResponseStatus = aResponse.status();
    let aBody = null;
    try {
      aBody = await aResponse.json();
    } catch (error) {
      round.errors.push('A response body read: ' + error.message);
    }
    round.aResponseRunId = aBody?.runId ?? null;
    assert.equal(round.aResponseStatus, 200, 'normal A detail HTTP status');
    assert.equal(aBody?.runId, A.runId, 'normal A detail body identity');

    const aExpected = expectedBDetail(A.detail);
    const aReady = await waitFor(async () => aRendered(await readDetail(), aExpected), 8000, 'A complete render');
    round.times.aRenderedAt = now();
    round.aRenderedBeforeB = aReady;
    round.checks.push({
      id: 'N1',
      name: '正常对照：A 完整渲染后才点 B',
      pass: aReady,
      expected: true,
      actual: aReady,
    });
    if (!aReady) {
      await writeObservations();
      throw new Error('normal control invalid: A detail was not fully rendered before B click');
    }
    const aMomentSnapshot = await readDetail();
    round.aMomentBeforeB = {
      fields: aMomentSnapshot.entries,
      tables: aMomentSnapshot.tables,
      ariaA: await buttonA.getAttribute('aria-expanded'),
    };

    const bResponsePromise = page.waitForResponse((response) => pathOf(response.url()) === detailPathB, {
      timeout: 8000,
    });
    round.times.clickBAt = now();
    pushEvent(round, 'test', 'click-B', 'B', {});
    await buttonB.click();
    let bResponse = null;
    try {
      bResponse = await bResponsePromise;
    } catch (error) {
      round.errors.push('B response wait: ' + error.message);
    }
    round.bResponseStatus = bResponse ? bResponse.status() : null;
    let bBody = null;
    if (bResponse) {
      try {
        bBody = await bResponse.json();
      } catch (error) {
        round.errors.push('B response body read: ' + error.message);
      }
    }
    round.bDetailSource = bBody ? 'round-response' : 'selection-fallback';
    const bDetail = bBody ?? B.detail;
    const bExpected = expectedBDetail(bDetail);
    const bReady = await waitFor(
      async () =>
        (await readDetail()) &&
        bRendered(await readDetail(), bExpected) &&
        round.counters.finished.B + round.counters.cdpFinished.B > 0,
      5000,
      'B complete render and finish',
    );
    round.times.bRenderedAt = now();
    round.checks.push({
      id: 'N2',
      name: '正常对照：B 详情 200 完成渲染与浏览器完成事件',
      pass: bReady && round.bResponseStatus === 200,
      expected: { rendered: true, status: 200 },
      actual: { rendered: bReady, status: round.bResponseStatus, finished: round.counters.finished.B, cdpFinished: round.counters.cdpFinished.B },
    });

    await stableWindow(round);
    const final = await verifyFinal(round, bDetail);
    round.timing = {
      aCompleteBeforeB: aReady,
      bCompleteAfterA: bReady,
      stableWindowMs: round.stableWindowMs,
      valid: aReady && bReady,
      listRequests: round.counters.listRequests,
      runRequests: round.counters.runRequests,
      navigations: round.counters.navigations,
    };
    round.checks.push({
      id: 'N3',
      name: '正常对照：稳定窗口 >= 500ms 且无刷新/仿真/跳转',
      pass:
        round.stableWindowMs >= 500 &&
        round.counters.listRequests === 0 &&
        round.counters.runRequests === 0 &&
        round.counters.navigations === 0,
      expected: { windowMs: '>=500', list: 0, run: 0, navigations: 0 },
      actual: {
        windowMs: round.stableWindowMs,
        list: round.counters.listRequests,
        run: round.counters.runRequests,
        navigations: round.counters.navigations,
      },
    });
    round.defectClue = final.hasAContent;
    round.classification = '正常对照';
    round.passed = round.f5Passed && bReady && aReady && final.contentIntact;
  } catch (error) {
    round.errors.push('round error: ' + (error?.message ?? String(error)));
    round.classification = round.classification ?? '正常对照';
    round.passed = false;
    throw error;
  } finally {
    round.urlAfter = pathOf(page.url());
    round.endedAt = now();
    round.countersInFlightAtEnd = { ...round.counters.inFlight };
    currentRound = null;
  }
  return round;
}

// ---------------------------------------------------------------------------
// Out-of-order round: hold A's real 200; click B while A loads; B renders; release A.
// ---------------------------------------------------------------------------
function classifyOutOfOrder(round, timing, finalResult) {
  const aEvents = round.timeline.filter((entry) => entry.target === 'A');
  const cancelEvents = aEvents.filter(
    (entry) =>
      (entry.event === 'requestfailed' && /ERR_ABORTED/.test(entry.errorText || '')) ||
      (entry.event === 'loadingFailed' && (entry.canceled || /ERR_ABORTED/.test(entry.errorText || ''))),
  );
  const completionEvents = aEvents.filter(
    (entry) => entry.event === 'requestfinished' || entry.event === 'loadingFinished',
  );
  const bSelectedAt = round.times.clickBAt;
  const cancelAfterB = cancelEvents.filter((entry) => entry.t >= bSelectedAt).sort((l, r) => l.t - r.t);
  const completionAfterB = completionEvents
    .filter((entry) => entry.t >= bSelectedAt)
    .sort((l, r) => l.t - r.t);
  const evidence = {
    pageRequestFailed: aEvents.filter((entry) => entry.event === 'requestfailed').map((e) => e.errorText),
    pageRequestFinished: aEvents.some((entry) => entry.event === 'requestfinished'),
    cdpLoadingFailed: aEvents
      .filter((entry) => entry.event === 'loadingFailed')
      .map((entry) => ({ errorText: entry.errorText, canceled: entry.canceled })),
    cdpLoadingFinished: aEvents.some((entry) => entry.event === 'loadingFinished'),
    cancelEvents: cancelEvents.map((entry) => ({ t: entry.t, source: entry.source, event: entry.event })),
    completionEvents: completionEvents.map((entry) => ({ t: entry.t, source: entry.source, event: entry.event })),
    cancelAfterB: cancelAfterB.map((entry) => entry.t),
    completionAfterB: completionAfterB.map((entry) => entry.t),
  };
  round.aEvidence = evidence;
  if (finalResult.hasAContent) {
    return { classification: 'A 覆盖 B', defect: true, note: 'A exclusive content visible in detail after release' };
  }
  if (!timing.valid) {
    return { classification: '时序未验证', defect: false, note: 'controlled order/timing evidence insufficient' };
  }
  if (!finalResult.contentIntact) {
    return { classification: 'A 覆盖 B', defect: true, note: 'B detail replaced/lost/stuck after A release' };
  }
  if (
    cancelAfterB.length > 0 &&
    completionAfterB.length === 0 &&
    cancelAfterB[0].t < round.hold.releaseCalledAt
  ) {
    return { classification: 'A 已取消', defect: false, note: 'cancel evidence before release; no A completion after B selected' };
  }
  if (completionAfterB.length > 0 && cancelAfterB.length === 0) {
    return { classification: 'A 返回但被忽略', defect: false, note: 'A completion after B selected; no cancel evidence; DOM stayed B' };
  }
  return { classification: '时序未验证', defect: false, note: 'browser-side A outcome is ambiguous' };
}

async function runOutOfOrderAttempt(slot, attempt) {
  await resetToRepeatableState();
  const round = {
    label: 'out-of-order-' + slot + '-attempt-' + attempt,
    kind: 'out-of-order',
    slot,
    attempt,
    startedAt: now(),
    a: { runId: A.runId, caseId: A.caseId, loadFactor: A.loadFactor },
    b: { runId: B.runId, caseId: B.caseId, loads: B.loads },
    timeline: [],
    counters: {
      requests: { A: 0, B: 0 },
      responses: { A: 0, B: 0 },
      finished: { A: 0, B: 0 },
      failed: { A: 0, B: 0 },
      cdpFinished: { A: 0, B: 0 },
      cdpFailed: { A: 0, B: 0 },
      cdpCanceled: { A: 0, B: 0 },
      inFlight: { A: 0, B: 0 },
      listRequests: 0,
      runRequests: 0,
      navigations: 0,
    },
    times: {},
    checks: [],
    errors: [],
    hold: {},
    urlBefore: pathOf(page.url()),
  };
  currentRound = round;
  const pattern = '**' + detailPathA;
  let routeHandler;
  let releaseGate;
  const gate = new Promise((resolve) => {
    releaseGate = resolve;
  });
  let released = false;
  const release = (reason) => {
    if (released) return;
    released = true;
    round.hold.releaseCalledAt = now();
    round.times.releaseCalledAt = round.hold.releaseCalledAt;
    round.hold.releaseReason = reason;
    pushEvent(round, 'test', 'release', 'A', {
      reason,
      releaseCalledAt: round.hold.releaseCalledAt,
      holdMs: round1(round.hold.releaseCalledAt - round.times.clickAAt),
    });
    releaseGate();
  };
  routeHandler = async (route) => {
    try {
      const response = await route.fetch();
      round.hold.capturedStatus = response.status();
      round.hold.capturedAt = now();
      pushEvent(round, 'test', 'hold-captured', 'A', {
        status: response.status(),
        capturedAt: round.hold.capturedAt,
      });
      await gate;
      await route.fulfill({ response });
      round.hold.releaseOutcome = 'fulfill-resolved';
    } catch (error) {
      const message = String(error?.message ?? error).split('\n')[0];
      round.hold.releaseOutcome =
        (round.hold.capturedStatus === undefined ? 'capture-error: ' : 'fulfill-error: ') + message;
      if (round.hold.capturedStatus === undefined) round.hold.capturedStatus = null;
    } finally {
      round.hold.handlerEndedAt = now();
      round.hold.handlerEnded = true;
      pushEvent(round, 'test', 'hold-handler-end', 'A', {
        outcome: round.hold.releaseOutcome ?? null,
        handlerEndedAt: round.hold.handlerEndedAt,
      });
    }
  };

  try {
    await page.route(pattern, routeHandler, { times: 1 });
    round.hold.pattern = detailPathA;
    round.hold.installedAt = now();

    round.times.clickAAt = now();
    pushEvent(round, 'test', 'click-A', 'A', {});
    await buttonA.click();

    const preBLoad = await waitFor(async () => {
      const state = await readDetail();
      const aExpanded = (await buttonA.getAttribute('aria-expanded')) === 'true';
      return (
        round.hold.capturedStatus === 200 &&
        aExpanded &&
        state.present &&
        state.hasLoading &&
        fieldMapOf(state.entries).get('运行编号') !== B.runId
      );
    }, 4000, 'A loading with held real 200');
    const preBState = await readDetail();
    const preBFields = fieldMapOf(preBState.entries);
    const preBSnapshot = {
      at: now(),
      aExpanded: await buttonA.getAttribute('aria-expanded'),
      bExpanded: await buttonB.getAttribute('aria-expanded'),
      sectionPresent: preBState.present,
      loadingVisible: preBState.hasLoading,
      closeButton: preBState.closeButton,
      runIdField: preBFields.get('运行编号') ?? null,
      exclusiveCounts: exclusiveCounts(preBState.text),
      hasAContent: hasAContent(preBState.text),
      timeoutVisible: (await timeoutDetail.count()) > 0,
      retryDetail: preBState.retryButton || (await retryDetail.count()) > 0,
      errorAlertCount: preBState.errorAlertCount,
      capturedStatus: round.hold.capturedStatus ?? null,
      capturedAt: round.hold.capturedAt ?? null,
      released: round.hold.releaseCalledAt !== undefined,
      detailText: preBState.text,
    };
    round.preB = preBSnapshot;
    const aLoadingBeforeB =
      preBLoad &&
      preBSnapshot.loadingVisible &&
      preBSnapshot.aExpanded === 'true' &&
      preBSnapshot.bExpanded === 'false' &&
      preBSnapshot.sectionPresent;
    const timeoutBeforeB = preBSnapshot.timeoutVisible || preBSnapshot.retryDetail || preBSnapshot.errorAlertCount > 0;

    const bResponseBudget = Math.max(1000, Math.min(5000, 9500 - (now() - round.times.clickAAt)));
    const bResponsePromise = page
      .waitForResponse((response) => pathOf(response.url()) === detailPathB, { timeout: bResponseBudget })
      .catch((error) => {
        round.errors.push('B response wait: ' + error.message);
        return null;
      });
    round.times.clickBAt = now();
    round.elapsedAtoB = round1(round.times.clickBAt - round.times.clickAAt);
    pushEvent(round, 'test', 'click-B', 'B', {});
    await buttonB.click();
    const bResponse = await bResponsePromise;
    round.bResponseStatus = bResponse ? bResponse.status() : null;
    let bBody = null;
    if (bResponse) {
      try {
        bBody = await bResponse.json();
      } catch (error) {
        round.errors.push('B response body read: ' + error.message);
      }
    }
    round.bDetailSource = bBody ? 'round-response' : 'selection-fallback';
    const bDetail = bBody ?? B.detail;
    const bExpected = expectedBDetail(bDetail);

    const bBudget = Math.max(300, Math.min(5000, 9500 - (now() - round.times.clickAAt)));
    const bRenderedBeforeRelease = await waitFor(async () => {
      if (round.hold.releaseCalledAt !== undefined) return false;
      const state = await readDetail();
      return (
        bRendered(state, bExpected) &&
        round.counters.finished.B + round.counters.cdpFinished.B > 0 &&
        round.counters.responses.B >= 1
      );
    }, bBudget, 'B fully rendered before A release');
    round.times.preReleaseAt = now();
    const preReleaseState = await readDetail();
    round.preRelease = {
      at: round.times.preReleaseAt,
      bRendered: bRenderedBeforeRelease,
      runIdField: fieldMapOf(preReleaseState.entries).get('运行编号') ?? null,
      loadingVisible: preReleaseState.hasLoading,
      aExpanded: await buttonA.getAttribute('aria-expanded'),
      bExpanded: await buttonB.getAttribute('aria-expanded'),
      released: round.hold.releaseCalledAt !== undefined,
      releasedAt: round.hold.releaseCalledAt ?? null,
      capturedStatus: round.hold.capturedStatus ?? null,
      bResponseStatus: round.bResponseStatus,
      bFinished: round.counters.finished.B,
      bCdpFinished: round.counters.cdpFinished.B,
    };

    release(bRenderedBeforeRelease ? 'after-B-rendered' : 'post-B-wait-cleanup');
    const handlerEnded = await waitFor(() => round.hold.handlerEnded === true, 3000, 'hold handler end');
    const pageTerminal = await waitFor(
      () =>
        round.counters.failed.A + round.counters.finished.A > 0 &&
        round.counters.inFlight.A === 0,
      2500,
      'A page terminal event',
    );
    await waitFor(
      () => round.counters.cdpFinished.A + round.counters.cdpFailed.A > 0,
      1000,
      'A CDP terminal event',
    );
    round.times.aTerminalAt = now();
    round.aTerminalObserved = {
      pageTerminal,
      cdpTerminal: round.counters.cdpFinished.A + round.counters.cdpFailed.A > 0,
      failed: round.counters.failed.A,
      finished: round.counters.finished.A,
      cdpFailed: round.counters.cdpFailed.A,
      cdpFinished: round.counters.cdpFinished.A,
      inFlight: round.counters.inFlight.A,
    };

    await stableWindow(round);
    const finalResult = await verifyFinal(round, bDetail);

    const aEvents = round.timeline.filter((entry) => entry.target === 'A');
    const cancelAfterB = aEvents.filter(
      (entry) =>
        entry.t >= round.times.clickBAt &&
        ((entry.event === 'requestfailed' && /ERR_ABORTED/.test(entry.errorText || '')) ||
          (entry.event === 'loadingFailed' && (entry.canceled || /ERR_ABORTED/.test(entry.errorText || '')))),
    );
    const completionAfterB = aEvents.filter(
      (entry) =>
        entry.t >= round.times.clickBAt &&
        (entry.event === 'requestfinished' || entry.event === 'loadingFinished'),
    );
    const holdMs = round1((round.hold.releaseCalledAt ?? now()) - round.times.clickAAt);
    const timing = {
      aLoadingBeforeB,
      aContentBeforeB: preBSnapshot.hasAContent,
      holdCaptured200: round.hold.capturedStatus === 200,
      timeoutBeforeB,
      elapsedAtoB: round.elapsedAtoB,
      clickBWithin10s: round.elapsedAtoB < 10000,
      bRenderedBeforeRelease,
      bRenderedBeforeReleaseAt: round.times.preReleaseAt,
      released: round.hold.releaseCalledAt !== undefined,
      releasedAfterB: round.hold.releaseCalledAt !== undefined && round.hold.releaseCalledAt > round.times.clickBAt,
      holdMs,
      holdUnder10s: holdMs < 10000,
      releasedOnce: released,
      handlerEnded,
      releaseOutcome: round.hold.releaseOutcome ?? null,
      captureAttime: { status: round.hold.capturedStatus ?? null, at: round.hold.capturedAt ?? null },
      aCancelAfterB: cancelAfterB.map((entry) => ({ t: entry.t, event: entry.event, source: entry.source })),
      aCompletionAfterB: completionAfterB.map((entry) => ({ t: entry.t, event: entry.event, source: entry.source })),
      aTerminalObserved: round.aTerminalObserved,
      noListRequests: round.counters.listRequests === 0,
      noRunRequests: round.counters.runRequests === 0,
      noNavigations: round.counters.navigations === 0,
      stableWindowMs: round.stableWindowMs,
    };
    timing.valid =
      aLoadingBeforeB &&
      !timing.aContentBeforeB &&
      timing.holdCaptured200 &&
      !timeoutBeforeB &&
      round.elapsedAtoB < 10000 &&
      bRenderedBeforeRelease &&
      timing.released &&
      timing.releasedAfterB &&
      holdMs < 10000 &&
      released &&
      heldRoundPreReleasedClean(round) &&
      handlerEnded &&
      (cancelAfterB.length > 0 || completionAfterB.length > 0) &&
      timing.noListRequests &&
      timing.noRunRequests &&
      timing.noNavigations &&
      round.stableWindowMs >= 500;
    round.timing = timing;

    const timingChecks = [
      { id: 'T1', name: 'A 处于加载态（aria-expanded=true，加载提示可见）', pass: aLoadingBeforeB },
      { id: 'T2', name: '加载态详情区无 A 专属内容', pass: !timing.aContentBeforeB },
      { id: 'T3', name: '暂扣捕获真实 200（捕获于 B 点击前）', pass: timing.holdCaptured200 },
      { id: 'T4', name: 'B 点击前 A 未超时/未出现重试详情', pass: !timeoutBeforeB },
      { id: 'T5', name: 'B 完整渲染且响应完成，早于 A 释放', pass: bRenderedBeforeRelease && round.preRelease.released === false },
      { id: 'T6', name: 'A 释放晚于 B 完成', pass: timing.releasedAfterB },
      { id: 'T7', name: 'A→B 点击与暂扣均小于 10s', pass: round.elapsedAtoB < 10000 && holdMs < 10000 },
      { id: 'T8', name: '本轮无列表刷新/翻页/仿真/跳转', pass: timing.noListRequests && timing.noRunRequests && timing.noNavigations },
      { id: 'T9', name: 'A 释放后 handler 结束且有浏览器侧终态证据', pass: handlerEnded && (cancelAfterB.length > 0 || completionAfterB.length > 0) },
      { id: 'T10', name: '稳定窗口 >= 500ms', pass: round.stableWindowMs >= 500 },
      { id: 'T11', name: 'A 暂扣释放一次', pass: timing.releasedOnce },
    ];
    for (const check of timingChecks) round.checks.push({ ...check, expected: true, actual: check.pass });
    round.timingPassed = timingChecks.every((check) => check.pass);

    const classification = classifyOutOfOrder(round, timing, finalResult);
    round.classification = classification.classification;
    round.classificationNote = classification.note;
    round.defectClue = classification.defect === true;
    round.passed =
      timing.valid &&
      finalResult.contentIntact &&
      !finalResult.hasAContent &&
      round.checks.every((check) => check.pass) &&
      (classification.classification === 'A 已取消' || classification.classification === 'A 返回但被忽略');
  } catch (error) {
    round.errors.push('round error: ' + (error?.message ?? String(error)));
    round.classification = round.classification ?? '时序未验证';
    round.passed = false;
  } finally {
    if (!released) release('cleanup');
    await waitFor(
      () => round.hold.handlerEnded === true || round.hold.capturedStatus === undefined,
      3000,
      'cleanup handler end',
    );
    await waitFor(() => round.hold.handlerEnded === true, 1000, 'cleanup handler settle');
    await page.unroute(pattern, routeHandler).catch((error) => {
      round.errors.push('unroute: ' + error.message);
    });
    round.urlAfter = pathOf(page.url());
    round.endedAt = now();
    currentRound = null;
  }
  return round;
}

function heldRoundPreReleasedClean(round) {
  // Pre-release snapshot must have been taken before release() was called.
  return (
    round.preRelease !== undefined &&
    round.preRelease.released === false &&
    round.preRelease.releasedAt === null &&
    round.times.preReleaseAt < round.hold.releaseCalledAt
  );
}

// ---------------------------------------------------------------------------
// Main
// ---------------------------------------------------------------------------
try {
  await selectRecords();
  attachNetworkEvidence();
  await attachCdp();

  // Normal control x3 (nothing held).
  for (let slot = 1; slot <= NORMAL_ROUNDS; slot++) {
    const round = await runNormalRound(slot);
    observations.normalRounds.push(round);
    if (slot === 1 && round.finalDom) {
      await saveScreenshot('normal.png', round, 'normal-control');
    }
    await writeObservations();
    console.log(
      'ROUND ' + round.label + ' ' + (round.passed ? 'PASS' : 'FAIL') +
        ' classification=' + round.classification +
        ' finalRunId=' + (fieldMapOf(round.finalDom?.fields).get('运行编号') ?? 'none') +
        ' aCompletedBeforeB=' + round.aRenderedBeforeB +
        ' requests(A=' + round.counters.requests.A + ',B=' + round.counters.requests.B + ')' +
        ' stableMs=' + round.stableWindowMs +
        ' failedChecks=' + JSON.stringify(failedChecks(round)),
    );
    if (round.defectClue) {
      await saveScreenshot('defect-normal-' + slot + '.png', round, 'defect-clue');
      await writeObservations();
      throw new Error('DEFECT CLUE (A 覆盖 B/旧内容残留) in ' + round.label + ': ' + JSON.stringify(failedChecks(round)));
    }
    if (!round.passed) {
      throw new Error('normal control failed in ' + round.label + ': ' + JSON.stringify(failedChecks(round)));
    }
  }

  // Out-of-order x3: retry a slot only when the attempt is 时序未验证.
  for (let slot = 1; slot <= OUT_OF_ORDER_ROUNDS; slot++) {
    let selected = null;
    let attemptsUsed = 0;
    let screenshotSaved = observations.screenshots.some((shot) => shot.file === 'out-of-order.png');
    while (attemptsUsed < MAX_ATTEMPTS_PER_SLOT) {
      attemptsUsed++;
      const round = await runOutOfOrderAttempt(slot, attemptsUsed);
      observations.outOfOrderAttempts.push(round);
      await writeObservations();

      console.log(
        'ROUND ' + round.label + ' ' + round.classification +
          ' passed=' + round.passed +
          ' finalRunId=' + (fieldMapOf(round.finalDom?.fields).get('运行编号') ?? 'none') +
          ' aEvidence=' + JSON.stringify(round.aEvidence?.pageRequestFailed ?? []) + '/' +
          JSON.stringify(round.aEvidence?.cdpLoadingFailed ?? []) +
          ' requests(A=' + round.counters.requests.A + ',B=' + round.counters.requests.B + ')' +
          ' holdCaptured=' + (round.hold.capturedStatus ?? 'none') +
          ' releaseOutcome=' + (round.hold.releaseOutcome ?? 'none') +
          ' timingValid=' + round.timing?.valid +
          ' failedChecks=' + JSON.stringify(failedChecks(round)),
      );

      if (round.classification === 'A 覆盖 B' || round.defectClue) {
        const file = 'defect-out-of-order-slot' + slot + '-attempt' + attemptsUsed + '.png';
        if (round.finalDom) await saveScreenshot(file, round, 'defect-clue');
        await writeObservations();
        throw new Error(
          'DEFECT CLUE (A 覆盖 B/旧内容残留) in ' + round.label + ': ' + JSON.stringify(failedChecks(round)),
        );
      }
      if (round.classification !== '时序未验证') {
        selected = round;
        if (!screenshotSaved && slot === 1 && round.finalDom) {
          await saveScreenshot('out-of-order.png', round, 'out-of-order');
          screenshotSaved = true;
        }
        break;
      }
      console.log(
        'ROUND ' + round.label + ' 时序未验证 -> retry slot ' + slot + ' (' + attemptsUsed + '/' + MAX_ATTEMPTS_PER_SLOT + ')',
      );
      if (attemptsUsed === MAX_ATTEMPTS_PER_SLOT && slot === 1 && !screenshotSaved && round.finalDom) {
        await saveScreenshot('out-of-order.png', round, 'out-of-order-unverified');
        screenshotSaved = true;
      }
    }
    if (!selected) {
      await writeObservations();
      throw new Error('out-of-order slot ' + slot + ' remained 时序未验证 after ' + MAX_ATTEMPTS_PER_SLOT + ' attempts');
    }
    observations.outOfOrderRounds.push(summarizeRound(selected));
    await writeObservations();
    if (!selected.passed) {
      throw new Error(
        'out-of-order slot ' + slot + ' did not pass: classification=' + selected.classification +
          ' failedChecks=' + JSON.stringify(failedChecks(selected)),
      );
    }
  }

  const summary = buildSummary();
  await writeObservations();
  assert.ok(summary.allPassed, 'not all required rounds passed');
  assert.equal(summary.defectClue, false, 'defect clue present');
  console.log(
    'PASS U3-70-LATE-RESPONSE normal=' + summary.normal.passed + '/' + summary.normal.required +
      ' outOfOrder=' + summary.outOfOrder.validPassed + '/' + summary.outOfOrder.required +
      ' classifications=' + JSON.stringify(summary.outOfOrder.classificationCounts) +
      ' attempts=' + summary.outOfOrder.attempts +
      ' roundLabels=' + JSON.stringify([
        ...observations.normalRounds.map((round) => round.label + ':' + round.classification),
        ...observations.outOfOrderRounds.map((round) => round.label + ':' + round.classification),
      ]) +
      ' evidence=observations.json,normal.png,out-of-order.png',
  );
} catch (error) {
  await writeObservations().catch(() => {});
  if ((await detailSection.count()) > 0) {
    const failureFile = 'failure-state.png';
    const already = observations.screenshots.some((shot) => shot.file === failureFile);
    if (!already) {
      await saveScreenshot(failureFile, null, 'failure-state').catch(() => {});
    }
  }
  console.error('TEST FAILURE:', error?.stack ?? error);
  await browser.close();
  process.exitCode = 1;
} finally {
  await Promise.allSettled([writeObservations(), browser.close()]);
}
