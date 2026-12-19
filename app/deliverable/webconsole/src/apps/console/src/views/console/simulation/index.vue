<script setup lang="ts">
import { ref } from 'vue';

import { runFixedCase } from '#/api/console/simulation';
import { useAuthStore } from '#/store';
import { FIXED_CASE_ID } from '#/types/simulation';

import FixedCase from './fixed-case.vue';
import SimulationHistory from './history.vue';

const authStore = useAuthStore();
const historyRefresh = ref(0);
</script>

<template>
  <div :key="authStore.sessionVersion" class="simulation-page">
    <FixedCase
      :case-name="`固定两节点算例（${FIXED_CASE_ID}）`"
      :run-case="runFixedCase"
      enable-multiplier
      @settled="historyRefresh++"
    />
    <SimulationHistory :refresh-version="historyRefresh" />
  </div>
</template>

<style scoped>
.simulation-page {
  display: grid;
  gap: 16px;
}
</style>
