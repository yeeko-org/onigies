import { useDashboardStore } from '~/store/dash.js'
import { useFlowStore } from '~/store/flow.js'
import { useFlow } from '~/composables/useFlow.js'
import { runEntryRules } from '~/composables/flowRules.js'

/**
 * Kernel headless del control de estado: toda la lógica que antes vivía dentro
 * de FlowStatusActions (transiciones disponibles, compuerta de entry_rules,
 * diálogo de comentario y ejecución con mutación en sitio del registro), sin
 * presentación.
 *
 * `record` es un ref al registro completo (status + flow_events + id); se muta
 * en sitio al transicionar para que chip, hint y timeline se refresquen sin
 * recargar. `appLabel`/`modelName` pueden ser valores o getters.
 * `options.root` (valor, ref o getter): la raíz del flujo cuando `record` es
 * un descendiente; con ella se pre-bloquea a quien no tenga el turno de la
 * raíz, en los dos sentidos (`flowStore.getRootNotInTurn`).
 * `options.confirmWarnings(t)` → string[]: avisos de dominio que el diálogo
 * de la transición muestra antes de confirmar (p. ej. que «Aprobar» borra el
 * dictamen); con alguno, la transición siempre pasa por el diálogo.
 * `options.blockedBy(t)` → string[]: motivos de dominio que el servidor
 * aplica en el gancho del modelo (`validate_flow_transition`) y no en una
 * entry_rule; pre-bloquean la transición igual que las reglas (p. ej. cp:
 * «Aprobar» un bloque incompleto, decidido por `clears_rulings`).
 */
export function useFlowActions(record, appLabel, modelName, options = {}) {
  const dashStore = useDashboardStore()
  const flowStore = useFlowStore()
  const { sending, transition } = useFlow(
    () => toValue(appLabel), () => toValue(modelName),
    () => record.value?.id)

  const rootBlocked = () => options.root
    ? flowStore.getRootNotInTurn(toValue(options.root)) : []

  // Lo que las entry_rules necesitan saber además del objeto: el modelo,
  // la raíz (p. ej. el status del eje) y los hijos anidados.
  const ruleContext = () => ({
    modelName: toValue(modelName),
    root: options.root ? toValue(options.root) : record.value,
    children: flowStore.childrenOf(record.value, toValue(modelName)),
  })
  const entryRules = (t) => runEntryRules(
    t.entry_rules, record.value, ruleContext())
  const domainBlocked = (t) => options.blockedBy?.(t) || []

  // Cada transición viaja con `blocked` (motivos de la raíz, entry_rules y
  // regla de hijos) para que el menú pre-deshabilite las que fallarán;
  // onSelect re-valida por si el estado cambió entre el render y el clic.
  // Las que una regla declara ajenas a este objeto no se ofrecen.
  const transitions = computed(() => flowStore.getAvailableTransitions(
    record.value?.status, toValue(appLabel), toValue(modelName))
    .map((t) => ({ t, rules: entryRules(t) }))
    .filter(({ rules }) => !rules.hidden)
    .map(({ t, rules }) => {
      const childMissing = flowStore.getChildrenNotReady(
        record.value, t, toValue(modelName))
      const blocked = [...rootBlocked(), ...rules.missing,
        ...domainBlocked(t), ...childMissing]
      return blocked.length ? { ...t, blocked } : t
    }))
  const hasActions = computed(() => transitions.value.length > 0)
  const currentStatus = computed(
    () => flowStore.getStatus(record.value?.status))
  const events = computed(() => record.value?.flow_events || [])

  const actionDialog = ref(false)
  const pendingTransition = ref(null)
  const comment = ref('')
  const warningsOf = (t) => (t ? options.confirmWarnings?.(t) || [] : [])
  const pendingWarnings = computed(() => warningsOf(pendingTransition.value))

  const blockedDialog = ref(false)
  const blockedTitle = ref('')
  const blockedReasons = ref([])

  function block(title, reasons) {
    blockedTitle.value = title
    blockedReasons.value = reasons
    blockedDialog.value = true
  }

  // Devuelve el FlowEvent si transicionó; null si abrió un diálogo (bloqueo o
  // comentario) o falló. El consumidor usa el retorno para decidir, p.ej.,
  // cerrar su diálogo solo cuando el cambio realmente ocurrió.
  async function onSelect(t) {
    // Guardia anti doble-disparo: `sending` se activa síncrono al entrar a
    // `transition`, así que un segundo clic mientras el POST vuela se ignora.
    if (sending.value) return null
    // El bloqueo se anuncia con el verbo de la acción, no con el nombre del
    // status destino: «Reenviar a revisión», no «Reenviado a revisión».
    const verb = t.action_name || t.public_name
    const rootMissing = rootBlocked()
    if (rootMissing.length) {
      block(`Aún no puedes pasar a "${verb}"`, rootMissing)
      return null
    }
    const { missing } = entryRules(t)
    const domainMissing = domainBlocked(t)
    if (missing.length || domainMissing.length) {
      block(`Aún no puedes pasar a "${verb}"`, [...missing, ...domainMissing])
      return null
    }
    const childMissing = flowStore.getChildrenNotReady(
      record.value, t, toValue(modelName))
    if (childMissing.length) {
      block(`Aún no puedes pasar a "${verb}"`, childMissing)
      return null
    }
    // Un solo diálogo cubre confirmación, avisos y/o comentario (opcional u
    // obligatorio); solo la transición sin nada se ejecuta directo.
    if (t.requires_confirmation || t.comment_type !== 'none'
      || warningsOf(t).length) {
      pendingTransition.value = t
      comment.value = ''
      actionDialog.value = true
      return null
    }
    return runTransition(t, '')
  }

  async function runTransition(t, commentText) {
    const ev = await transition(t.name, commentText)
    if (!ev) return null
    closeDialog()
    record.value.status = ev.to_status
    if (!record.value.flow_events)
      record.value.flow_events = []
    record.value.flow_events.push(ev)
    dashStore.showSnackbar(`Estatus cambiado a "${t.public_name}"`)
    await options.onTransitioned?.(ev)
    return ev
  }

  // El comentario va siempre en el evento: vacío si comment_type es 'none' u
  // 'optional' sin texto; el motor valida el obligatorio.
  function confirmAction() {
    const t = pendingTransition.value
    if (!t) return
    return runTransition(t, comment.value)
  }

  function closeDialog() {
    actionDialog.value = false
    pendingTransition.value = null
    comment.value = ''
  }

  // Expuestos para que FlowStatusActions monte la válvula de admin con la
  // misma raíz y el mismo refresco que el consumidor configuró.
  const root = () => (options.root ? toValue(options.root) : null)
  const afterTransition = (ev) => options.onTransitioned?.(ev)

  return {
    root, afterTransition,
    sending, transitions, hasActions, currentStatus, events,
    actionDialog, pendingTransition, comment, pendingWarnings,
    blockedDialog, blockedTitle, blockedReasons, block,
    onSelect, runTransition, confirmAction, closeDialog,
  }
}