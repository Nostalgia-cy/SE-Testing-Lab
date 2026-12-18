import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readFile, writeFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { join } from 'node:path';

const { chromium } = createRequire(import.meta.url)(process.env.PLAYWRIGHT_PACKAGE || 'playwright');
const account = JSON.parse(await readFile(process.env.ACCOUNTS_FILE, 'utf8')).engineer_a1;
assert.equal(account.authority, 'SIMULATION_ENGINEER');
const base = new URL(process.env.U2_CONSOLE_URL);
assert.equal(base.origin, 'http://127.0.0.1:28300');
const evidenceDirectory = process.env.U2_EVIDENCE_DIR;
const solver = 'sconnect-u2-simulation';
const caseId = 'two-bus-20kv-v1';
const loadFactor = 1.2;
const historyPath = '/api/simulation/history';
const runPath = '/api/simulation/run';

function docker(...args) {
  return execFileSync('docker', args, { encoding: 'utf8', timeout: 8_000 }).trim();
}

function solverState() {
  return JSON.parse(docker('inspect', solver))[0];
}

const fixture = solverState();
assert.equal(fixture.Name, '/' + solver);
assert.deepEqual(Object.keys(fixture.NetworkSettings.Networks), ['sconnect-u2-net']);
assert.ok(fixture.Mounts.some((mount) =>
  mount.Destination === '/app/simulation' &&
  mount.RW === false));
assert.ok(fixture.State.Running && !fixture.State.Paused);
assert.equal(fixture.State.Health.Status, 'healthy');

let pauseAttempted = false;
function resumeSolver() {
  if (!pauseAttempted) return;
  if (solverState().State.Paused) docker('unpause', solver);
  pauseAttempted = false;
}
function onSignal() {
  try {
    resumeSolver();
  } finally {
    process.exit(1);
  }
}
process.on('SIGINT', onSignal);
process.on('SIGTERM', onSignal);

const browser = await chromium.launch();
const page = await browser.newPage({ locale: 'zh-CN' });
page.setDefaultTimeout(20_000);
const action = (name) => page.getByRole('button', { name, exact: true });
const path = (response) => new URL(response.url()).pathname;
const waitResponse = (pathname) => page.waitForResponse((response) => path(response) === pathname);
const table = page.getByRole('table', { name: '仿真历史列表' });
const detail = page.getByRole('region', { name: '运行详情' });

try {
  await page.goto(new URL('/auth/login', base).href);
  await page.locator('input[name=username]').fill(account.email);
  await page.locator('input[name=password]').fill(account.password);
  const profile = waitResponse('/api/auth/user');
  await page.getByRole('button').filter({ hasText: '登录' }).click();
  const user = await profile;
  assert.equal(user.status(), 200);
  assert.equal((await user.json()).authority, account.authority);

  const initial = waitResponse(historyPath);
  await page.getByRole('menuitem', { name: /固定电网仿真/ }).click();
  const initialReply = await initial;
  assert.equal(initialReply.status(), 200);
  const before = await initialReply.json();
  assert.ok(before.totalElements > 0);
  await table.waitFor();
  await page.getByRole('spinbutton', { name: '负载倍率' }).fill(String(loadFactor));

  let whilePaused, failureResponse, failureMs;
  const afterRunHistory = waitResponse(historyPath);
  try {
    pauseAttempted = true;
    docker('pause', solver);
    assert.ok(solverState().State.Paused);

    // The first history refresh after pausing covers list reads during downtime.
    await action('刷新历史').click();
    const check = await afterRunHistory;
    assert.equal(check.status(), 200);
    whilePaused = await check.json();
    assert.deepEqual(whilePaused, before);
    await table.waitFor();

    const started = performance.now();
    const failure = waitResponse(runPath);
    await action('运行仿真').click();
    failureResponse = await failure;
    failureMs = Math.round(performance.now() - started);
  } finally {
    resumeSolver();
  }

  assert.ok(solverState().State.Running && !solverState().State.Paused);
  const failureStatus = failureResponse.status();
  const expectedCode = { 503: 'SIMULATION_UNAVAILABLE', 504: 'SIMULATION_TIMEOUT' }[failureStatus];
  assert.ok(expectedCode, 'Core should classify the paused solver as an availability or timeout failure');
  assert.deepEqual(failureResponse.request().postDataJSON(), { caseId, loadFactor });
  const failureBody = await failureResponse.json();
  assert.equal(failureBody.error.code, expectedCode);
  console.log('PASS U2-06 history remained readable during solver pause, POST returned', failureStatus, expectedCode, failureMs + 'ms');

  const errorText = {
    503: '仿真服务暂不可用，请稍后重试。',
    504: '仿真请求超时。请先查看历史记录，再决定是否重试。',
  }[failureStatus];
  await page.getByText(errorText, { exact: true }).waitFor();
  assert.equal(await page.locator('[aria-labelledby="simulation-node-voltages"]').count(), 0);

  await table.waitFor();
  const after = waitResponse(historyPath);
  await action('刷新历史').click();
  const afterReply = await after;
  assert.equal(afterReply.status(), 200);
  const failurePage = await afterReply.json();
  assert.equal(failurePage.totalElements, before.totalElements + 1);
  const added = failurePage.data.filter((item) => !before.data.some(({ runId }) => runId === item.runId));
  assert.equal(added.length, 1);
  const summary = added[0];
  assert.equal(summary.caseId, caseId);
  assert.equal(summary.loadFactor, loadFactor);
  assert.equal(summary.status, expectedCode);
  assert.equal(summary.errorCode, expectedCode);
  assert.ok(summary.createdAt.endsWith('Z'));
  assert.deepEqual(Object.keys(summary).sort(), ['caseId', 'createdAt', 'errorCode', 'loadFactor', 'runId', 'status']);

  const readDetail = waitResponse(historyPath + '/' + summary.runId);
  await action('查看运行详情 ' + summary.runId).click();
  const detailReply = await readDetail;
  assert.equal(detailReply.status(), 200);
  const failedDetail = await detailReply.json();
  assert.deepEqual(failedDetail, summary);
  await detail.getByText(expectedCode, { exact: true }).waitFor();
  assert.equal(await detail.getByRole('table').count(), 0);
  await detail.screenshot({ path: join(evidenceDirectory, 'history-failure-live.png') });
  await action('关闭详情').click();
  console.log('PASS U2-08 failed summary and detail persisted the safe code and no result', summary.runId);

  const recovery = waitResponse(runPath);
  const replayHistory = waitResponse(historyPath);
  await action('运行仿真').click();
  const recoveryReply = await recovery;
  assert.equal(recoveryReply.status(), 200);
  assert.deepEqual(recoveryReply.request().postDataJSON(), { caseId, loadFactor });
  const recovered = await recoveryReply.json();
  assert.equal(recovered.loadFactor, loadFactor);
  assert.equal(recovered.converged, true);
  assert.notEqual(recovered.runId, summary.runId);
  await page.getByText('仿真已收敛。', { exact: true }).waitFor();
  const afterRecovery = await replayHistory;
  assert.equal(afterRecovery.status(), 200);
  const recoveryPage = await afterRecovery.json();
  assert.equal(recoveryPage.totalElements, before.totalElements + 2);
  assert.equal(recoveryPage.data[0].runId, recovered.runId);
  assert.equal(recoveryPage.data[0].status, 'SUCCESS');
  assert.deepEqual(recoveryPage.data.find((item) => item.runId === summary.runId), summary);
  assert.ok(!solverState().State.Paused);
  console.log('PASS U2-06/U2-10 recovered the same factor, stored SUCCESS, and retained the failure', recovered.runId);

  await writeFile(join(evidenceDirectory, 'live-outage-responses.json'), JSON.stringify({
    environment: { core: '8f13a3b', solver: '2ead691', container: fixture.Id },
    expectedInput: { caseId, loadFactor },
    historyWhilePaused: { http: 200, totalElements: whilePaused.totalElements },
    failedRun: { http: failureStatus, elapsedMs: failureMs, body: failureBody },
    persistedSummary: summary,
    persistedDetail: failedDetail,
    recoveredRun: { http: 200, body: recovered },
    recoveredSummary: recoveryPage.data[0],
    historyTotalElements: { before: before.totalElements, afterFailure: failurePage.totalElements, afterRecovery: recoveryPage.totalElements },
  }, null, 2) + '\n');
} finally {
  try { resumeSolver(); }
  finally { await browser.close(); }
}
