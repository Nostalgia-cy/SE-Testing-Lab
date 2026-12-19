import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { join } from 'node:path';

const { chromium } = createRequire(import.meta.url)(process.env.PLAYWRIGHT_PACKAGE || 'playwright');
const accounts = JSON.parse(await readFile(process.env.ACCOUNTS_FILE, 'utf8'));
const evidence = JSON.parse(await readFile(join(process.env.U2_EVIDENCE_DIR, 'api-responses.json'), 'utf8'));
const base = process.env.U2_CONSOLE_URL;
let lastPage;
const pageLabel = (number) => new RegExp('第 ' + number + ' / ' + lastPage + ' 页');
const simulationPath = '/simulation/fixed-case';
const runPath = '/api/simulation/run';
const listPath = '/api/simulation/history';
const path = (response) => new URL(response.url()).pathname;
const browser = await chromium.launch();
const page = await browser.newPage({ locale: 'zh-CN' });
page.setDefaultTimeout(20_000);

async function login(account) {
  await page.goto(base + '/auth/login');
  await page.locator('input[name=username]').fill(account.email);
  await page.locator('input[name=password]').fill(account.password);
  const response = page.waitForResponse((item) => path(item) === '/api/auth/user');
  await page.getByRole('button').filter({ hasText: '登录' }).click();
  const profile = await response;
  assert.equal(profile.status(), 200);
  assert.equal((await profile.json()).authority, account.authority);
}

async function logout() {
  await page.getByRole('button', { name: /仿真工程师/ }).click();
  await page.getByRole('menuitem', { name: /退出/ }).click();
  await page.getByRole('button', { name: /确\s*[认定]/ }).click();
  await page.waitForURL('**/auth/login');
}

const action = (name) => page.getByRole('button', { name, exact: true });
const table = page.getByRole('table', { name: '仿真历史列表' });
const lastButton = page.getByRole('button', { name: /^末\s*页$/ });
const detail = page.getByRole('region', { name: '运行详情' });
const openDetail = (runId) => action('查看运行详情 ' + runId).click();
const run = action('运行仿真');
const factorInput = page.getByRole('spinbutton', { name: '负载倍率' });
const listRows = () => table.getByRole('row').count().then((rows) => rows - 1);
let posted = 0;
page.on('request', (item) => { if (path(item) === runPath && item.method() === 'POST') posted++; });

async function successfulRun(factor, expectedVoltage, expectedLoading, doubleClick = false) {
  await factorInput.fill(String(factor));
  const resultResponse = page.waitForResponse((item) => path(item) === runPath);
  const latestList = page.waitForResponse((item) => path(item) === listPath);
  if (doubleClick) {
    await run.evaluate((button) => { button.click(); button.click(); });
  } else {
    await run.click();
  }
  const response = await resultResponse;
  assert.equal(response.status(), 200);
  assert.equal(response.request().postDataJSON().loadFactor, factor);
  const result = await response.json();
  await (await latestList).finished();
  await table.getByRole('button', { name: '查看运行详情 ' + result.runId }).waitFor();
  await page.getByText('本次倍率 ' + factor + ' · 基准倍率 1.0').waitFor();
  const voltageRow = page.getByRole('row', { name: /^BUS-LOAD / }).first();
  const loadingRow = page.getByRole('row', { name: /^LINE-1 / }).first();
  assert.equal(await voltageRow.getByRole('cell').last().innerText(), expectedVoltage);
  assert.equal(await loadingRow.getByRole('cell').last().innerText(), expectedLoading);
  return result;
}

try {
  await page.goto(base + simulationPath);
  await page.waitForURL('**/auth/login*');
  await login(accounts.engineer_a1);
  await page.getByRole('menuitem', { name: /固定电网仿真/ }).click();
  await page.waitForURL('**/simulation/fixed-case');
  await table.waitFor();
  assert.equal(await factorInput.inputValue(), '1.0');
  const inputStyle = await factorInput.evaluate((input) => {
    const css = getComputedStyle(input);
    return { width: css.width, border: css.borderColor };
  });
  assert.equal(inputStyle.width, '100px');
  const [red, green, blue] = inputStyle.border.match(/\d+/g).map(Number);
  assert.ok(blue > green && green > red, 'the actual console should use a blue border');
  console.log('PASS U2-01 real initial factor and input style', inputStyle);

  const routes = '**/api/simulation/history?*';
  let unblock;
  const held = new Promise((resolve) => { unblock = resolve; });
  await page.route(routes, async (route) => {
    await held;
    await route.fulfill({ status: 500, json: { message: 'internal marker' } });
  }, { times: 1 });
  await action('刷新历史').click();
  await page.getByText('正在加载仿真历史').waitFor();
  unblock();
  await page.getByText('读取历史记录失败，请重试。').waitFor();
  assert.equal(await page.getByText('internal marker').count(), 0);
  await action('重试列表').click();
  await table.waitFor();
  assert.equal(await listRows(), 20);
  const pageText = await page.getByText(/第 1 \/ \d+ 页/).innerText();
  lastPage = Number(pageText.match(/\/ (\d+) 页/)[1]);
  await action('下一页').click();
  await page.getByText(pageLabel(2)).waitFor();
  if (lastPage > 2) await lastButton.click();
  await page.getByText(pageLabel(lastPage)).waitFor();
  assert.equal(await action('下一页').isDisabled(), true);
  assert.equal(await lastButton.isDisabled(), true);
  await action('上一页').click();
  await page.getByText(pageLabel(lastPage - 1)).waitFor();
  await lastButton.click();
  await page.getByText(pageLabel(lastPage)).waitFor();
  await action('刷新历史').click();
  await page.getByText(pageLabel(1)).waitFor();
  console.log('PASS U2-07/U2-09 browser loading, injected list failure, real retry and pagination');

  for (const value of ['', '0.4999', '1.5001']) {
    await factorInput.fill(value);
    await run.click();
    await page.getByText('请输入 0.5 至 1.5 之间的负载倍率。').waitFor();
  }
  assert.equal(posted, 0);
  const low = await successfulRun(0.5, '0.999600', '15.0753', true);
  assert.equal(posted, 1);
  const high = await successfulRun(1.5, '0.998798', '45.2623');
  assert.equal(posted, 2);
  assert.notEqual(low.runId, high.runId);
  await page.getByRole('cell', { name: '30.1627', exact: true }).waitFor();
  assert.equal(await page.getByText(low.runId, { exact: true }).count(), 1);
  console.log('PASS U2-02/U2-03/U2-04/U2-05 real UI run, validation, duplicate click, comparison', low.runId, high.runId);

  await openDetail(high.runId);
  await detail.getByRole('cell', { name: '45.2623', exact: true }).waitFor();
  await detail.getByText(high.runId, { exact: true }).waitFor();
  await detail.getByText('1.5', { exact: true }).waitFor();
  await detail.getByText('受理时间（UTC）', { exact: true }).waitFor();
  await detail.screenshot({ path: join(process.env.U2_EVIDENCE_DIR, 'history-success.png') });
  await action('关闭详情').click();

  console.log('PASS U2-08 browser success detail');
  if (evidence.realOutage) {
    const failure = evidence.realOutage.detail;
    const failedButton = action('查看运行详情 ' + failure.runId);
    if (!(await failedButton.count())) await lastButton.click();
    await failedButton.click();
    await detail.getByText(failure.errorCode, { exact: true }).waitFor();
    assert.equal(await detail.getByRole('table').count(), 0);
    await detail.screenshot({ path: join(process.env.U2_EVIDENCE_DIR, 'history-failure.png') });
    await action('关闭详情').click();
    console.log('PASS U2-08 browser actual downstream failure details', failure.runId);
  } else {
    const failedRecord = {
      runId: high.runId,
      caseId: high.caseId,
      loadFactor: high.loadFactor,
      createdAt: '2026-12-18T06:00:00Z',
      status: 'NOT_CONVERGED',
      errorCode: 'NOT_CONVERGED',
    };
    await page.route(routes, async (route) => {
      const response = await route.fetch();
      const data = await response.json();
      data.data = data.data.map((item) => item.runId === failedRecord.runId ? failedRecord : item);
      await route.fulfill({ response, json: data });
    }, { times: 1 });
    await page.route('**' + listPath + '/' + failedRecord.runId, (route) => route.fulfill({
      status: 200,
      json: failedRecord,
    }), { times: 1 });
    await action('刷新历史').click();
    await table.getByText('仿真未收敛', { exact: true }).waitFor();
    await openDetail(failedRecord.runId);
    await detail.getByText('NOT_CONVERGED', { exact: true }).waitFor();
    assert.equal(await detail.getByRole('table').count(), 0);
    await detail.screenshot({ path: join(process.env.U2_EVIDENCE_DIR, 'history-failure-controlled.png') });
    await action('关闭详情').click();
    console.log('PASS U2-08 controlled failed summary and detail, without a result');
  }

  await page.route('**/api/simulation/run', (route) => route.fulfill({
    status: 504,
    json: { error: { code: 'SIMULATION_TIMEOUT', message: 'internal marker' } },
  }), { times: 1 });
  await factorInput.fill('1.2');
  await run.click();
  await page.getByText('仿真请求超时。请先查看历史记录，再决定是否重试。').waitFor();
  assert.equal(await page.getByText('本次倍率 1.5 · 基准倍率 1.0').count(), 0);
  await action('刷新历史').click();
  await table.waitFor();
  const recovered = await successfulRun(1, '0.999199', '30.1627');
  console.log('PASS U2-06 browser injected timeout, cleared result, real recovery', recovered.runId);

  let releaseLate, capturedLate, completedLate;
  const lateGate = new Promise((resolve) => { releaseLate = resolve; });
  const lateCaptured = new Promise((resolve) => { capturedLate = resolve; });
  const lateCompleted = new Promise((resolve) => { completedLate = resolve; });
  await page.route('**' + listPath + '/' + recovered.runId, async (route) => {
    const response = await route.fetch();
    capturedLate();
    await lateGate;
    try { await route.fulfill({ response }); }
    catch { /* Navigation cancelled the old request. */ }
    finally { completedLate(); }
  }, { times: 1 });
  await openDetail(recovered.runId);
  await detail.getByText('正在加载运行详情').waitFor();
  await lateCaptured;
  await logout();
  await login(accounts.engineer_a2);
  await page.getByRole('menuitem', { name: /固定电网仿真/ }).click();
  await page.getByText('暂无仿真历史。').waitFor();
  releaseLate();
  await lateCompleted;
  assert.equal(await detail.count(), 0);
  assert.equal(await page.getByText(recovered.runId, { exact: true }).count(), 0);
  console.log('PASS U2-07/U2-12 same-browser account switch while a real history response is delayed');

  await logout();
  await login(accounts.tenant_admin_a);
  await page.waitForURL('**/home');
  assert.equal(await page.getByRole('menuitem', { name: /固定电网仿真/ }).count(), 0);
  await page.goto(base + simulationPath);
  await page.getByText(/未找到页面|访问被拒绝/).waitFor();
  assert.equal(await run.count(), 0);
  assert.equal(await table.count(), 0);
  console.log('PASS Sprint 1 regression, tenant admin cannot enter simulation');
} finally {
  await browser.close();
}
