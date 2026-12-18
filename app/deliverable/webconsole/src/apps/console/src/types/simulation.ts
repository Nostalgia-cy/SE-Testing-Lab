export const FIXED_CASE_ID = 'two-bus-20kv-v1';
export const FIXED_CASE_PATH = '/simulation/fixed-case';

export type SimulationRunError =
  | 'failed'
  | 'forbidden'
  | 'invalidInput'
  | 'loginRequired'
  | 'payloadTooLarge'
  | 'timeout'
  | 'unavailable'
  | 'unknownCase'
  | 'unsupportedMediaType';

export interface ConvergedSimulationResult {
  buses: { id: string; voltagePu: number }[];
  converged: true;
  lines: { id: string; loadingPercent: number }[];
  runId: string;
}

export type SimulationResult = ConvergedSimulationResult | { converged: false };

export type SimulationRun = SimulationResult | { error: SimulationRunError };
