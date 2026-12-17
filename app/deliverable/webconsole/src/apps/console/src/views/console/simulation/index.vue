<script setup lang="ts">
import { runFixedCase } from '#/api/console/simulation';
import { useAuthStore } from '#/store';
import { FIXED_CASE_ID } from '#/types/simulation';

import FixedCase from './fixed-case.vue';

const authStore = useAuthStore();
</script>

<template>
  <FixedCase
    :key="authStore.sessionVersion"
    :case-name="`固定两节点算例（${FIXED_CASE_ID}）`"
    :run-case="runFixedCase"
  />
</template>
