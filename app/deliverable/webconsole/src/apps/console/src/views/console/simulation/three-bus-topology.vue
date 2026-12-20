<script setup lang="ts">
import type { ConvergedSimulationResult } from '../../../types/simulation';

import { computed } from 'vue';

import { THREE_BUS_LINE_IDS, THREE_BUS_NODE_IDS } from '../../../types/simulation';

const props = defineProps<{ result: ConvergedSimulationResult }>();

const topology = computed(() =>
  THREE_BUS_NODE_IDS.flatMap((nodeId, index) => {
    const node = {
      id: nodeId,
      value: props.result.buses.find((bus) => bus.id === nodeId)?.voltagePu.toFixed(6),
      unit: 'p.u.',
    };
    const lineId = THREE_BUS_LINE_IDS[index];
    return lineId
      ? [
          node,
          {
            id: lineId,
            value: props.result.lines.find((line) => line.id === lineId)?.loadingPercent.toFixed(4),
            unit: '%',
          },
        ]
      : [node];
  }),
);
</script>

<template>
  <section aria-label="三节点拓扑">
    <h2>三节点拓扑</h2>
    <ol class="topology">
      <li v-for="element in topology" :key="element.id" :class="{ line: element.unit === '%' }">
        <strong>{{ element.id }}</strong>
        <span>{{ element.value }} {{ element.unit }}</span>
      </li>
    </ol>
  </section>
</template>

<style scoped>
h2 {
  margin: 0 0 8px;
  font-size: 16px;
  font-weight: 600;
}

.topology {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  align-items: center;
  padding: 0;
  margin: 0;
  list-style: none;
}

.topology li {
  display: grid;
  place-items: center;
  min-height: 64px;
  padding: 4px;
  border: 1px solid hsl(var(--border));
  border-radius: 4px;
  text-align: center;
}

.topology li.line {
  border: 0;
  border-radius: 0;
  background: linear-gradient(hsl(var(--border)), hsl(var(--border))) center / 100% 2px no-repeat;
}

.line span {
  align-self: end;
}

@media (max-width: 640px) {
  .topology {
    grid-template-columns: 1fr;
  }

  .topology li.line {
    background-size: 2px 100%;
    grid-template-columns: 1fr 1fr;
    gap: 16px;
  }

  .line strong {
    justify-self: end;
  }

  .line span {
    align-self: center;
    justify-self: start;
  }
}
</style>
