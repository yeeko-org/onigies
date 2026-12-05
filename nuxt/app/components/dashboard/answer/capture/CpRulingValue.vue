<script setup>
/**
 * Celda de la columna «Dictamen» fuera de la edición: el valor dictaminado
 * con el color y el ícono de «Resuelto por dictamen», o «Se aceptó» en gris
 * cuando la fila no cambió. El valor va en el slot.
 */
import { useFlowStore } from '~/store/flow.js'
import { ACCEPTED_LABEL } from '~/utils/cp_capture.js'

defineProps({
  ruled: Boolean,
  width: { type: Number, default: 220 },
})

const flowStore = useFlowStore()
const status = computed(() => flowStore.rulingStatuses().ruled)
</script>

<template>
  <div
    class="d-flex align-center ga-1 text-body-2"
    :style="{ flex: `0 0 ${width}px`, width: `${width}px` }"
    data-testid="cp-ruling-value"
  >
    <template v-if="ruled">
      <v-icon size="18" :color="status?.color || 'accent'">
        {{ status?.icon || 'verified' }}
      </v-icon>
      <span
        class="font-weight-medium"
        :class="`text-${status?.color || 'accent'}`"
      >
        <slot />
      </span>
    </template>
    <span v-else class="text-grey">{{ ACCEPTED_LABEL }}</span>
  </div>
</template>
