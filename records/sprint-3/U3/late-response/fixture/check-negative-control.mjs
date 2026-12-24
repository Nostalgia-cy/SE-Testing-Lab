// 隔离负控夹具检查器（fixture only）。
// 口径与真实页面最终 DOM 断言一致：运行详情 region 中必须显示 B 的 runId、算例、负载倍率，
// 加载状态已结束，且不出现 A 的旧内容（runId、算例、节点负载）。
// 负控（broken）必须被识别为“迟到 A 覆盖已显示的 B”；guarded 对照必须无违规。
// 退出码 0 表示“负控识别成功 + 对照通过”，只说明夹具检查有效，不代表真实产品通过或失败。
import { fileURLToPath, pathToFileURL } from 'node:url';
import { dirname, join } from 'node:path';
import { createRequire } from 'node:module';

const here = dirname(fileURLToPath(import.meta.url));
const require = createRequire(import.meta.url);

const PLAYWRIGHT_PACKAGE = process.env.PLAYWRIGHT_PACKAGE ?? 'playwright-core';
const PLAYWRIGHT_EXECUTABLE = process.env.PLAYWRIGHT_EXECUTABLE || undefined;
const { chromium } = require(PLAYWRIGHT_PACKAGE);

const RUN_A = {
  runId: '11111111-1111-4111-8111-111111111111',
  caseId: 'three-bus-20kv-v1',
  loads: ['BUS-A', 'BUS-B'],
};
const RUN_B = {
  runId: '22222222-2222-4222-8222-222222222222',
  caseId: 'two-bus-20kv-v1',
  loadFactor: '1.5',
};
const fixtureUrl = pathToFileURL(join(here, 'late-response-fixture.html'));

async function inspectFinalDom(page) {
  const detail = page.getByRole('region', { name: '运行详情' });
  const violations = [];
  const read = async (label) => {
    const loc = detail.locator(`dt:has-text("${label}") + dd`);
    return (await loc.count()) > 0 ? (await loc.first().innerText()).trim() : null;
  };

  const runId = await read('运行编号');
  const caseId = await read('算例');
  const loadFactor = await read('负载倍率');
  const loadFactorCount = await detail.locator('dt:has-text("负载倍率")').count();

  if (runId !== RUN_B.runId) violations.push(`运行编号为 ${runId}，不是 B 的 ${RUN_B.runId}`);
  if (caseId !== RUN_B.caseId) violations.push(`算例为 ${caseId}，不是 B 的 ${RUN_B.caseId}`);
  if (loadFactorCount !== 1 || loadFactor !== RUN_B.loadFactor) {
    violations.push(`负载倍率为 ${loadFactorCount} 项 / ${loadFactor}，不是 B 的 1 项 / ${RUN_B.loadFactor}`);
  }
  const stillLoading = await detail.getByText('正在加载运行详情', { exact: true }).count();
  if (stillLoading !== 0) violations.push('加载状态未结束（仍显示“正在加载运行详情”）');

  for (const [name, text] of [
    ['A 的 runId', RUN_A.runId],
    ['A 的算例', RUN_A.caseId],
    ...RUN_A.loads.map((busId) => [`A 的节点 ${busId}`, busId]),
  ]) {
    const count = await detail.getByText(text, { exact: true }).count();
    if (count !== 0) violations.push(`详情中仍出现 ${name}（${text}）`);
  }
  return { runId, caseId, loadFactor, violations };
}

async function runMode(browser, mode) {
  const page = await browser.newPage();
  await page.goto(`${fixtureUrl.href}?mode=${mode}`);
  const detail = page.getByRole('region', { name: '运行详情' });

  await page.getByRole('button', { name: `查看运行详情 ${RUN_A.runId}` }).click();
  await page.waitForTimeout(40);
  await page.getByRole('button', { name: `查看运行详情 ${RUN_B.runId}` }).click();

  // 证明在迟到的 A 落地之前，B 已经真实显示在详情里。
  let bShownBeforeLateA = true;
  try {
    await detail.getByText(RUN_B.runId, { exact: true }).waitFor({ timeout: 3000 });
  } catch {
    bShownBeforeLateA = false;
  }
  await page.waitForSelector('html[data-state="settled"]', { timeout: 5000 });
  const result = await inspectFinalDom(page);
  const selectedRunId = await page.getByRole('button', { name: `查看运行详情 ${RUN_A.runId}` }).getAttribute('aria-expanded');
  await page.close();
  return { mode, bShownBeforeLateA, selectedRunId, ...result };
}

const browser = await chromium.launch({ executablePath: PLAYWRIGHT_EXECUTABLE, headless: true });
let ok = false;
try {
  const broken = await runMode(browser, 'broken');
  console.log(`[fixture] mode=broken：B 先显示=${broken.bShownBeforeLateA}，最终运行编号=${broken.runId}，算例=${broken.caseId}`);
  console.log(`[fixture] mode=broken 违规项（${broken.violations.length}）：${broken.violations.join('；') || '无'}`);
  const detected = broken.bShownBeforeLateA && broken.violations.length > 0;
  console.log(`[fixture] mode=broken => ${detected ? 'NEGATIVE CONTROL DETECTED（负控识别成功；仅夹具，不是产品缺陷，不是 TDD 红灯）' : '未识别到负控（夹具失效）'}`);

  const guarded = await runMode(browser, 'guarded');
  console.log(`[fixture] mode=guarded：B 先显示=${guarded.bShownBeforeLateA}，最终运行编号=${guarded.runId}，算例=${guarded.caseId}`);
  console.log(`[fixture] mode=guarded 违规项（${guarded.violations.length}）：${guarded.violations.join('；') || '无'}`);
  const controlClean = guarded.bShownBeforeLateA && guarded.violations.length === 0;
  console.log(`[fixture] mode=guarded => ${controlClean ? '对照无违规' : '对照失败'}`);

  ok = detected && controlClean;
} finally {
  await browser.close();
}
console.log(`[fixture] RESULT：${ok ? '负控识别成功且对照通过（exit 0 仅表示夹具检查有效）' : '夹具检查失败（exit 1）'}`);
process.exit(ok ? 0 : 1);
