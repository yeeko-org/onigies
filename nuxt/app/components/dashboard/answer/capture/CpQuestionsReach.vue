<script setup>
/**
 * Bloque de transversalidad sectorial: a qué poblaciones alcanza la
 * medida. Donde la pregunta ofrece la salida de planeación general, al
 * marcarla los sectores dejan de aplicar (`not_focalized`).
 *
 * Con dictamen (`ruling.mode`) la rejilla de sectores se vuelve una lista
 * de una columna con dos columnas tituladas: la casilla declarada, de solo
 * lectura, y por sector el select del dictamen («Se acepta» y lo contrario
 * de lo declarado) o, al consultarlo, el valor final. «Cubierto por la
 * planeación general» es un renglón más del mismo tipo; si su valor final
 * es sí, los sectores no cuentan y sus selects se apagan.
 */
import {
  ACCEPT, choiceOf, grantedOf, rulingFromChoice, sectorChoice,
  sectorsRulingFields, toggleRulingChoices,
} from '~/utils/cp_capture.js'
import CpRulingSelect from './CpRulingSelect.vue'
import CpRulingValue from './CpRulingValue.vue'

const props = defineProps({
  observable: { type: Object, required: true },
  readonly: Boolean,
  disabled: Boolean,
  emptyText: { type: String, default: '' },
  ruling: { type: Object, default: null },
})

const draft = defineModel({ type: Object, required: true })

// Los sectores llegan en su `order` desde el backend: no se reordenan.
const questions = computed(() => props.observable.reach_questions || [])

const mode = computed(() => props.ruling?.mode || null)
const rulingTitle = computed(() => (mode.value === 'edit'
  ? 'Dictamen a aplicar' : 'Dictamen'))
const RULING_WIDTH = 220

const isEmpty = (row) => !row?.not_focalized && !(row?.sectors || []).length
const showEmpty = (row) => !!props.emptyText && props.readonly
  && !props.disabled && isEmpty(row)

// Valor final de una casilla dictaminada.
const checkText = (value) => (value ? '☑ Sí' : '☐ No')

const rowOf = (question) => props.ruling?.rowOf(question.id) || null

// --- Cubierto por la planeación general ---------------------------------

const focalChoice = (question) => choiceOf(
  props.ruling.rulingValue(question.id, 'not_focalized'))
const coveredByPlanning = (question) => !!grantedOf(
  'reach', rowOf(question) || draft.value[question.id], 'not_focalized')

function onRuleFocal(question, choice) {
  props.ruling.rule(question.id, 'not_focalized', rulingFromChoice(choice))
}

// --- Sectores -----------------------------------------------------------

const declaredHas = (question, sector) =>
  (draft.value[question.id]?.sectors || []).includes(sector.id)

function onRuleSector(question, sector, choice) {
  const fields = sectorsRulingFields(rowOf(question), sector.id, choice)
  props.ruling.ruleSectors(question.id, fields, sector.id)
}

const sectorBusy = (question, sector) =>
  props.ruling.isBusy(question.id, `sector-${sector.id}`)
</script>

<template>
  <div>
    <div v-for="question in questions" :key="question.id" class="mb-2">
      <p class="text-body-1 font-weight-medium mb-2">
        {{ question.text }}
      </p>
      <p
        v-if="draft[question.id] && showEmpty(draft[question.id])"
        class="text-body-2 text-grey-darken-2 mb-1"
      >
        {{ emptyText }}
      </p>

      <template v-if="draft[question.id] && !mode">
        <v-checkbox
          v-if="question.has_general_planning"
          v-model="draft[question.id].not_focalized"
          label="Cubierto por la planeación general"
          :readonly="readonly"
          :disabled="disabled"
          color="accent"
          density="compact"
          hide-details
          class="mb-1"
        />
        <div class="cp-reach-grid">
          <v-checkbox
            v-for="sector in question.sectors"
            :key="sector.id"
            v-model="draft[question.id].sectors"
            :value="sector.id"
            :label="sector.name"
            :readonly="readonly"
            :disabled="disabled || draft[question.id].not_focalized"
            color="accent"
            density="compact"
            hide-details
          />
        </div>
      </template>

      <div v-else-if="draft[question.id]" class="cp-reach-list">
        <div
          class="cp-reach-row text-caption font-weight-bold
            text-medium-emphasis"
        >
          <div class="cp-reach-row__declared">Declarado</div>
          <div :style="{ flex: `0 0 ${RULING_WIDTH}px` }">
            {{ rulingTitle }}
          </div>
        </div>

        <div v-if="question.has_general_planning" class="cp-reach-row">
          <v-checkbox
            v-model="draft[question.id].not_focalized"
            label="Cubierto por la planeación general"
            class="cp-reach-row__declared"
            readonly
            color="accent"
            density="compact"
            hide-details
          />
          <CpRulingSelect
            v-if="mode === 'edit'"
            :model-value="focalChoice(question)"
            :items="toggleRulingChoices(draft[question.id].not_focalized)"
            label="Cubierto por la planeación general"
            :loading="ruling.isBusy(question.id, 'not_focalized')"
            :width="RULING_WIDTH"
            @update:model-value="onRuleFocal(question, $event)"
          />
          <CpRulingValue
            v-else
            :ruled="focalChoice(question) !== ACCEPT"
            :width="RULING_WIDTH"
          >
            {{ checkText(focalChoice(question)) }}
          </CpRulingValue>
        </div>

        <div
          v-for="sector in question.sectors"
          :key="sector.id"
          class="cp-reach-row"
        >
          <v-checkbox
            v-model="draft[question.id].sectors"
            :value="sector.id"
            :label="sector.name"
            class="cp-reach-row__declared"
            readonly
            color="accent"
            density="compact"
            hide-details
          />
          <CpRulingSelect
            v-if="mode === 'edit'"
            :model-value="sectorChoice(rowOf(question), sector.id)"
            :items="toggleRulingChoices(declaredHas(question, sector))"
            :label="sector.name"
            :loading="sectorBusy(question, sector)"
            :disabled="coveredByPlanning(question)"
            :width="RULING_WIDTH"
            @update:model-value="onRuleSector(question, sector, $event)"
          />
          <CpRulingValue
            v-else
            :ruled="sectorChoice(rowOf(question), sector.id) !== ACCEPT"
            :width="RULING_WIDTH"
          >
            {{ checkText(sectorChoice(rowOf(question), sector.id)) }}
          </CpRulingValue>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.cp-reach-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  column-gap: 16px;
}
.cp-reach-row {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 2px 0;
}
.cp-reach-row + .cp-reach-row {
  border-top: 1px solid rgba(0, 0, 0, 0.06);
}
.cp-reach-row__declared {
  flex: 0 1 480px;
  min-width: 0;
}
</style>
