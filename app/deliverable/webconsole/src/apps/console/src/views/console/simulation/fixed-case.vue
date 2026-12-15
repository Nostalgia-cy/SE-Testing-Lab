<script setup lang="ts">
import type {
  SimulationResult,
  SimulationRun,
  SimulationRunError,
} from '../../../types/simulation';

import { computed, onScopeDispose, ref } from 'vue';

import { Alert, Button, Card, Table } from 'antdv-next';

const props = defineProps<{
  caseName: string;
  runCase: (signal: AbortSignal) => Promise<SimulationRun>;
}>();

const busColumns = [
  { dataIndex: 'id', title: '节点' },
  { dataIndex: 'voltagePu', title: '电压（p.u.）' },
];
const lineColumns = [
  { dataIndex: 'id', title: '线路' },
  { dataIndex: 'loadingPercent', title: '负载率（%）' },
];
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
const result = ref<SimulationResult>();
const error = ref<SimulationRunError>();
const busRows = computed(() =>
  result.value?.converged
    ? result.value.buses.map(({ id, voltagePu }) => ({
        id,
        voltagePu: voltagePu.toFixed(6),
      }))
    : [],
);
const lineRows = computed(() =>
  result.value?.converged
    ? result.value.lines.map(({ id, loadingPercent }) => ({
        id,
        loadingPercent: loadingPercent.toFixed(4),
      }))
    : [],
);

let activeRun: AbortController | undefined;
onScopeDispose(() => activeRun?.abort());

async function handleRun() {
  if (running.value) return;

  running.value = true;
  result.value = undefined;
  error.value = undefined;

  const controller = new AbortController();
  activeRun = controller;
  try {
    const response = await props.runCase(controller.signal);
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
  }
}
</script>

<template>
  <Card title="固定电网算例">
    <div class="fixed-case">
      <div>
        <p>{{ caseName }}</p>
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
        <Alert v-if="running" message="正在运行仿真" type="info" show-icon />
        <Alert
          v-else-if="error"
          :message="errorMessages[error]"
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

.fixed-case h2 {
  margin: 0 0 8px;
  font-size: 16px;
  font-weight: 600;
}
</style>
