<script setup>
/**
 * Bloque B (transversalidad orgánica): en cuántas instancias se cumple,
 * académicas y, si la pregunta las incluye, administrativas. El total que
 * la IES declaró en información base acompaña al campo como referencia.
 */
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

const questions = computed(() => props.observable.b_questions || [])

const declared = (name) => props.genDenominators?.[name]?.value ?? null

const hint = (total) =>
  total === null ? '' : `de ${total} instancias declaradas`

function fieldsOf(question) {
  const fields = []
  if (question.includes_academic !== false) {
    const total = declared('academic_instances')
    fields.push({ key: 'academic_instances_complying',
      label: 'Instancias académicas', hint: hint(total) })
  }
  if (question.includes_admin) {
    const total = declared('admin_instances')
    fields.push({ key: 'admin_instances_complying',
      label: 'Instancias administrativas', hint: hint(total) })
  }
  return fields
}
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
        :fields="fieldsOf(question)"
        :width="220"
        :readonly="readonly"
        :disabled="disabled"
        :empty-text="emptyText"
        :ruling="ruling"
      />
    </div>
  </div>
</template>
