<script setup>
/**
 * Bloque de planes de estudio: un conteo por nivel. El nivel que la IES
 * declaró como «No aplica» en información base no se pregunta, y lo
 * declarado acompaña al campo como referencia.
 */
import { PLAN_LEVELS } from '~/utils/cp_capture.js'
import CpCountFields from './CpCountFields.vue'

const props = defineProps({
  observable: { type: Object, required: true },
  genDenominators: { type: Object, default: () => ({}) },
  readonly: Boolean,
  disabled: Boolean,
  emptyText: { type: String, default: '' },
  ruling: { type: Object, default: null },
})

const draft = defineModel({ type: Object, required: true })

const questions = computed(() => props.observable.plan_questions || [])

const levels = computed(() => PLAN_LEVELS
  .filter((level) => !props.genDenominators?.[level.field]?.no_apply)
  .map((level) => {
    const total = props.genDenominators?.[level.field]?.value ?? null
    return {
      key: level.field,
      label: level.label,
      hint: total === null ? '' : `de ${total} planes declarados`,
    }
  }))
</script>

<template>
  <div>
    <div v-for="question in questions" :key="question.id" class="mb-3">
      <p class="text-body-1 font-weight-medium mb-3">
        {{ question.text }}
      </p>
      <CpCountFields
        v-if="draft[question.id] && levels.length"
        v-model="draft[question.id]"
        :question-id="question.id"
        :fields="levels"
        :readonly="readonly"
        :disabled="disabled"
        :empty-text="emptyText"
        :ruling="ruling"
      />
    </div>
    <p v-if="!levels.length" class="text-body-2 text-grey-darken-1">
      En información base se declaró que ningún nivel aplica.
    </p>
  </div>
</template>
