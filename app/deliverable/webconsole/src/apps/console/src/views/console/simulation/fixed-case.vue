<script setup lang="ts">
import type {
  SimulationHistoryDetail,
  SimulationLoad,
  SimulationResult,
  SimulationRun,
  SimulationRunError,
} from '../../../types/simulation';

import { computed, onScopeDispose, ref } from 'vue';

import { Alert, Button, Card, Table } from 'antdv-next';

import {
  DEFAULT_LOAD_FACTOR,
  isValidLoadFactor,
  LOAD_BUS_IDS,
  THREE_BUS_CASE_ID,
} from '../../../types/simulation';

import ThreeBusTopology from './three-bus-topology.vue';

const props = defineProps<{
  caseName: string;
  enableMultiplier?: boolean;
  initialRecord?: SimulationHistoryDetail;
  modelId?: string;
  runCase: (signal: AbortSignal, loadFactor?: number) => Promise<SimulationRun>;
  runThreeBus?: (signal: AbortSignal, loads: SimulationLoad[]) => Promise<SimulationRun>;
}>();
const emit = defineEmits<{ settled: [] }>();
const threeBus = computed(() => props.modelId === THREE_BUS_CASE_ID);
const showMultiplier = computed(() => !threeBus.value && props.enableMultiplier);

const busColumns = computed(() => [
  { dataIndex: 'id', title: '节点' },
  ...(showMultiplier.value
    ? [{ dataIndex: 'reference', title: '基准电压（p.u.）' }]
    : []),
  { dataIndex: 'voltagePu', title: '电压（p.u.）' },
]);
const lineColumns = computed(() => [
  { dataIndex: 'id', title: '线路' },
  ...(showMultiplier.value
    ? [{ dataIndex: 'reference', title: '基准负载率（%）' }]
    : []),
  { dataIndex: 'loadingPercent', title: '负载率（%）' },
]);
// G0 v2 independent reference for the fixed case at load factor 1.0.
const referenceVoltage: Record<string, number> = {
  'BUS-SLACK': 1,
  'BUS-LOAD': 0.9991989968543008,
};
const referenceLoading: Record<string, number> = {
  'LINE-1': 30.16272930776694,
};
const errorMessages: Record<SimulationRunError, string> = {
  failed: '仿真运行失败，请重试。',
  forbidden: '当前账号没有运行仿真的权限。',
  invalidInput: '算例请求参数有误，请刷新页面后重试。',
  loginRequired: '登录已失效，请重新登录后运行仿真。',
  payloadTooLarge: '仿真请求过大，请刷新页面后重试。',
  timeout: '仿真请求超时，请重试。',
  unavailable: '仿真服务暂不可用，请稍后重试。',
  unknownCase: '该算例不可用，请联系小组维护人员。',
  unsupportedMediaType: '仿真请求格式有误，请刷新页面后重试。',
};

const running = ref(false);
const multiplier = ref<number | string>(
  props.initialRecord?.loadFactor ?? DEFAULT_LOAD_FACTOR.toFixed(1),
);
const multiplierError = ref(false);
const loadInputs = ref(
  LOAD_BUS_IDS.map((busId) => {
    const saved = props.initialRecord?.loads?.find((load) => load.busId === busId);
    return {
      busId,
      pMw: (saved?.pMw ?? 1) as number | string,
      qMvar: (saved?.qMvar ?? 0.3) as number | string,
    };
  }),
);
const loadValidation = ref(false);
const result = ref<SimulationResult | undefined>(props.initialRecord?.result);
const restored = ref(props.initialRecord);
const error = ref<SimulationRunError>();
const busRows = computed(() =>
  result.value?.converged
    ? result.value.buses.map(({ id, voltagePu }) => ({
        id,
        reference: referenceVoltage[id]?.toFixed(6),
        voltagePu: voltagePu.toFixed(6),
      }))
    : [],
);
const lineRows = computed(() =>
  result.value?.converged
    ? result.value.lines.map(({ id, loadingPercent }) => ({
        id,
        reference: referenceLoading[id]?.toFixed(4),
        loadingPercent: loadingPercent.toFixed(4),
      }))
    : [],
);

let activeRun: AbortController | undefined;
onScopeDispose(() => activeRun?.abort());

function isValidInput(value: number | string, max: number): value is number {
  return typeof value === 'number' && Number.isFinite(value) && value >= 0 && value <= max;
}

async function handleRun() {
  if (running.value) return;

  result.value = undefined;
  restored.value = undefined;
  error.value = undefined;
  const loadFactor = showMultiplier.value
    ? Number(multiplier.value)
    : undefined;
  multiplierError.value =
    showMultiplier.value === true && !isValidLoadFactor(loadFactor);
  if (multiplierError.value) return;

  const loads: SimulationLoad[] = [];
  if (threeBus.value) {
    for (const { busId, pMw, qMvar } of loadInputs.value) {
      if (!isValidInput(pMw, 2) || !isValidInput(qMvar, 0.6)) {
        loadValidation.value = true;
        return;
      }
      loads.push({ busId, pMw, qMvar });
    }
  }
  loadValidation.value = false;
  running.value = true;

  const controller = new AbortController();
  activeRun = controller;
  try {
    const response = threeBus.value
      ? await props.runThreeBus?.(controller.signal, loads)
      : await props.runCase(controller.signal, loadFactor);
    if (controller.signal.aborted) return;
    if (!response) {
      error.value = 'failed';
    } else if ('error' in response) {
      error.value = response.error;
    } else {
      result.value = response;
    }
  } catch {
    if (!controller.signal.aborted) error.value = 'failed';
  } finally {
    activeRun = undefined;
    running.value = false;
    if (!controller.signal.aborted) emit('settled');
  }
}
</script>

<template>
  <Card :title="threeBus ? '三节点电网算例' : '固定电网算例'">
    <div class="fixed-case">
      <div>
        <p>{{ caseName }}</p>
        <div v-if="showMultiplier" class="multiplier">
          <label for="simulation-load-factor">负载倍率</label>
          <input
            id="simulation-load-factor"
            v-model="multiplier"
            aria-describedby="simulation-multiplier-range"
            :aria-invalid="multiplierError"
            :disabled="running"
            inputmode="decimal"
            step="any"
            type="number"
            @input="multiplierError = false"
            @keydown.enter.prevent="handleRun"
          />
          <span id="simulation-multiplier-range">0.5 至 1.5，默认 1.0</span>
        </div>
        <div v-if="threeBus" class="load-inputs">
          <fieldset v-for="load in loadInputs" :key="load.busId">
            <legend>{{ load.busId }}</legend>
            <div class="multiplier">
              <label :for="`simulation-${load.busId}-p`">有功 P（MW）</label>
              <input
                :id="`simulation-${load.busId}-p`"
                v-model.number="load.pMw"
                :aria-invalid="loadValidation && !isValidInput(load.pMw, 2)"
                :disabled="running"
                aria-describedby="simulation-load-range"
                max="2"
                min="0"
                step="any"
                type="number"
                @keydown.enter.prevent="handleRun"
              />
              <label :for="`simulation-${load.busId}-q`">无功 Q（Mvar）</label>
              <input
                :id="`simulation-${load.busId}-q`"
                v-model.number="load.qMvar"
                :aria-invalid="loadValidation && !isValidInput(load.qMvar, 0.6)"
                :disabled="running"
                aria-describedby="simulation-load-range"
                max="0.6"
                min="0"
                step="any"
                type="number"
                @keydown.enter.prevent="handleRun"
              />
            </div>
          </fieldset>
          <p id="simulation-load-range">每个节点的 P 为 0 至 2 MW，Q 为 0 至 0.6 Mvar。</p>
        </div>
        <Button
          type="primary"
          :disabled="running"
          :loading="running"
          @click="handleRun"
        >
          运行仿真
        </Button>
      </div>

      <div aria-live="polite">
        <Alert
          v-if="multiplierError"
          message="请输入 0.5 至 1.5 之间的负载倍率。"
          type="error"
          show-icon
        />
        <Alert
          v-else-if="loadValidation"
          message="请填写两个节点的 P 和 Q，并检查输入范围。"
          type="error"
          show-icon
        />
        <Alert v-else-if="running" message="正在运行仿真" type="info" show-icon />
        <Alert
          v-else-if="error"
          :message="
            (enableMultiplier || threeBus) && error === 'timeout'
              ? '仿真请求超时。请先查看历史记录，再决定是否重试。'
              : errorMessages[error]
          "
          type="error"
          show-icon
        />
        <Alert
          v-else-if="restored"
          :message="restored.result ? '已载入历史输入及结果。' : `已载入失败记录的输入（${restored.errorCode}）。`"
          :type="restored.result ? 'info' : 'warning'"
          show-icon
        />
        <Alert
          v-else-if="result"
          :message="result.converged ? '仿真已收敛。' : '仿真未收敛。'"
          :type="result.converged ? 'success' : 'warning'"
          show-icon
        />
      </div>

      <template v-if="result?.converged">
        <p v-if="showMultiplier" class="run-id">
          本次倍率 {{ result.loadFactor }} · 基准倍率 1.0
        </p>
        <ul v-if="'loads' in result" class="result-loads" aria-label="本次运行输入">
          <li v-for="load in result.loads" :key="load.busId">
            {{ load.busId }} · {{ load.pMw }} MW / {{ load.qMvar }} Mvar
          </li>
        </ul>
        <p class="run-id">
          运行编号 <code>{{ result.runId }}</code>
        </p>
        <ThreeBusTopology v-if="threeBus" :result="result" />
        <section aria-labelledby="simulation-node-voltages">
          <h2 id="simulation-node-voltages">节点电压</h2>
          <Table
            :columns="busColumns"
            :data-source="busRows"
            :pagination="false"
            row-key="id"
            size="small"
          />
        </section>
        <section aria-labelledby="simulation-line-loading">
          <h2 id="simulation-line-loading">线路负载率</h2>
          <Table
            :columns="lineColumns"
            :data-source="lineRows"
            :pagination="false"
            row-key="id"
            size="small"
          />
        </section>
      </template>
    </div>
  </Card>
</template>

<style scoped>
.fixed-case {
  display: grid;
  gap: 16px;
}

.run-id {
  margin: 0;
  overflow-wrap: anywhere;
}

.load-inputs fieldset {
  min-width: 0;
  padding: 0;
  border: 0;
}

.load-inputs legend {
  font-weight: 600;
}

.result-loads {
  display: flex;
  flex-wrap: wrap;
  gap: 8px 16px;
  padding: 0;
  margin: 0;
  list-style: none;
}

.multiplier {
  --multiplier-accent: hsl(217 85% 42%);

  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
}

.multiplier input {
  width: 100px;
  padding: 4px 8px;
  border: 1px solid var(--multiplier-accent);
  border-radius: 4px;
  background: transparent;
}

.multiplier input:focus-visible {
  outline: 2px solid var(--multiplier-accent);
  outline-offset: 2px;
}

.fixed-case h2 {
  margin: 0 0 8px;
  font-size: 16px;
  font-weight: 600;
}
</style>
