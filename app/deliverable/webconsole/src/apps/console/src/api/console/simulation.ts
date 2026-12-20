import type {
  ConvergedSimulationResult,
  SimulationHistoryDetail,
  SimulationHistoryError,
  SimulationHistoryItem,
  SimulationHistoryPage,
  SimulationHistoryResponse,
  SimulationLoad,
  SimulationRun,
  SimulationRunError,
  ThreeBusSimulationResult,
} from '#/types/simulation';

import { apiCall } from '#/api/generated/client';
import {
  DEFAULT_LOAD_FACTOR,
  FIXED_CASE_ID,
  isValidLoadFactor,
  LOAD_BUS_IDS,
  SIMULATION_HISTORY_FAILURES,
  THREE_BUS_CASE_ID,
  THREE_BUS_LINE_IDS,
  THREE_BUS_NODE_IDS,
} from '#/types/simulation';

const requestTimeout = 10_000;
const pageDeadline = Symbol('simulation page deadline');
const runIdPattern = /^[\da-f]{8}(?:-[\da-f]{4}){3}-[\da-f]{12}$/i;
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
    runIdPattern.test(value.runId) &&
    hasExpectedRows(value.buses, ['BUS-SLACK', 'BUS-LOAD'], 'voltagePu') &&
    hasExpectedRows(value.lines, ['LINE-1'], 'loadingPercent')
  );
}

function isLoadSnapshot(value: unknown): value is SimulationLoad[] {
  return (
    Array.isArray(value) &&
    value.length === 2 &&
    LOAD_BUS_IDS.every((id) =>
      value.some(
        (load) =>
          isRecord(load) &&
          Object.keys(load).length === 3 &&
          load.busId === id &&
          typeof load.pMw === 'number' &&
          load.pMw >= 0 &&
          load.pMw <= 2 &&
          typeof load.qMvar === 'number' &&
          load.qMvar >= 0 &&
          load.qMvar <= 0.6,
      ),
    )
  );
}

function isThreeBusResult(
  value: unknown,
  expectedLoads: readonly SimulationLoad[],
): value is ThreeBusSimulationResult {
  if (!isRecord(value)) return false;
  const loads = value.loads;
  return (
    value.caseId === THREE_BUS_CASE_ID &&
    value.converged === true &&
    typeof value.runId === 'string' &&
    runIdPattern.test(value.runId) &&
    !('loadFactor' in value) &&
    isLoadSnapshot(loads) &&
    expectedLoads.every(({ busId, pMw, qMvar }) =>
      loads.some((row) => row.busId === busId && row.pMw === pMw && row.qMvar === qMvar),
    ) &&
    hasExpectedRows(value.buses, THREE_BUS_NODE_IDS, 'voltagePu') &&
    hasExpectedRows(value.lines, THREE_BUS_LINE_IDS, 'loadingPercent')
  );
}

function isHistoryItem(value: unknown): value is SimulationHistoryItem {
  return (
    isRecord(value) &&
    typeof value.runId === 'string' &&
    runIdPattern.test(value.runId) &&
    (value.caseId === FIXED_CASE_ID
      ? !('loads' in value) && isValidLoadFactor(value.loadFactor)
      : value.caseId === THREE_BUS_CASE_ID &&
        !('loadFactor' in value) &&
        isLoadSnapshot(value.loads)) &&
    typeof value.createdAt === 'string' &&
    value.createdAt.endsWith('Z') &&
    Number.isFinite(Date.parse(value.createdAt)) &&
    (value.status === 'SUCCESS'
      ? value.errorCode === undefined
      : value.errorCode === value.status &&
        SIMULATION_HISTORY_FAILURES.some((status) => status === value.status))
  );
}

function isHistoryPage(
  value: unknown,
  page: number,
  pageSize: number,
): value is SimulationHistoryPage {
  return (
    isRecord(value) &&
    Array.isArray(value.data) &&
    value.data.length <= pageSize &&
    value.data.every((item) => isHistoryItem(item) && !('result' in item)) &&
    new Set(value.data.map((item) => item.runId.toLowerCase())).size ===
      value.data.length &&
    typeof value.hasNext === 'boolean' &&
    typeof value.totalElements === 'number' &&
    Number.isSafeInteger(value.totalElements) &&
    value.totalElements >= value.data.length &&
    typeof value.totalPages === 'number' &&
    Number.isSafeInteger(value.totalPages) &&
    value.totalPages === Math.ceil(value.totalElements / pageSize) &&
    value.hasNext === (page + 1 < value.totalPages) &&
    (value.data.length > 0) === (page < value.totalPages)
  );
}

function isHistoryDetail(value: unknown): value is SimulationHistoryDetail {
  const result = isRecord(value) ? value.result : undefined;
  if (!isHistoryItem(value)) return false;
  if (value.status !== 'SUCCESS') return result === undefined;
  if (
    !isRecord(result) ||
    typeof result.runId !== 'string' ||
    result.runId.toLowerCase() !== value.runId.toLowerCase()
  ) {
    return false;
  }
  if (value.caseId === FIXED_CASE_ID) {
    return (
      isFixedCaseResult(result) &&
      !('loads' in result) &&
      result.loadFactor === value.loadFactor
    );
  }
  return isThreeBusResult(result, value.loads);
}

const historyErrorByStatus: Partial<Record<number, SimulationHistoryError>> = {
  400: 'invalidInput',
  401: 'loginRequired',
  403: 'forbidden',
  404: 'notFound',
  504: 'timeout',
};

async function withSimulationDeadline<T>(
  signal: AbortSignal,
  request: (transportSignal: AbortSignal) => Promise<T>,
): Promise<T> {
  if (signal.aborted) throw signal.reason;

  const controller = new AbortController();
  const cancel = () => controller.abort(signal.reason);
  const aborted = new Promise<never>((_, reject) => {
    controller.signal.addEventListener(
      'abort',
      () => reject(controller.signal.reason),
      { once: true },
    );
  });
  signal.addEventListener('abort', cancel, { once: true });
  // The page deadline also covers time spent refreshing an expired token.
  const timer = setTimeout(() => controller.abort(pageDeadline), requestTimeout);

  try {
    return await Promise.race([request(controller.signal), aborted]);
  } finally {
    clearTimeout(timer);
    signal.removeEventListener('abort', cancel);
  }
}

function isTimeout(error: unknown) {
  return (
    error === pageDeadline ||
    (isRecord(error) && (error.code === 'ECONNABORTED' || error.code === 'ETIMEDOUT'))
  );
}

async function readHistory<T>(
  signal: AbortSignal,
  request: (transportSignal: AbortSignal) => Promise<{
    data: unknown;
    status: number;
  }>,
  isExpected: (data: unknown) => data is T,
): Promise<SimulationHistoryResponse<T>> {
  try {
    const { data, status } = await withSimulationDeadline(signal, request);
    if (status === 200 && isExpected(data)) return data;
    return { error: 'failed' };
  } catch (error: unknown) {
    const response = isRecord(error) ? error.response : undefined;
    const status = isRecord(response) ? response.status : undefined;
    if (typeof status === 'number') {
      return { error: historyErrorByStatus[status] ?? 'failed' };
    }
    return { error: isTimeout(error) ? 'timeout' : 'failed' };
  }
}

export function listSimulationHistory(
  page: number,
  pageSize: number,
  signal: AbortSignal,
): Promise<SimulationHistoryResponse<SimulationHistoryPage>> {
  return readHistory(
    signal,
    (transportSignal) =>
      apiCall(
        'get',
        '/api/simulation/history',
        {
          query: { page, pageSize },
          signal: transportSignal,
          skipErrorHandler: true,
        },
        { responseReturn: 'raw', timeout: requestTimeout },
      ),
    (data): data is SimulationHistoryPage => isHistoryPage(data, page, pageSize),
  );
}

export function getSimulationHistoryDetail(
  runId: string,
  signal: AbortSignal,
): Promise<SimulationHistoryResponse<SimulationHistoryDetail>> {
  return readHistory(
    signal,
    (transportSignal) =>
      apiCall(
        'get',
        '/api/simulation/history/{runId}',
        { params: { runId }, signal: transportSignal, skipErrorHandler: true },
        { responseReturn: 'raw', timeout: requestTimeout },
      ),
    (data): data is SimulationHistoryDetail =>
      isHistoryDetail(data) && data.runId.toLowerCase() === runId.toLowerCase(),
  );
}

export function runFixedCase(
  signal: AbortSignal,
  loadFactor?: number,
): Promise<SimulationRun> {
  if (loadFactor !== undefined && !isValidLoadFactor(loadFactor)) {
    return Promise.resolve({ error: 'invalidInput' });
  }
  const expectedLoadFactor = loadFactor ?? DEFAULT_LOAD_FACTOR;
  return submitSimulation(signal, { caseId: FIXED_CASE_ID, loadFactor }, (data) =>
    isFixedCaseResult(data) &&
    !('loads' in data) &&
    (data.loadFactor === expectedLoadFactor ||
      // Omitted runs also support the Sprint 1 response shape.
      (loadFactor === undefined && data.loadFactor === undefined))
      ? data
      : undefined,
  );
}

export function runThreeBus(
  signal: AbortSignal,
  loads: SimulationLoad[],
): Promise<SimulationRun> {
  if (!isLoadSnapshot(loads)) return Promise.resolve({ error: 'invalidInput' });
  const submittedLoads = loads.map((load) => ({ ...load }));
  return submitSimulation(
    signal,
    { caseId: THREE_BUS_CASE_ID, loads: submittedLoads },
    (data) => isThreeBusResult(data, submittedLoads) ? data : undefined,
  );
}

async function submitSimulation(
  signal: AbortSignal,
  payload:
    | { caseId: typeof FIXED_CASE_ID; loadFactor?: number }
    | { caseId: typeof THREE_BUS_CASE_ID; loads: SimulationLoad[] },
  parse: (data: unknown) => ConvergedSimulationResult | undefined,
): Promise<SimulationRun> {
  try {
    const { data, status } = await withSimulationDeadline(signal, (transportSignal) =>
      apiCall(
        'post',
        '/api/simulation/run',
        {
          body: JSON.stringify(payload),
          headers: { 'Content-Type': 'application/json' },
          signal: transportSignal,
          skipErrorHandler: true,
        },
        { responseReturn: 'raw', timeout: requestTimeout },
      ),
    );
    const result = status === 200 ? parse(data) : undefined;
    return result ?? { error: 'failed' };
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
    return { error: isTimeout(error) ? 'timeout' : 'failed' };
  }
}
