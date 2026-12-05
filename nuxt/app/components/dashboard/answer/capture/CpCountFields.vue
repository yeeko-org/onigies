<script setup>
/**
 * Los conteos de una pregunta (instancias, planes, pregunta especial): un
 * campo por dato, en fila.
 *
 * Con dictamen (`ruling.mode`) se vuelve una tabla de dos renglones con las
 * mismas columnas: «Declarado» con lo que capturó la IES (y sus «de N
 * declaradas») y, debajo, «Dictamen a aplicar» con un campo por dato para
 * la revisión —vacío es «Se acepta» y lo dice—, o «Dictamen» con el valor
 * final para quien lo consulta. Los topes son los de la captura y, como en
 * ella, no se fuerzan en el campo: el servidor los evalúa y llegan en
 * `ruling.errors` del grupo. Un `max` en VNumberInput recorta el valor al
 * montar (y dispararía un guardado) y pinta el campo en rojo.
 */
import { ACCEPT_LABEL } from '~/utils/cp_capture.js'
import CpRulingValue from './CpRulingValue.vue'
import { useFlowStore } from '~/store/flow.js'

const props = defineProps({
  questionId: { type: Number, required: true },
  // [{ key, label, hint?, errors? }]
  fields: { type: Array, required: true },
  width: { type: Number, default: 200 },
  readonly: Boolean,
  disabled: Boolean,
  emptyText: { type: String, default: '' },
  ruling: { type: Object, default: null },
})

const row = defineModel({ type: Object, required: true })

const flowStore = useFlowStore()
const ruledColor = computed(
  () => flowStore.rulingStatuses().ruled?.color || 'accent')

const mode = computed(() => props.ruling?.mode || null)
const showEmpty = computed(
  () => !!props.emptyText && props.readonly && !props.disabled)
const isEmpty = (key) => row.value[key] === null
  || row.value[key] === undefined

const finalOf = (key) => props.ruling.numberValue(props.questionId, key)
const columns = computed(() => `140px repeat(${props.fields.length}, `
  + `${props.width}px)`)
</script>

<template>
  <div v-if="!mode" class="d-flex flex-wrap ga-6">
    <v-count-input
      v-for="field in fields"
      :key="field.key"
      v-model="row[field.key]"
      :label="field.label"
      :hint="field.hint"
      :persistent-hint="!!field.hint"
      :error-messages="field.errors"
      :placeholder="showEmpty && isEmpty(field.key) ? emptyText : undefined"
      :persistent-placeholder="showEmpty && isEmpty(field.key)"
      :class="{ 'cp-empty': showEmpty }"
      :readonly="readonly"
      :disabled="disabled"
      hide-details="auto"
      inputmode="numeric"
      :min-width="width"
      :max-width="width"
    />
  </div>

  <div v-else class="cp-count-grid" :style="{ gridTemplateColumns: columns }">
    <div class="cp-count-grid__row-title">Declarado</div>
    <v-count-input
      v-for="field in fields"
      :key="field.key"
      v-model="row[field.key]"
      :label="field.label"
      :hint="field.hint"
      :persistent-hint="!!field.hint"
      :placeholder="isEmpty(field.key) ? emptyText || undefined : undefined"
      :persistent-placeholder="!!emptyText && isEmpty(field.key)"
      class="cp-empty"
      readonly
      hide-details="auto"
      :min-width="width"
      :max-width="width"
    />

    <div class="cp-count-grid__row-title">
      {{ mode === 'edit' ? 'Dictamen a aplicar' : 'Dictamen' }}
    </div>
    <template v-if="mode === 'edit'">
      <v-count-input
        v-for="field in fields"
        :key="field.key"
        :model-value="finalOf(field.key)"
        :label="field.label"
        :placeholder="ACCEPT_LABEL"
        persistent-placeholder
        :base-color="finalOf(field.key) === null ? 'grey' : ruledColor"
        :color="finalOf(field.key) === null ? undefined : ruledColor"
        :loading="ruling.isBusy(questionId, field.key)"
        hide-details="auto"
        inputmode="numeric"
        :min-width="width"
        :max-width="width"
        data-testid="cp-ruling-count"
        @update:model-value="ruling.setNumber(questionId, field.key, $event)"
        @update:focused="!$event && ruling.flushNumber(questionId, field.key)"
      />
    </template>
    <template v-else>
      <CpRulingValue
        v-for="field in fields"
        :key="field.key"
        :ruled="finalOf(field.key) !== null"
        :width="width"
      >
        {{ finalOf(field.key) }}
      </CpRulingValue>
    </template>
  </div>
</template>

<style scoped>
.cp-count-grid {
  display: grid;
  column-gap: 24px;
  row-gap: 12px;
  align-items: start;
}
.cp-count-grid__row-title {
  padding-top: 10px;
  font-size: 0.75rem;
  font-weight: 700;
  color: rgba(var(--v-theme-on-surface), var(--v-medium-emphasis-opacity));
}
/* «Sin respuesta» en gris oscuro, no en el gris tenue de un placeholder. */
.cp-empty :deep(input::placeholder) {
  color: #616161; /* grey-darken-2 */
  opacity: 1;
}
</style>
