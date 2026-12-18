import { expect, test } from '@playwright/test';

if (process.env.PLAYWRIGHT_BASE_URL) {
  test.use({ baseURL: process.env.PLAYWRIGHT_BASE_URL });
}

const preview = '/tests/simulation-preview.html';

test('shows the default multiplier and compares both allowed endpoints with the reference', async ({
  page,
}) => {
  await page.goto(preview + '?multiplier');
  const multiplier = page.getByRole('spinbutton', { name: '负载倍率' });
  const run = page.getByRole('button', { name: '运行仿真' });
  await expect(multiplier).toHaveValue('1.0');
  for (const [factor, loading] of [['0.5', '15.0753'], ['1.5', '45.2623']]) {
    await multiplier.fill(factor);
    await run.click();
    await expect(multiplier).toBeDisabled();
    await expect(page.getByRole('table')).toHaveCount(0);
    await expect(page.getByText(`本次倍率 ${factor} · 基准倍率 1.0`)).toBeVisible();
    await expect(page.getByRole('cell', { name: loading, exact: true })).toBeVisible();
    await expect(page.getByRole('cell', { name: '30.1627', exact: true })).toBeVisible();
  }
});

test('keeps empty or out-of-range input out of the calculation', async ({ page }) => {
  await page.goto(preview + '?multiplier');
  const multiplier = page.getByRole('spinbutton', { name: '负载倍率' });
  const run = page.getByRole('button', { name: '运行仿真' });
  for (const value of ['', '0.49999', '1.50001']) {
    await multiplier.fill(value);
    await run.click();
    await expect(multiplier).toHaveAttribute('aria-invalid', 'true');
    await expect(page.getByText('请输入 0.5 至 1.5 之间的负载倍率。')).toBeVisible();
    await expect(page.getByRole('table')).toHaveCount(0);
    await expect(run).toBeEnabled();
  }
  await multiplier.fill('1');
  await run.click();
  await expect(page.getByText('仿真已收敛。')).toBeVisible();
});

test('runs the fixed case and prevents repeat submissions while pending', async ({
  page,
}) => {
  await page.goto(preview);
  const run = page.getByRole('button', { name: '运行仿真' });
  await expect(page.getByText('页面预览 · 模拟数据')).toBeVisible();
  await expect(page.getByText('固定小型电网（示例）')).toBeVisible();
  await expect(page.getByRole('table')).toHaveCount(0);

  await run.click();

  await expect(run).toBeDisabled();
  await expect(page.getByText('正在运行仿真')).toBeVisible();
  await expect(page.getByText('仿真已收敛。')).toBeVisible();
  await expect(
    page.getByRole('columnheader', { name: '电压（p.u.）' }),
  ).toBeVisible();
  await expect(
    page.getByRole('columnheader', { name: '负载率（%）' }),
  ).toBeVisible();
  await expect(
    page.getByRole('cell', { name: '1.021000', exact: true }),
  ).toBeVisible();
  await expect(
    page.getByRole('cell', { name: '42.6000', exact: true }),
  ).toBeVisible();
  await expect(page.getByText('875273ae-d5c2-45b2-8d09-a69fab2749c6')).toBeVisible();
  await expect(run).toBeEnabled();
});

test('clears previous results as soon as another calculation starts', async ({
  page,
}) => {
  await page.goto(preview + '?outcome=retry');
  const run = page.getByRole('button', { name: '运行仿真' });
  await run.click();
  await expect(
    page.getByRole('cell', { name: '1.021000', exact: true }),
  ).toBeVisible();

  await run.click();

  await expect(page.getByText('正在运行仿真')).toBeVisible();
  await expect(page.getByRole('table')).toHaveCount(0);
  await expect(page.getByText('仿真运行失败，请重试。')).toBeVisible();
  await expect(page.getByRole('table')).toHaveCount(0);
  await expect(run).toBeEnabled();
});

for (const [outcome, message] of [
  ['forbidden', '当前账号没有运行仿真的权限。'],
  ['timeout', '仿真请求超时，请重试。'],
  ['nonconverged', '仿真未收敛。'],
]) {
  test(`reports ${outcome} without showing result tables`, async ({ page }) => {
    await page.goto(preview + '?outcome=' + outcome);
    const run = page.getByRole('button', { name: '运行仿真' });
    await run.click();

    await expect(page.getByText(message)).toBeVisible();
    await expect(page.getByRole('table')).toHaveCount(0);
    await expect(run).toBeEnabled();
  });
}

test('supports keyboard operation and keeps both tables in a narrow viewport', async ({
  page,
}) => {
  const width = 390;
  await page.setViewportSize({ width, height: 844 });
  await page.goto(preview);

  const run = page.getByRole('button', { name: '运行仿真' });
  await page.keyboard.press('Tab');
  await expect(run).toBeFocused();
  await page.keyboard.press('Enter');

  await expect(page.getByText('仿真已收敛。')).toBeVisible();
  await expect(page.getByRole('table')).toHaveCount(2);
  const contentWidth = await page.evaluate(
    () => document.documentElement.scrollWidth,
  );
  expect(contentWidth).toBeLessThanOrEqual(width);
});
