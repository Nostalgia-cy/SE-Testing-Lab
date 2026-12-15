import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { createRequire } from 'node:module';

const require = createRequire(
  new URL('../U1-a/preview/package.json', import.meta.url),
);
const { chromium } = require('playwright');
const baseURL = new URL(process.env.U1B_CONSOLE_URL ?? 'http://127.0.0.1:28100');
const accountsFile =
  process.env.U1B_ACCOUNTS ??
  new URL('../../../deploy/.local/test-accounts.json', import.meta.url);
const fixture = JSON.parse(await readFile(accountsFile, 'utf8'));

async function login(page, account) {
  await page.goto(new URL('/auth/login', baseURL).href);
  await page.locator('input[name=username]').fill(account.email);
  await page.locator('input[name=password]').fill(account.password);
  const [response] = await Promise.all([
    page.waitForResponse(
      (item) => new URL(item.url()).pathname === '/api/auth/user',
      { timeout: 15_000 },
    ),
    page.getByRole('button').filter({ hasText: '登录' }).click(),
  ]);
  assert.equal(response.status(), 200);
  assert.equal((await response.json()).authority, account.authority);
}

async function runCase(page) {
  const [response] = await Promise.all([
    page.waitForResponse(
      (item) =>
        item.request().method() === 'POST' &&
        new URL(item.url()).pathname === '/api/simulation/run',
    ),
    page.getByRole('button', { name: '运行仿真' }).click(),
  ]);
  assert.equal(response.status(), 200);
  assert.deepEqual(response.request().postDataJSON(), {
    caseId: 'two-bus-20kv-v1',
  });
  const result = await response.json();
  assert.equal(result.converged, true);
  await page.getByText(result.runId, { exact: true }).waitFor();
  for (const value of ['1.000000', '0.999199', '30.1627']) {
    await page.getByRole('cell', { name: value, exact: true }).waitFor();
  }
  return result.runId;
}

const browser = await chromium.launch();
try {
  const page = await browser.newPage({ locale: 'zh-CN' });
  const paths = new Set();
  page.on('request', (request) => paths.add(new URL(request.url()).pathname));

  await login(page, fixture.engineer);
  await page.getByRole('menuitem', { name: /固定电网仿真/ }).click();
  await page.waitForURL('**/simulation/fixed-case');
  assert.equal(paths.has('/api/system/params'), false);
  const first = await runCase(page);
  const second = await runCase(page);
  assert.notEqual(first, second);
  assert.equal(await page.getByText(first, { exact: true }).count(), 0);
  console.log('PASS engineer menu, two HTTP 200 runs, display precision and cleared first run');
  console.log('runId', first, second);

  if (process.env.U1B_SCREENSHOT) {
    await page.getByText('登录成功', { exact: true }).waitFor({ state: 'hidden' });
    await page
      .locator('.ant-card')
      .filter({ has: page.getByRole('button', { name: '运行仿真' }) })
      .first()
      .screenshot({ path: process.env.U1B_SCREENSHOT });
  }

  await page.getByRole('button', { name: /仿真工程师/ }).click();
  await page.getByRole('menuitem', { name: /退出/ }).click();
  await page.getByRole('button', { name: /确\s*[认定]/ }).click();
  await page.waitForURL('**/auth/login');
  assert.equal(await page.getByText(second, { exact: true }).count(), 0);

  await login(page, fixture.tenant_admin);
  await page.waitForURL('**/home');
  assert.equal(
    await page.getByRole('menuitem', { name: /固定电网仿真/ }).count(),
    0,
  );
  await page.goto(new URL('/simulation/fixed-case', baseURL).href);
  await page.waitForLoadState('networkidle');
  assert.equal(await page.getByRole('button', { name: '运行仿真' }).count(), 0);
  assert.equal(await page.getByText(second, { exact: true }).count(), 0);
  console.log('PASS same browser: switched to tenant admin, route denied and prior result absent');
} finally {
  await browser.close();
}
