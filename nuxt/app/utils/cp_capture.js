/**
 * Lógica pura de la captura del cuestionario principal (flujo `cp`): el
 * borrador editable de cada grupo, el payload del PATCH y los resúmenes
 * por status. Sin Vue ni stores, para poder probarla aislada.
 *
 * El borrador de un grupo es un objeto por id de pregunta; el payload
 * solo lleva las filas que cambiaron contra la línea base, porque el
 * backend hace upsert por pregunta y nunca borra por omisión: mandar una
 * fila intacta crearía respuestas vacías donde la IES no tocó nada.
 */

// Por tipo de pregunta: la lista de preguntas en `observable_full`, la
// lista de respuestas en el grupo y cómo se arma cada fila del borrador.
export const CP_TYPES = {
  a_questions: {
    questions: 'a_questions',
    responses: 'a_responses',
    empty: () => ({ selected_option: null }),
    fromResponse: (r) => ({ selected_option: r.selected_option ?? null }),
  },
  b_questions: {
    questions: 'b_questions',
    responses: 'b_responses',
    empty: () => ({
      academic_instances_complying: null,
      admin_instances_complying: null,
    }),
    fromResponse: (r) => ({
      academic_instances_complying: r.academic_instances_complying ?? null,
      admin_instances_complying: r.admin_instances_complying ?? null,
    }),
  },
  reach: {
    questions: 'reach_questions',
    responses: 'reach_responses',
    empty: () => ({ not_focalized: false, sectors: [] }),
    fromResponse: (r) => ({
      not_focalized: !!r.not_focalized,
      sectors: [...(r.sectors || [])].sort((a, b) => a - b),
    }),
  },
  plans: {
    questions: 'plan_questions',
    responses: 'plan_responses',
    empty: () => ({
      media_plans: null, technical_plans: null,
      superior_plans: null, postgraduate_plans: null,
    }),
    fromResponse: (r) => ({
      media_plans: r.media_plans ?? null,
      technical_plans: r.technical_plans ?? null,
      superior_plans: r.superior_plans ?? null,
      postgraduate_plans: r.postgraduate_plans ?? null,
    }),
  },
  special: {
    questions: 'special_questions',
    responses: 'special_responses',
    empty: () => ({ total: null, complying: null }),
    fromResponse: (r) => ({
      total: r.total ?? null,
      complying: r.complying ?? null,
    }),
  },
}

// Niveles de planes de estudio en el orden del instrumento; `field` es a
// la vez la columna de PlanResponse y la pregunta general que la acota.
export const PLAN_LEVELS = [
  { field: 'media_plans', label: 'Nivel medio superior' },
  { field: 'technical_plans', label: 'Nivel técnico superior' },
  { field: 'superior_plans', label: 'Licenciatura' },
  { field: 'postgraduate_plans', label: 'Posgrado' },
]

export function questionsOf(observable, typeName) {
  const spec = CP_TYPES[typeName]
  return spec ? (observable?.[spec.questions] || []) : []
}

/** Borrador del grupo: una fila por pregunta del observable. */
export function buildDraft(group, observable) {
  const spec = CP_TYPES[group?.question_type]
  if (!spec) return {}
  const byQuestion = {}
  for (const r of group[spec.responses] || [])
    byQuestion[r.question] = r
  const draft = {}
  for (const q of questionsOf(observable, group.question_type)) {
    const saved = byQuestion[q.id]
    draft[q.id] = saved ? spec.fromResponse(saved) : spec.empty()
  }
  return draft
}

function normalizeRow(row) {
  if (!row || !Array.isArray(row.sectors)) return row
  return { ...row, sectors: [...row.sectors].sort((a, b) => a - b) }
}

const sameRow = (a, b) =>
  JSON.stringify(normalizeRow(a)) === JSON.stringify(normalizeRow(b))

/** Ids de pregunta cuya fila difiere de la línea base. */
export function changedQuestions(draft, baseline) {
  return Object.keys(draft || {})
    .filter((qid) => !sameRow(draft[qid], baseline?.[qid]))
}

/** `{<lista del tipo>: [filas cambiadas]}`, o null si no hay cambios. */
export function buildGroupPayload(typeName, draft, baseline) {
  const spec = CP_TYPES[typeName]
  if (!spec) return null
  const rows = changedQuestions(draft, baseline).map((qid) => ({
    question: Number(qid),
    ...normalizeRow(draft[qid]),
  }))
  return rows.length ? { [spec.responses]: rows } : null
}

/** Conteo `{status: n}` de una lista de objetos del flujo. */
export function countByStatus(rows) {
  const counts = {}
  for (const row of rows || [])
    if (row?.status) counts[row.status] = (counts[row.status] || 0) + 1
  return counts
}

/**
 * ¿Le queda trabajo de captura a la IES en este status? Por regla del
 * catálogo, no por nombre: es su turno y el contenido es editable. Lo
 * demás (en manos de la revisión, pospuesto, aprobado, terminal) cuenta
 * como resuelto de su lado.
 */
export function isPendingForIes(status) {
  return !!status && status.role === 'ies' && !!status.content_editable
}

/**
 * Cuántos observables de un conteo `{status: n}` ya no esperan captura
 * de la IES. `getStatus` resuelve el nombre contra el catálogo.
 */
export function resolvedCount(byStatus, getStatus) {
  let resolved = 0
  let total = 0
  for (const [name, n] of Object.entries(byStatus || {})) {
    total += n
    if (!isPendingForIes(getStatus(name))) resolved += n
  }
  return { resolved, total }
}

/**
 * Copia sobre el observable en pantalla el estado que devolvió el
 * servidor (respuesta inicial, status y timeline, propios y de cada
 * grupo). Las respuestas de los grupos no se tocan: ahí vive la línea
 * base del borrador que la IES puede tener a medias.
 */
export function applyObservableState(target, data) {
  if (!target || !data) return
  target.value = data.value
  target.init_answer = data.init_answer
  target.status = data.status
  target.flow_events = data.flow_events
  const fresh = Object.fromEntries(
    (data.group_responses || []).map((g) => [g.id, g]))
  for (const group of target.group_responses || []) {
    const g = fresh[group.id]
    if (!g) continue
    group.status = g.status
    group.flow_events = g.flow_events
    // El dictamen visible cambia con el status (la IES lo ve al resolverse).
    group.ruling = g.ruling
  }
}

/**
 * `{status: n}` convertido en filas `{name, count, st}` resueltas contra
 * el catálogo, la más urgente primero (priority del status).
 */
export function statusRows(byStatus, getStatus) {
  return Object.entries(byStatus || {})
    .map(([name, count]) => ({ name, count, st: getStatus(name) }))
    .filter((row) => row.st)
    .sort((a, b) => (b.st.priority || 0) - (a.st.priority || 0))
}

/**
 * La cola de un rol en un eje: cuántos observables y cuántos grupos
 * esperan su transición (el `role` del status es de quién es el turno).
 */
export function countInTurn(axis, role, getStatus) {
  let observables = 0
  let groups = 0
  for (const obs of axis?.observable_responses || []) {
    if (getStatus(obs.status)?.role === role) observables += 1
    for (const g of obs.group_responses || [])
      if (getStatus(g.status)?.role === role) groups += 1
  }
  return { observables, groups }
}

/**
 * El grupo que pide atención de un rol dentro de un observable: el de
 * mayor prioridad entre los que están en su turno y superan la prioridad
 * del propio observable (p. ej. uno devuelto con ajustes, o uno que la
 * IES completó mientras el observable sigue en llenado).
 */
export function attentionGroup(observable, role, getStatus) {
  const own = getStatus(observable?.status)?.priority || 0
  let best = null
  let bestPriority = own
  for (const g of observable?.group_responses || []) {
    const st = getStatus(g.status)
    if (st?.role !== role || (st.priority || 0) <= bestPriority) continue
    best = g
    bestPriority = st.priority || 0
  }
  return best
}

/**
 * La transición que el guardado mismo ya ejecuta: desde el status por
 * defecto, el primer guardado promueve al `auto_on_first_save`
 * (`assign_auto_status` del backend), así que ofrecerla aparte en el menú
 * de guardado sería prometer dos veces lo mismo. Null fuera de ese caso.
 */
export function transitionDoneBySave(currentStatus, transitions) {
  if (!currentStatus?.is_default) return null
  return (transitions || []).find((t) => t.auto_on_first_save) || null
}

/**
 * Guardar y luego transicionar. Si el guardado ya dejó el objeto en el
 * destino elegido (la promoción automática del primer guardado), el POST
 * sería una transición a sí mismo que el motor rechaza con 400: se omite
 * y la elección cuenta como hecha. `status` es un getter porque el
 * guardado muta el objeto.
 */
export async function saveThenTransition(t, { dirty, save, status, select }) {
  if (dirty && !(await save())) return { done: false }
  if (status() === t.name) return { done: true, skipped: true }
  const event = await select(t)
  return { done: !!event, event }
}

// ---------------------------------------------------------------------------
// Dictaminación final (adr-0034): el dictamen vive en la misma fila que lo
// declarado, un campo `final_*` por campo declarado. Vacío = se acepta.
// ---------------------------------------------------------------------------

// Por tipo: campo declarado → campo del dictamen. Gemelo de `RULINGS` en
// `api/answer/models.py`.
export const RULING_FIELDS = {
  a_questions: { selected_option: 'final_option' },
  b_questions: {
    academic_instances_complying: 'final_academic_instances_complying',
    admin_instances_complying: 'final_admin_instances_complying',
  },
  reach: { not_focalized: 'final_not_focalized', sectors: 'final_sectors' },
  plans: {
    media_plans: 'final_media_plans',
    technical_plans: 'final_technical_plans',
    superior_plans: 'final_superior_plans',
    postgraduate_plans: 'final_postgraduate_plans',
  },
  special: { total: 'final_total', complying: 'final_complying' },
}

// Un M2M no puede ser nulo: la bandera separa «dictaminado sin sectores» de
// «se acepta».
export const SECTORS_RULED_FLAG = 'final_sectors_ruled'

// Valor de la opción «Se acepta» en los selects: un v-select no muestra el
// título de un ítem cuyo valor es null.
export const ACCEPT = 'accept'

export const ACCEPT_LABEL = 'Se acepta'
export const ACCEPTED_LABEL = 'Se aceptó'

/** Filas guardadas del grupo, por id de pregunta. */
export function responsesByQuestion(group) {
  const spec = CP_TYPES[group?.question_type]
  const byQuestion = {}
  for (const r of (spec && group[spec.responses]) || [])
    byQuestion[r.question] = r
  return byQuestion
}

/**
 * El dictamen de un campo declarado de la fila; null = se acepta. Los
 * sectores se devuelven como lista solo si están dictaminados.
 */
export function rulingOf(typeName, row, field) {
  const final = RULING_FIELDS[typeName]?.[field]
  if (!row || !final) return null
  if (field === 'sectors')
    return row[SECTORS_RULED_FLAG] ? [...(row[final] || [])] : null
  return row[final] ?? null
}

/** ¿La fila tiene algún dictamen? */
export function rowHasRuling(typeName, row) {
  return Object.keys(RULING_FIELDS[typeName] || {})
    .some((field) => rulingOf(typeName, row, field) !== null)
}

/** El valor otorgado: el dictamen si existe, si no lo declarado. */
export function grantedOf(typeName, row, field) {
  const ruling = rulingOf(typeName, row, field)
  if (ruling !== null) return ruling
  return row?.[field] ?? null
}

/**
 * Opciones del select de dictamen de una pregunta A: «Se acepta» y la
 * escala sin lo declarado (las tres si no hay respuesta). `scale` con la
 * forma de YesNoRadio (`{value, text}`).
 */
export function optionRulingChoices(scale, declared) {
  return [
    { title: ACCEPT_LABEL, value: ACCEPT },
    ...(scale || []).filter((o) => o.value !== declared)
      .map((o) => ({ title: o.text, value: o.value })),
  ]
}

/** «Se acepta» y lo contrario de una casilla declarada. */
export function toggleRulingChoices(declared) {
  return [
    { title: ACCEPT_LABEL, value: ACCEPT },
    declared
      ? { title: '☐ Quitar', value: false }
      : { title: '☑ Agregar', value: true },
  ]
}

/** Valor de un select de dictamen: ACCEPT en lugar de null. */
export const choiceOf = (ruling) => (ruling === null ? ACCEPT : ruling)
/** Lo que viaja al servidor: null en lugar de ACCEPT. */
export const rulingFromChoice = (choice) => (choice === ACCEPT ? null : choice)

/**
 * La elección de un sector en el select de dictamen: ACCEPT si su
 * pertenencia final es la declarada; si no, la pertenencia final (true =
 * agregado, false = quitado).
 */
export function sectorChoice(row, sectorId) {
  const declared = (row?.sectors || []).includes(sectorId)
  if (!row?.[SECTORS_RULED_FLAG]) return ACCEPT
  const final = (row.final_sectors || []).includes(sectorId)
  return final === declared ? ACCEPT : final
}

/**
 * Campos del dictamen de sectores tras elegir `choice` para un sector:
 * parte del dictamen vigente (o de lo declarado) y cambia solo ese sector.
 * Si el resultado iguala lo declarado se vuelve a «se acepta» con la
 * bandera en falso; mandar la lista es dictaminar (`[]` incluido).
 */
export function sectorsRulingFields(row, sectorId, choice) {
  const declared = new Set(row?.sectors || [])
  const current = new Set(row?.[SECTORS_RULED_FLAG]
    ? (row.final_sectors || []) : declared)
  const wanted = choice === ACCEPT ? declared.has(sectorId) : !!choice
  if (wanted) current.add(sectorId)
  else current.delete(sectorId)
  const list = [...current].sort((a, b) => a - b)
  const same = list.length === declared.size
    && list.every((id) => declared.has(id))
  return same ? { [SECTORS_RULED_FLAG]: false } : { final_sectors: list }
}

/** PATCH de una sola fila del dictamen: `{<lista>: [{question, …}]}`. */
export function buildRulingPayload(typeName, questionId, fields) {
  const spec = CP_TYPES[typeName]
  if (!spec) return null
  return { [spec.responses]: [{ question: Number(questionId), ...fields }] }
}
