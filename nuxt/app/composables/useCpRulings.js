import debounce from 'lodash/debounce'
import { useAuthStore } from '~/store/auth.js'
import { useMainStore } from '~/store/index.js'
import { useDashboardStore } from '~/store/dash.js'
import { useFlowStore } from '~/store/flow.js'
import {
  RULING_FIELDS, buildRulingPayload, responsesByQuestion, rulingOf,
} from '~/utils/cp_capture.js'

// Espera tras la última tecla antes de guardar un conteo del dictamen; el
// blur guarda de inmediato.
const NUMBER_DELAY_MS = 800

/**
 * El dictamen de un grupo cp (adr-0034) para los cuerpos de preguntas:
 * en qué modo se pinta y cómo se guarda.
 *
 * - `mode` 'edit': la revisión, con el grupo en un status `ruling_editable`
 *   y el eje en su turno (gemelo de `user_can_edit_rulings`).
 * - `mode` 'view': fuera de eso, cuando el grupo trae algún dictamen
 *   visible (`ruling.has_rulings`). A la IES el servidor se lo manda
 *   fuera de la fase y solo si el grupo llegó alguna vez a «Resuelto por
 *   dictamen» (`rulings_visible`); si no, `ruling` llega nulo.
 * - null: la captura de siempre.
 *
 * Cada control guarda solo su fila (PATCH con una fila y solo el campo
 * del dictamen) y la respuesta del servidor reemplaza las filas del grupo:
 * él normaliza a vacío un dictamen igual a lo declarado. Los guardados van
 * en cola para que una respuesta vieja no pise a una nueva.
 */
export function useCpRulings(group, axis) {
  const authStore = useAuthStore()
  const mainStore = useMainStore()
  const dashStore = useDashboardStore()
  const flowStore = useFlowStore()

  const typeName = computed(() => group.value?.question_type)
  const rows = computed(() => responsesByQuestion(group.value))

  const mode = computed(() => {
    const own = flowStore.getStatus(group.value?.status)
    if (authStore.is_reviewer && own?.ruling_editable
      && flowStore.rootRole(toValue(axis)) === authStore.flow_role)
      return 'edit'
    return group.value?.ruling?.has_rulings ? 'view' : null
  })

  // Claves `${question}:${campo}` con un guardado en curso.
  const busy = reactive({})
  let queue = Promise.resolve()

  function save(questionId, fields, key) {
    busy[key] = (busy[key] || 0) + 1
    const run = async () => {
      try {
        const payload = buildRulingPayload(typeName.value, questionId, fields)
        const res = await mainStore.patchSimple(
          ['group_response', group.value.id, payload],
          'No se pudo guardar el dictamen')
        if (res.errors) return false
        const { completion, ...data } = res.data
        Object.assign(group.value, data)
        dashStore.showSnackbar('Dictamen guardado')
        return true
      } finally {
        busy[key] -= 1
        if (!busy[key]) delete busy[key]
      }
    }
    queue = queue.then(run, run)
    return queue
  }

  const isBusy = (questionId, field) => !!busy[`${questionId}:${field}`]

  const rowOf = (questionId) => rows.value[questionId] || null
  const rulingValue = (questionId, field) =>
    rulingOf(typeName.value, rowOf(questionId), field)

  /** Dictamen de un campo escalar (opción, casilla o conteo). */
  function rule(questionId, field, value) {
    const final = RULING_FIELDS[typeName.value]?.[field]
    if (!final) return null
    return save(questionId, { [final]: value }, `${questionId}:${field}`)
  }

  /** Dictamen de sectores: los campos ya armados por quien llama. */
  function ruleSectors(questionId, fields, sectorId) {
    return save(questionId, fields, `${questionId}:sector-${sectorId}`)
  }

  // --- Conteos: borrador local mientras se escribe -----------------------

  const numberDraft = reactive({})
  const timers = {}

  function numberValue(questionId, field) {
    const key = `${questionId}:${field}`
    return key in numberDraft ? numberDraft[key]
      : rulingValue(questionId, field)
  }

  async function flushNumber(questionId, field) {
    const key = `${questionId}:${field}`
    timers[key]?.cancel()
    if (!(key in numberDraft)) return
    const value = numberDraft[key]
    if (value === rulingValue(questionId, field)) {
      delete numberDraft[key]
      return
    }
    await rule(questionId, field, value)
    // Si se siguió escribiendo durante el guardado, ese valor manda.
    if (numberDraft[key] === value) delete numberDraft[key]
  }

  function setNumber(questionId, field, value) {
    const key = `${questionId}:${field}`
    const next = value === '' || value === undefined ? null : value
    // El campo también emite al montar o al normalizar: sin cambio real no
    // hay guardado.
    if (!(key in numberDraft) && next === rulingValue(questionId, field))
      return
    numberDraft[key] = next
    timers[key] ||= debounce(
      () => flushNumber(questionId, field), NUMBER_DELAY_MS)
    timers[key]()
  }

  onBeforeUnmount(() => {
    for (const timer of Object.values(timers)) timer.flush()
  })

  // `reactive` desenvuelve `mode` para que los cuerpos lo lean como valor.
  return reactive({
    mode, rowOf, rulingValue, rule, ruleSectors, isBusy,
    numberValue, setNumber, flushNumber,
  })
}
