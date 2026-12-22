import assert from 'node:assert/strict';
import { readFile, writeFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { join } from 'node:path';

const { chromium } = createRequire(import.meta.url)(process.env.PLAYWRIGHT_PACKAGE || 'playwright');
const accounts = JSON.parse(await readFile(process.env.ACCOUNTS_FILE, 'utf8'));
const base = process.env.U3_CONSOLE_URL;
const evidenceDir = process.env.U3_EVIDENCE_DIR;
const fixed = 'two-bus-20kv-v1';
const three = 'three-bus-20kv-v1';
const simulationPath = '/simulation/fixed-case';
const runPath = '/api/simulation/run';
const historyPath = '/api/simulation/history';
const path = (item) => new URL(item.url()).pathname;
const actual = {};
const browser = await chromium.launch();
const page = await browser.newPage({ locale: 'zh-CN', viewport: { width: 1440, height: 1000 } });
page.setDefaultTimeout(20_000);

const action = (name) => page.getByRole('button', { name, exact: true });
const model = page.getByLabel('仿真模型');
const factor = page.getByRole('spinbutton', { name: '负载倍率' });
const input = (busId, field) => page.locator(`#simulation-${busId}-${field}`);
const topology = page.getByRole('region', { name: '三节点拓扑' }).first();
const detail = page.getByRole('region', { name: '运行详情' });
const detailButton = (runId) => action('查看运行详情 ' + runId);
const run = action('运行仿真');
let submissions = 0;
page.on('request', (item) => {
  if (path(item) === runPath && item.method() === 'POST') submissions++;
});

async function login(account) {
  await page.goto(base + '/auth/login');
  await page.locator('input[name=username]').fill(account.email);
  await page.locator('input[name=password]').fill(account.password);
  const profile = page.waitForResponse((item) => path(item) === '/api/auth/user');
  await page.getByRole('button').filter({ hasText: '登录' }).click();
  assert.equal((await (await profile).json()).authority, account.authority);
  await page.getByRole('menuitem', { name: /固定电网仿真/ }).click();
  await page.waitForURL('**' + simulationPath);
}

async function logout() {
  await page.getByRole('button', { name: /仿真工程师/ }).click();
  await page.getByRole('menuitem', { name: /退出/ }).click();
  await page.getByRole('button', { name: /确\s*[认定]/ }).click();
  await page.waitForURL('**/auth/login');
}

async function solve(label, expectedInput) {
  const pending = page.waitForResponse((item) => path(item) === runPath);
  await run.click();
  const response = await pending;
  assert.equal(response.status(), 200);
  assert.deepEqual(response.request().postDataJSON(), expectedInput);
  const result = await response.json();
  actual[label] = result;
  await page.getByText('仿真已收敛。', { exact: true }).waitFor();
  await detailButton(result.runId).waitFor();
  return result;
}

function loads(pA, qA, pB, qB) {
  return {
    caseId: three,
    loads: [
      { busId: 'BUS-A', pMw: pA, qMvar: qA },
      { busId: 'BUS-B', pMw: pB, qMvar: qB },
    ],
  };
}

function measurement(result, type, id, field) {
  return result[type].find((item) => item.id === id)[field];
}

async function holdCoreResponse(pattern) {
  let receive;
  let release;
  let finish;
  const captured = new Promise((resolve) => { receive = resolve; });
  const gate = new Promise((resolve) => { release = resolve; });
  const done = new Promise((resolve) => { finish = resolve; });
  await page.route(pattern, async (route) => {
    try {
      const response = await route.fetch();
      receive(response.status());
      await gate;
      await route.fulfill({ response });
    } catch {
      receive(undefined);
    } finally {
      finish();
    }
  }, { times: 1 });
  return { captured, release, done };
}

try {
  await login(accounts.engineer_a1);
  assert.equal(await factor.inputValue(), '1.0');
  await factor.fill('1.5');
  const two = await solve('twoBus', { caseId: fixed, loadFactor: 1.5 });
  await page.getByText('本次倍率 1.5 · 基准倍率 1.0').waitFor();
  await model.selectOption(three);
  assert.equal(await page.getByText('本次倍率 1.5 · 基准倍率 1.0').count(), 0);
  assert.equal(await input('BUS-B', 'p').inputValue(), '1');
  assert.equal(await input('BUS-B', 'q').inputValue(), '0.3');
  const initial = await solve('default', loads(1, 0.3, 1, 0.3));
  assert.equal(measurement(initial, 'buses', 'BUS-A', 'voltagePu').toFixed(6), '0.998395');
  assert.equal(measurement(initial, 'buses', 'BUS-B', 'voltagePu').toFixed(6), '0.997592');
  assert.deepEqual(await topology.locator('li strong').allTextContents(), [
    'BUS-SLACK', 'LINE-1', 'BUS-A', 'LINE-2', 'BUS-B',
  ]);
  assert.deepEqual(await topology.locator('li span').allTextContents(), [
    '1.000000 p.u.', '60.3983 %', '0.998395 p.u.', '30.2113 %', '0.997592 p.u.',
  ]);
  console.log('PASS real Core dual-bus regression, three-bus default and topology mapping');

  await input('BUS-B', 'q').fill('0.5');
  const onlyQ = await solve('bOnlyReactivePower', loads(1, 0.3, 1, 0.5));
  assert.ok(measurement(onlyQ, 'buses', 'BUS-B', 'voltagePu') <
    measurement(initial, 'buses', 'BUS-B', 'voltagePu'));
  await input('BUS-B', 'q').fill('0.3');
  await input('BUS-B', 'p').fill('1.5');
  const changedP = await solve('bActivePower', loads(1, 0.3, 1.5, 0.3));
  for (const id of ['LINE-1', 'LINE-2']) {
    assert.ok(measurement(changedP, 'lines', id, 'loadingPercent') >
      measurement(initial, 'lines', id, 'loadingPercent'));
  }
  await input('BUS-B', 'q').fill('0.5');
  const changedQ = await solve('bReactivePower', loads(1, 0.3, 1.5, 0.5));
  assert.ok(measurement(changedQ, 'buses', 'BUS-B', 'voltagePu') <
    measurement(changedP, 'buses', 'BUS-B', 'voltagePu'));
  await page.getByRole('region', { name: '三节点拓扑' }).first().screenshot({
    path: join(evidenceDir, 'three-bus-topology.png'),
  });

  const countBeforeInvalid = submissions;
  for (const invalid of ['', '-0.00001', '0.60001']) {
    await input('BUS-B', 'q').fill(invalid);
    await run.click();
    await page.getByText('请填写两个节点的 P 和 Q，并检查输入范围。').waitFor();
  }
  assert.equal(submissions, countBeforeInvalid);
  await input('BUS-A', 'p').fill('0');
  await input('BUS-A', 'q').fill('0');
  await input('BUS-B', 'p').fill('2');
  await input('BUS-B', 'q').fill('0.6');
  await solve('boundary', loads(0, 0, 2, 0.6));
  console.log('PASS real Core independent P and Q, accepted boundaries and browser rejection');

  await page.reload();
  const pendingDetail = page.waitForResponse((item) =>
    path(item) === historyPath + '/' + changedQ.runId,
  );
  await detailButton(changedQ.runId).click();
  actual.history = await (await pendingDetail).json();
  assert.deepEqual(actual.history.loads, changedQ.loads);
  assert.deepEqual(actual.history.result, changedQ);
  await detail.getByRole('region', { name: '三节点拓扑' }).waitFor();
  await detail.screenshot({ path: join(evidenceDir, 'three-bus-history.png') });
  await action('载入本次记录').click();
  assert.equal(await model.inputValue(), three);
  assert.equal(await input('BUS-B', 'p').inputValue(), '1.5');
  assert.equal(await input('BUS-B', 'q').inputValue(), '0.5');
  await page.getByText('已载入历史输入及结果。').waitFor();
  assert.equal(submissions, countBeforeInvalid + 1);
  await detailButton(two.runId).click();
  await action('载入本次记录').click();
  assert.equal(await model.inputValue(), fixed);
  assert.equal(await factor.inputValue(), '1.5');
  console.log('PASS real mixed history, reload and restore both models without resubmitting');

  const historyWait = await holdCoreResponse('**/api/simulation/history?*');
  await action('刷新历史').click();
  try {
    assert.equal(await historyWait.captured, 200);
    await page.getByText('历史查询超时，请重试。', { exact: true }).waitFor();
  } finally {
    historyWait.release();
  }
  await historyWait.done;
  await action('重试列表').click();
  await detailButton(changedQ.runId).waitFor();

  const detailPattern = '**/api/simulation/history/' + changedQ.runId;
  const detailWait = await holdCoreResponse(detailPattern);
  await detailButton(changedQ.runId).click();
  try {
    assert.equal(await detailWait.captured, 200);
    await detail.getByText('历史查询超时，请重试。', { exact: true }).waitFor();
  } catch (error) {
    console.error('History detail state:', await detail.innerText({ timeout: 1000 }).catch(() => 'closed'));
    throw error;
  } finally {
    detailWait.release();
  }
  await detailWait.done;
  await action('重试详情').click();
  await detail.getByRole('region', { name: '三节点拓扑' }).waitFor();
  console.log('PASS controlled browser history list and detail timeout, real Core retry succeeds');

  await model.selectOption(three);
  await page.route('**/api/simulation/run', (route) => route.fulfill({
    status: 504, json: { error: { code: 'SIMULATION_TIMEOUT' } },
  }), { times: 1 });
  await run.click();
  await page.getByText('仿真请求超时。请先查看历史记录，再决定是否重试。').waitFor();
  await solve('recoveredAfterControlledTimeout', loads(1, 0.3, 1, 0.3));
  console.log('PASS controlled browser timeout, real request succeeds on retry');

  const runWait = await holdCoreResponse('**/api/simulation/run');
  await run.click();
  try {
    assert.equal(await runWait.captured, 200);
    await model.selectOption(fixed);
  } finally {
    runWait.release();
  }
  await runWait.done;
  assert.equal(await page.getByRole('region', { name: '三节点拓扑' }).first().count(), 0);

  const accountWait = await holdCoreResponse(detailPattern);
  await detailButton(changedQ.runId).click();
  try {
    assert.equal(await accountWait.captured, 200);
    await logout();
    await login(accounts.engineer_a2);
    await page.getByText('暂无仿真历史。').waitFor();
  } finally {
    accountWait.release();
  }
  await accountWait.done;
  assert.equal(await model.inputValue(), fixed);
  assert.equal(await detail.count(), 0);
  assert.equal(await detailButton(changedQ.runId).count(), 0);
  console.log('PASS model and account switches while real Core responses are delayed');

  await writeFile(join(evidenceDir, 'browser-responses.json'), JSON.stringify(actual, null, 2));
} finally {
  await browser.close();
}
