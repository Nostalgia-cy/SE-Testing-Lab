import assert from 'node:assert/strict';
import { registerHooks } from 'node:module';
import test from 'node:test';

const clientModule =
  'data:text/javascript,export const requestClient = { request() { throw new Error("Unexpected request"); } };';
const modules = new Map([
  ['#/api/request', clientModule],
  ['#/api/generated/client', new URL('../src/api/generated/client.ts', import.meta.url).href],
  ['#/types/simulation', new URL('../src/types/simulation.ts', import.meta.url).href],
]);
const { requestClient } = await import(clientModule);
const hooks = registerHooks({
  resolve(specifier, context, nextResolve) {
    return nextResolve(modules.get(specifier) ?? specifier, context);
  },
});
const { runFixedCase } = await import('../src/api/console/simulation.ts');
hooks.deregister();

const validResult = {
  runId: '875273ae-d5c2-45b2-8d09-a69fab2749c6',
  caseId: 'two-bus-20kv-v1',
  converged: true,
  buses: [
    { id: 'BUS-LOAD', voltagePu: 0.9991989968543008 },
    { id: 'BUS-SLACK', voltagePu: 1 },
  ],
  lines: [{ id: 'LINE-1', loadingPercent: 30.16272930776498 }],
};

function coreError(status, data) {
  return { response: { status, data } };
}

test('posts the fixed case through the authenticated core client', async (t) => {
  const request = t.mock.method(requestClient, 'request', async () => ({
    data: validResult,
    status: 200,
  }));

  const result = await runFixedCase(new AbortController().signal);

  assert.deepEqual(result, validResult);
  assert.equal(request.mock.callCount(), 1);
  const [url, config] = request.mock.calls[0].arguments;
  assert.equal(url, '/simulation/run');
  assert.equal(config.method, 'POST');
  assert.equal(config.data, '{"caseId":"two-bus-20kv-v1"}');
  assert.equal(config.headers['Content-Type'], 'application/json');
  assert.equal(config.responseReturn, 'raw');
  assert.equal(config.skipErrorHandler, true);
  assert.equal(config.timeout, 10_000);
  assert.ok(config.signal instanceof AbortSignal);
});

test('rejects invalid success bodies without displaying a partial result', async (t) => {
  let response;
  t.mock.method(requestClient, 'request', async () => response);

  for (const [status, data] of [
    [201, validResult],
    [200, null],
    [200, { ...validResult, runId: '' }],
    [200, { ...validResult, caseId: 'unknown' }],
    [200, { ...validResult, converged: false }],
    [200, { ...validResult, buses: [validResult.buses[0], validResult.buses[0]] }],
    [200, { ...validResult, lines: [{ id: 'LINE-1', loadingPercent: '30.16' }] }],
  ]) {
    response = { data, status };
    assert.deepEqual(await runFixedCase(new AbortController().signal), {
      error: 'failed',
    });
  }
});

test('maps each core rejection to a page status without returning response text', async (t) => {
  let failure;
  t.mock.method(requestClient, 'request', async () => {
    throw failure;
  });

  for (const [status, error] of [
    [400, 'invalidInput'],
    [401, 'loginRequired'],
    [403, 'forbidden'],
    [404, 'unknownCase'],
    [413, 'payloadTooLarge'],
    [415, 'unsupportedMediaType'],
    [422, 'failed'],
    [502, 'failed'],
    [503, 'unavailable'],
    [504, 'timeout'],
  ]) {
    failure = coreError(status, { message: 'diagnostic detail' });
    assert.deepEqual(await runFixedCase(new AbortController().signal), { error });
  }
  failure = coreError(422, {
    error: { code: 'NOT_CONVERGED', message: 'diagnostic detail' },
  });
  assert.deepEqual(await runFixedCase(new AbortController().signal), {
    converged: false,
  });
});

test('enforces the page deadline even when the shared client is waiting', async (t) => {
  t.mock.timers.enable({ apis: ['setTimeout'] });
  let transportSignal;
  t.mock.method(requestClient, 'request', (_url, config) => {
    transportSignal = config.signal;
    return new Promise(() => {});
  });

  const run = runFixedCase(new AbortController().signal);
  t.mock.timers.tick(10_000);

  assert.deepEqual(await run, { error: 'timeout' });
  assert.equal(transportSignal.aborted, true);
});

test('cancels a pending transport when its page is disposed', async (t) => {
  const page = new AbortController();
  let transportSignal;
  t.mock.method(requestClient, 'request', (_url, config) => {
    transportSignal = config.signal;
    return new Promise((_resolve, reject) => {
      transportSignal.addEventListener('abort', () => reject(transportSignal.reason));
    });
  });

  const run = runFixedCase(page.signal);
  page.abort();

  await run;
  assert.equal(transportSignal.aborted, true);
});
