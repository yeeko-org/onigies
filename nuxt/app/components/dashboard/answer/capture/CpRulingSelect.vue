<script setup>
/**
 * Select del dictamen de una pregunta, en la columna «Dictamen a aplicar».
 * «Se acepta» va siempre, para poder deshacer un dictamen. Vacío se ve
 * neutro; con dictamen toma el color y el ícono del status «Resuelto por
 * dictamen» (catálogo), para encontrar de un vistazo las filas cambiadas.
 * Nada de rojo ni símbolos negativos: la fase no debe leerse punitiva.
 */
import { useFlowStore } from '~/store/flow.js'
import { ACCEPT } from '~/utils/cp_capture.js'

const props = defineProps({
  items: { type: Array, required: true },
  label: { type: String, default: '' },
  loading: Boolean,
  disabled: Boolean,
  width: { type: Number, default: 220 },
})

const value = defineModel({ type: [String, Number, Boolean], default: ACCEPT })

const flowStore = useFlowStore()
const ruled = computed(() => flowStore.rulingStatuses().ruled)
const hasRuling = computed(() => value.value !== ACCEPT)
const color = computed(() => (hasRuling.value
  ? ruled.value?.color || 'accent' : 'grey'))
</script>

<template>
  <v-select
    v-model="value"
    :items="items"
    :aria-label="label ? `Dictamen: ${label}` : 'Dictamen'"
    :base-color="color"
    :color="color"
    :prepend-inner-icon="hasRuling ? ruled?.icon || 'verified' : undefined"
    :loading="loading"
    :disabled="disabled"
    :class="hasRuling ? `cp-ruling-select--ruled text-${color}` : 'text-grey-darken-1'"
    :style="{ flex: `0 0 ${width}px`, width: `${width}px` }"
    variant="outlined"
    density="compact"
    hide-details
    data-testid="cp-ruling-select"
  />
</template>

<style scoped>
.cp-ruling-select--ruled :deep(.v-select__selection-text) {
  font-weight: 500;
}
</style>
