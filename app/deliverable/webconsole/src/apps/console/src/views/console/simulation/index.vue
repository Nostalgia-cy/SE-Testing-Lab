<script setup lang="ts">
import type { SimulationHistoryDetail } from '#/types/simulation';

import { nextTick, ref, watch } from 'vue';

import { runFixedCase, runThreeBus } from '#/api/console/simulation';
import { useAuthStore } from '#/store';
import { FIXED_CASE_ID, THREE_BUS_CASE_ID } from '#/types/simulation';

import FixedCase from './fixed-case.vue';
import SimulationHistory from './history.vue';

const authStore = useAuthStore();
const historyRefresh = ref(0);
const model = ref<typeof FIXED_CASE_ID | typeof THREE_BUS_CASE_ID>(FIXED_CASE_ID);
const modelSelect = ref<HTMLSelectElement>();
const restored = ref<SimulationHistoryDetail>();
const formVersion = ref(0);

function changeModel() {
  restored.value = undefined;
  formVersion.value++;
}

function restore(record: SimulationHistoryDetail) {
  model.value = record.caseId;
  restored.value = record;
  formVersion.value++;
  const session = authStore.sessionVersion;
  void nextTick(() => {
    if (session === authStore.sessionVersion) modelSelect.value?.focus();
  });
}

watch(() => authStore.sessionVersion, () => {
  model.value = FIXED_CASE_ID;
  historyRefresh.value = 0;
  changeModel();
}, { flush: 'sync' });
</script>

<template>
  <div :key="authStore.sessionVersion" class="simulation-page">
    <div class="model-picker">
      <label for="simulation-model">仿真模型</label>
      <select id="simulation-model" ref="modelSelect" v-model="model" @change="changeModel">
        <option :value="FIXED_CASE_ID">双节点 · 固定算例</option>
        <option :value="THREE_BUS_CASE_ID">三节点 · 双负载</option>
      </select>
    </div>
    <FixedCase
      :key="formVersion"
      :case-name="model === FIXED_CASE_ID ? `固定两节点算例（${model}）` : `三节点双负载算例（${model}）`"
      :initial-record="restored"
      :model-id="model"
      :run-case="runFixedCase"
      :run-three-bus="runThreeBus"
      enable-multiplier
      @settled="historyRefresh++"
    />
    <SimulationHistory :refresh-version="historyRefresh" @restore="restore" />
  </div>
</template>

<style scoped>
.simulation-page {
  display: grid;
  gap: 16px;
}

.model-picker {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}

.model-picker select {
  padding: 4px 8px;
  border: 1px solid hsl(var(--border));
  border-radius: 4px;
  background: hsl(var(--background));
}
</style>
