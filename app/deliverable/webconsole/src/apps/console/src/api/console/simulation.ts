import type {
  ConvergedSimulationResult,
  SimulationRun,
  SimulationRunError,
} from '#/types/simulation';

import { apiCall } from '#/api/generated/client';
import { FIXED_CASE_ID } from '#/types/simulation';

const requestTimeout = 10_000;
const errorByStatus: Partial<Record<number, SimulationRunError>> = {
  400: 'invalidInput',
  401: 'loginRequired',
  403: 'forbidden',
  404: 'unknownCase',
  413: 'payloadTooLarge',
  415: 'unsupportedMediaType',
  503: 'unavailable',
  504: 'timeout',
};

function isRecord(value: unknown): value is Record<string, unknown> {
  return !!value && typeof value === 'object' && !Array.isArray(value);
}

function hasExpectedRows(
  value: unknown,
  ids: readonly string[],
  measurement: string,
) {
  return (
    Array.isArray(value) &&
    value.length === ids.length &&
    ids.every((id) =>
      value.some(
        (row) =>
          isRecord(row) &&
          row.id === id &&
          typeof row[measurement] === 'number' &&
          Number.isFinite(row[measurement]),
      ),
    )
  );
}

function isFixedCaseResult(value: unknown): value is ConvergedSimulationResult {
  return (
    isRecord(value) &&
    value.caseId === FIXED_CASE_ID &&
    value.converged === true &&
    typeof value.runId === 'string' &&
    /^[\da-f]{8}(?:-[\da-f]{4}){3}-[\da-f]{12}$/i.test(
      value.runId,
    ) &&
    hasExpectedRows(value.buses, ['BUS-SLACK', 'BUS-LOAD'], 'voltagePu') &&
    hasExpectedRows(value.lines, ['LINE-1'], 'loadingPercent')
  );
}

export async function runFixedCase(signal: AbortSignal): Promise<SimulationRun> {
  const controller = new AbortController();
  const cancel = () => controller.abort();
  if (signal.aborted) return { error: 'failed' };
  signal.addEventListener('abort', cancel, { once: true });

  let timer: ReturnType<typeof setTimeout> | undefined;
  // The page deadline also covers time spent refreshing an expired token.
  const deadline = new Promise<SimulationRun>((resolve) => {
    timer = setTimeout(() => {
      resolve({ error: 'timeout' });
      controller.abort();
    }, requestTimeout);
  });

  try {
    const response = apiCall(
      'post',
      '/api/simulation/run',
      {
        body: JSON.stringify({ caseId: FIXED_CASE_ID }),
        headers: { 'Content-Type': 'application/json' },
        signal: controller.signal,
        skipErrorHandler: true,
      },
      { responseReturn: 'raw', timeout: requestTimeout },
    ).then(({ data, status }): SimulationRun =>
      status === 200 && isFixedCaseResult(data) ? data : { error: 'failed' },
    );
    return await Promise.race([response, deadline]);
  } catch (error: unknown) {
    const response = isRecord(error) ? error.response : undefined;
    const status = isRecord(response) ? response.status : undefined;
    if (status === 422 && isRecord(response)) {
      const data = response.data;
      if (
        isRecord(data) &&
        isRecord(data.error) &&
        data.error.code === 'NOT_CONVERGED'
      ) {
        return { converged: false };
      }
    }
    if (typeof status === 'number') {
      return { error: errorByStatus[status] ?? 'failed' };
    }
    const timedOut =
      isRecord(error) &&
      (error.code === 'ECONNABORTED' || error.code === 'ETIMEDOUT');
    return { error: timedOut ? 'timeout' : 'failed' };
  } finally {
    clearTimeout(timer);
    signal.removeEventListener('abort', cancel);
  }
}
