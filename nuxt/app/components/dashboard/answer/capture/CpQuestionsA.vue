<script setup>
/**
 * Bloque A (armonización e institucionalización): el enunciado del
 * observable como encabezado y cada característica con la escala global
 * de opciones (Sí / Parcialmente / No).
 *
 * Con dictamen (`ruling.mode`) la escala de la IES queda bajo «Declarado» y
 * a su derecha va una columna por pregunta: el select del dictamen para la
 * revisión en la fase («Dictamen a aplicar») o el valor dictaminado para
 * quien lo consulta después («Dictamen»).
 */
import YesNoRadio from '~/components/dashboard/common/select/YesNoRadio.vue'
import {
  choiceOf, optionRulingChoices, rulingFromChoice,
} from '~/utils/cp_capture.js'
import CpRulingSelect from './CpRulingSelect.vue'
import CpRulingValue from './CpRulingValue.vue'

const props = defineProps({
  observable: { type: Object, required: true },
  options: { type: Array, default: () => [] },
  readonly: Boolean,
  disabled: Boolean,
  emptyText: { type: String, default: '' },
  // Controlador de useCpRulings, o null sin dictamen.
  ruling: { type: Object, default: null },
})

const draft = defineModel({ type: Object, required: true })

const questions = computed(() => props.observable.a_questions || [])

// La escala global llega ordenada por valor descendente: Sí, Parcialmente,
// No.
const scale = computed(() => props.options.map(
  (option) => ({ value: option.id, text: option.text })))
const textOf = (id) => scale.value.find((o) => o.value === id)?.text || ''

const LABEL_WIDTH = 560
const RULING_WIDTH = 220
// Tres opciones no caben en la columna de dos.
const radiosWidth = computed(() => (scale.value.length > 2 ? 300 : 180))

const mode = computed(() => props.ruling?.mode || null)
const rulingTitle = computed(() => (mode.value === 'edit'
  ? 'Dictamen a aplicar' : 'Dictamen'))

const declaredOf = (question) => draft.value[question.id]?.selected_option
  ?? null
const finalOf = (question) => props.ruling.rulingValue(
  question.id, 'selected_option')

function onRule(question, choice) {
  props.ruling.rule(question.id, 'selected_option', rulingFromChoice(choice))
}
</script>

<template>
  <div>
    <p v-if="observable.a_main_question" class="text-body-1 font-weight-medium">
      {{ observable.a_main_question }}
    </p>
    <p
      v-if="observable.a_main_subtitle"
      class="text-body-2 text-grey-darken-1 mb-2"
    >
      {{ observable.a_main_subtitle }}
    </p>
    <div
      v-if="mode"
      class="cp-ruling-head d-flex align-end ga-4 text-caption
        font-weight-bold text-medium-emphasis"
    >
      <div :style="{ flex: `0 1 ${LABEL_WIDTH}px`, minWidth: 0 }" />
      <div :style="{ flex: `0 0 ${radiosWidth}px` }">Declarado</div>
      <div :style="{ flex: `0 0 ${RULING_WIDTH}px` }">{{ rulingTitle }}</div>
    </div>
    <div
      v-for="question in questions"
      :key="question.id"
      class="cp-a-row py-2"
    >
      <YesNoRadio
        v-if="draft[question.id]"
        v-model="draft[question.id].selected_option"
        :label="question.text"
        :options="scale"
        :label-width="LABEL_WIDTH"
        :radios-width="radiosWidth"
        :readonly="readonly"
        :disabled="disabled"
        :empty-text="emptyText"
      >
        <template v-if="mode === 'edit'" #append>
          <CpRulingSelect
            :model-value="choiceOf(finalOf(question))"
            :items="optionRulingChoices(scale, declaredOf(question))"
            :label="question.text"
            :loading="ruling.isBusy(question.id, 'selected_option')"
            :width="RULING_WIDTH"
            @update:model-value="onRule(question, $event)"
          />
        </template>
        <template v-else-if="mode === 'view'" #append>
          <CpRulingValue
            :ruled="finalOf(question) !== null"
            :width="RULING_WIDTH"
          >
            {{ textOf(finalOf(question)) }}
          </CpRulingValue>
        </template>
      </YesNoRadio>
    </div>
  </div>
</template>

<style scoped>
.cp-a-row + .cp-a-row {
  border-top: 1px solid rgba(0, 0, 0, 0.08);
}
</style>
