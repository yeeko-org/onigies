import {
  getMissingFields, getUnratedFeatures,
} from '~/composables/good_practice_validation.js'
import { useMainStore } from '~/store/index.js'
import { devWarn } from '~/utils/log.js'

/**
 * Registry de reglas de UX del flujo: nombre → función(obj, ctx) → string[]
 * de faltantes ([] = cumple). El catálogo de status (Status.entry_rules)
 * nombra las reglas que deben cumplirse para mover un objeto a ese status;
 * aquí viven sus implementaciones, gemelas de `api/flow/entry_rules.py` con
 * los mismos nombres y textos. La regla de hijos (valid_child_statuses) NO
 * vive aquí: es un built-in del motor (useFlowStore.getChildrenNotReady).
 *
 * `ctx` = `{ modelName, root, children, statusOf }`: el modelo del objeto (el
 * backend lo sabe por `isinstance`), la raíz del flujo, los hijos anidados y
 * el lector del catálogo (`flowStore.getStatus`), para decidir por banderas
 * y no por nombres.
 *
 * Una regla puede declararse como `{ applies, check }`: `applies(obj, ctx)`
 * en falso significa que la transición no tiene sentido para ese objeto
 * (p. ej. un reajuste pedido sobre el eje) y el menú no la ofrece, en vez de
 * mostrarla deshabilitada para siempre; el servidor la rechaza igual.
 */

// --- cp: gemelas de `api/answer/flow_rules.py` -----------------------------

const CP_APPROVED = 'cp_approved'
const CP_RULED = 'cp_ruled'
const GROUP_MODEL = 'groupresponse'
const BP_DISCARDED = 'bp_discarded'

const READJUST_GROUP_ONLY = 'El reajuste se solicita sobre cada bloque de '
  + 'preguntas; el observable y el eje lo reciben solos.'
const READJUST_AXIS_OPEN = 'Solo se solicita reajuste con el eje cerrado '
  + '(aprobado o resuelto por dictamen). Si el eje está en ajustes, un '
  + 'bloque aprobado se retoma directamente; si está del lado de la '
  + 'revisión, espera a que lo resuelva.'
const REOPEN_GROUP_ONLY = 'Solo un bloque de preguntas aprobado se retoma '
  + 'directamente; el observable y el eje siguen a sus bloques.'
const REOPEN_AXIS_CLOSED = 'Un bloque aprobado se retoma directamente solo '
  + 'mientras el eje esté en ajustes; con el eje cerrado, solicita un '
  + 'reajuste.'
const NO_RULED_CHILD = 'Para resolver por dictamen hace falta al menos un '
  + 'elemento resuelto por dictamen; si todo se aprobó, usa «Aprobar».'
const NO_RULING_MESSAGE = 'Para resolver por dictamen hace falta al menos '
  + 'un valor final distinto a lo declarado; si todo está bien, usa '
  + '«Aprobar».'
const AXIS_HAS_RULINGS = 'Este eje tiene respuestas resueltas por dictamen '
  + 'o con un valor final fijado: ya no se devuelve a la institución. '
  + 'Mantén el cierre o inicia de nuevo la dictaminación final para '
  + 'corregirlo.'
const NO_ACTIVE_PRACTICE = 'Para enviar a revisión hace falta al menos una '
  + 'buena práctica sin descartar. Si no tienes buenas prácticas que '
  + 'reportar, responde «No / No deseo responder».'

const isGroup = (ctx) => ctx?.modelName === GROUP_MODEL
// El status del eje resuelto del catálogo; sin lector, nulo (no bloquea).
const axisStatus = (ctx) => ctx?.statusOf?.(ctx?.root?.status) ?? null

// Gemelas de `axis_is_closed` y `axis_in_adjustment`: cerrado = público;
// en ajustes = turno de la IES, no público y ya pasado por la revisión.
const axisIsClosed = (st) => !!st?.is_public
const axisInAdjustment = (st) => st?.role === 'ies' && !st.is_public
  && !!st.review_started

export const CP_RULE_MESSAGES = {
  READJUST_GROUP_ONLY, READJUST_AXIS_OPEN, REOPEN_GROUP_ONLY,
  REOPEN_AXIS_CLOSED, NO_RULED_CHILD, NO_RULING_MESSAGE, AXIS_HAS_RULINGS,
}
export const BP_RULE_MESSAGES = { NO_ACTIVE_PRACTICE }

const readjustClosedAxis = {
  applies: (obj, ctx) => isGroup(ctx),
  check(obj, ctx) {
    if (!isGroup(ctx)) return [READJUST_GROUP_ONLY]
    if (!axisIsClosed(axisStatus(ctx))) return [READJUST_AXIS_OPEN]
    return []
  },
}

const reopenApprovedGroup = {
  applies: (obj, ctx) => obj?.status !== CP_APPROVED || isGroup(ctx),
  check(obj, ctx) {
    if (obj?.status !== CP_APPROVED) return []
    if (!isGroup(ctx)) return [REOPEN_GROUP_ONLY]
    if (!axisInAdjustment(axisStatus(ctx))) return [REOPEN_AXIS_CLOSED]
    return []
  },
}

// El `ruling` del grupo lo calcula el servidor en cada lectura y en cada
// PATCH del dictamen: aquí no se recalculan topes.
function groupRulingReady(obj, ctx) {
  if (!isGroup(ctx)) return []
  if (!obj?.ruling?.has_rulings) return [NO_RULING_MESSAGE]
  return obj.ruling.errors || []
}

function hasRuledChild(obj, ctx) {
  if (isGroup(ctx)) return []
  const children = ctx?.children || []
  return children.some((c) => c.status === CP_RULED) ? [] : [NO_RULED_CHILD]
}

// Lee el eje anidado (observables → grupos); quien actúa es la revisión,
// que siempre recibe `ruling`. Con un eje sin anidar no bloquea: el POST
// decide.
function axisWithoutRulings(obj, ctx) {
  const axis = ctx?.root || obj
  const ruled = (node) => node?.status === CP_RULED
  const groups = (axis?.observable_responses || [])
    .flatMap((o) => o.group_responses || [])
  const hasRulings = ruled(axis)
    || (axis?.observable_responses || []).some(ruled)
    || groups.some((g) => ruled(g) || g.ruling?.has_rulings)
  return hasRulings ? [AXIS_HAS_RULINGS] : []
}

// Gemela de `active_practice_errors`: el envío lleva al menos una práctica
// sin descartar (los hijos anidados del paquete).
function hasActivePractice(obj, ctx) {
  const children = ctx?.children || []
  return children.some((c) => c.status !== BP_DISCARDED)
    ? [] : [NO_ACTIVE_PRACTICE]
}

const RULES = {
  practice_complete: getMissingFields,
  // Toda característica marcada debe estar calificada por la revisora
  // (final_option). Lee cats.feature del store para resolver nombre e is_other.
  features_rated: obj =>
    getUnratedFeatures(obj, useMainStore().cats.feature)
      .map(name => `Falta calificar el criterio: ${name}`),
  has_active_practice: hasActivePractice,
  readjust_closed_axis: readjustClosedAxis,
  reopen_approved_group: reopenApprovedGroup,
  axis_without_rulings: axisWithoutRulings,
  group_ruling_ready: groupRulingReady,
  has_ruled_child: hasRuledChild,
}

/**
 * Rol de una persona usuaria en el motor de flujo. Replica `User.is_reviewer`
 * del backend (is_superuser OR is_staff OR reviewer).
 */
export function flowRoleOf(user) {
  if (!user) return null
  return (user.is_superuser || user.is_staff || user.reviewer)
    ? 'reviewer' : 'ies'
}

/**
 * Evalúa las entry_rules de un status sobre un objeto. Devuelve
 * { ok, missing, hidden }: los faltantes de todas las reglas que fallan
 * (para alimentar FlowBlockedDialog) y si alguna regla dice que la
 * transición no aplica a este objeto (el menú no la ofrece).
 */
export function runEntryRules(entryRules, obj, ctx = {}) {
  const missing = []
  let hidden = false
  for (const name of entryRules || []) {
    const rule = RULES[name]
    if (!rule) {
      devWarn(`flowRules: regla desconocida "${name}"`)
      continue
    }
    if (typeof rule === 'function') {
      missing.push(...rule(obj, ctx))
      continue
    }
    if (!rule.applies(obj, ctx)) hidden = true
    missing.push(...rule.check(obj, ctx))
  }
  return { ok: missing.length === 0, missing, hidden }
}
