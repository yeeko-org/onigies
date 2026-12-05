<script setup>
/**
 * Pregunta especial: una proporción capturada como total y cuántos
 * cumplen. Que cumplan más que el total se marca en el campo; no impide
 * guardar, igual que el resto de la compuerta de completado.
 *
 * Las etiquetas hablan de proyectos porque la única pregunta especial del
 * instrumento (1.14) cuenta proyectos de investigación dirigidos por
 * mujeres; una especial de otro tema pediría etiquetas desde el catálogo.
 */
import CpCountFields from './CpCountFields.vue'

const props = defineProps({
  observable: { type: Object, required: true },
  readonly: Boolean,
  disabled: Boolean,
  emptyText: { type: String, default: '' },
  ruling: { type: Object, default: null },
})

const draft = defineModel({ type: Object, required: true })

const questions = computed(() => props.observable.special_questions || [])

function complyingError(row) {
  if (row?.total == null || row?.complying == null) return []
  return row.complying > row.total
    ? ['No puede rebasar el total.'] : []
}

const fieldsOf = (question, row) => [
  { key: 'total', label: 'Total proyectos' },
  { key: 'complying', label: 'Dirigidos por mujeres',
    errors: complyingError(row) },
]
</script>

<template>
  <div>
    <div v-for="question in questions" :key="question.id" class="mb-2">
      <p class="text-body-1 font-weight-medium mb-3">
        {{ question.text }}
      </p>
      <CpCountFields
        v-if="draft[question.id]"
        v-model="draft[question.id]"
        :question-id="question.id"
        :fields="fieldsOf(question, draft[question.id])"
        :readonly="readonly"
        :disabled="disabled"
        :empty-text="emptyText"
        :ruling="ruling"
      />
    </div>
  </div>
</template>
