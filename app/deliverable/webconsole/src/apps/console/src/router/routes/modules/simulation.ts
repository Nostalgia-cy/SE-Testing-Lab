import type { RouteRecordRaw } from 'vue-router';

import { Authority } from '#/enums';
import { $t } from '#/locales';
import { FIXED_CASE_PATH } from '#/types/simulation';

const routes: RouteRecordRaw[] = [
  {
    name: 'SimulationFixedCase',
    path: FIXED_CASE_PATH,
    component: () => import('#/views/console/simulation/index.vue'),
    meta: {
      authority: [Authority.SIMULATION_ENGINEER],
      icon: 'lucide:activity',
      title: $t('console.simulation.fixedCase'),
    },
  },
];

export default routes;
