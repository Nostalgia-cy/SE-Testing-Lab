<script setup lang="ts">
import type {
  SimulationResult,
  SimulationRun,
  SimulationRunError,
} from '../../../types/simulation';

import { computed, onScopeDispose, ref } from 'vue';

import { Alert, Button, Card, Table } from 'antdv-next';

import {
  DEFAULT_LOAD_FACTOR,
  isValidLoadFactor,
} from '../../../types/simulation';

const props = defineProps<{
  caseName: string;
  enableMultiplier?: boolean;
  runCase: (signal: AbortSignal, loadFactor?: number) => Promise<SimulationRun>;
}>();
const emit = defineEmits<{ settled: [] }>();

const busColumns = computed(() => [
  { dataIndex: 'id', title: '节点' },
  ...(props.enableMultiplier
    ? [{ dataIndex: 'reference', title: '基准电压（p.u.）' }]
    : []),
  { dataIndex: 'voltagePu', title: '电压（p.u.）' },
]);
const lineColumns = computed(() => [
  { dataIndex: 'id', title: '线路' },
  ...(props.enableMultiplier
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
const multiplier = ref<number | string>(DEFAULT_LOAD_FACTOR.toFixed(1));
const multiplierError = ref(false);
const result = ref<SimulationResult>();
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

async function handleRun() {
  if (running.value) return;

  result.value = undefined;
  error.value = undefined;
  const loadFactor = props.enableMultiplier
    ? Number(multiplier.value)
    : undefined;
  multiplierError.value =
    props.enableMultiplier === true && !isValidLoadFactor(loadFactor);
  if (multiplierError.value) return;
  running.value = true;

  const controller = new AbortController();
  activeRun = controller;
  try {
    const response = await props.runCase(controller.signal, loadFactor);
    if (controller.signal.aborted) return;
    if ('error' in response) {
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
  <Card title="固定电网算例">
    <div class="fixed-case">
      <div>
        <p>{{ caseName }}</p>
        <div v-if="enableMultiplier" class="multiplier">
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
        <Alert v-else-if="running" message="正在运行仿真" type="info" show-icon />
        <Alert
          v-else-if="error"
          :message="
            enableMultiplier && error === 'timeout'
              ? '仿真请求超时。请先查看历史记录，再决定是否重试。'
              : errorMessages[error]
          "
          type="error"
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
        <p v-if="enableMultiplier" class="run-id">
          本次倍率 {{ result.loadFactor }} · 基准倍率 1.0
        </p>
        <p class="run-id">
          运行编号 <code>{{ result.runId }}</code>
        </p>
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
