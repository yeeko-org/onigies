// Fixtures del cuestionario principal (flujo `cp`): un eje con un solo
// observable y su bloque de armonización e institucionalización (tipo A),
// con la forma de `AxisValueFullSerializer`. El catálogo de status es el
// fixture que el backend vuelca del seed (`dump_flow_catalog`), el mismo
// de Vitest: no se transcribe a mano.

import type { Page, Route } from '@playwright/test'
import flowCatalog from
  '../../tests/unit/fixtures/flow_catalog.json' with { type: 'json' }
import { API_BASE, mockIesRespuestasUser, mockRespuestasCatalogs } from
  './auth'

export const CP_FLOW_STATUSES = flowCatalog

export const CP_AXIS_ID = 201
export const CP_OBSERVABLE_ID = 301
export const CP_GROUP_ID = 401
export const CP_QUESTION_ID = 501
export const CP_QUESTION_TEXT = 'Existe una instancia responsable de la '
  + 'igualdad de género'

// Opciones de la escala A en el orden Sí / Parcialmente / No.
export const OPTION_YES = 2
export const OPTION_PARTIAL = 1
export const OPTION_NO = 3
const A_OPTIONS = [
  { id: OPTION_YES, text: 'Sí', value: '1.00' },
  { id: OPTION_PARTIAL, text: 'Parcialmente', value: '0.50' },
  { id: OPTION_NO, text: 'No', value: '0.00' },
]

const QUESTION_TYPES = [{
  name: 'a_questions', public_name: 'Armonización e institucionalización',
  model_question: 'AQuestion', default_weight: '5.00',
  model_response: 'AResponse', order: 1, required: true, icon: 'gavel',
  color: 'indigo', description: 'Normas, instancias y procedimientos.',
}]

export const mockCpReviewerUser = {
  id: 2,
  email: 'revisora@example.com',
  first_name: 'Revisora',
  last_name: 'CIGU',
  token: 'test-token-reviewer-cp',
  is_staff: false,
  is_superuser: false,
  reviewer: true,
  is_full_editor: false,
  is_ies: false,
  institution: null,
  institution_details: null,
}

const USERS = [
  { id: 1, username: 'ies', is_staff: false, is_superuser: false,
    first_name: '', last_name: '', reviewer: false, full_name: 'IES' },
  { id: 2, username: 'rev', is_staff: false, is_superuser: false,
    first_name: '', last_name: '', reviewer: true, full_name: 'Revisora' },
]

// Lo que recibe una sesión de IES: la fila recortada de `/catalogs/all/`.
const IES_USERS = [
  { id: 1, first_name: 'IES', last_name: '', full_name: 'IES',
    reviewer: false },
  { id: 2, first_name: 'Revisora', last_name: '', full_name: 'Revisora',
    reviewer: true },
]

// Catálogos para /respuestas: los de las fichas más los que lee la captura.
export const cpIesCatalogs = {
  ...mockRespuestasCatalogs,
  question_type: QUESTION_TYPES,
  a_option: A_OPTIONS,
  user: IES_USERS,
  flow_roles: { reviewer: 'Revisora', ies: 'Institución' },
}

// Catálogos del dashboard de la revisora: solo la colección de ejes, sin
// filtros, más lo que lee la captura.
export const cpReviewerCatalogs = {
  levels: [{ key_name: 'primary', name: 'Colección principal' }],
  flow_roles: { reviewer: 'Revisora', ies: 'Institución' },
  collections: [{
    app_label: 'survey', snake_name: 'axis_value', model_name: 'AxisValue',
    name: 'Eje del cuestionario', plural_name: 'Ejes del cuestionario',
    level: 'primary', cat_params: { init_display: true, hide_create: true },
    sort_fields: [], extra_massive_edit_fields: [], icon: null, color: null,
    open_insertion: false, optional_category: false, available_actions: [],
    xls_export: false, all_filters: [], fields: [], pk: 'id',
    name_field: null, has: { comments: false, description: false,
      help_text: false, order: false, color: false, icon: false },
  }],
  filter_groups: [],
  axis: [{ id: 1, short_name: 'Institucional', name: 'Institucional',
    color: 'indigo', icon: 'account_balance' }],
  institution: [{ id: 5, name: 'Universidad de Prueba', acronym: 'UP',
    is_test: true }],
  period: [{ year: 2025 }],
  question_type: QUESTION_TYPES,
  a_option: A_OPTIONS,
  user: USERS,
}

type AxisOptions = {
  axisStatus: string
  observableStatus: string
  groupStatus: string
  initAnswer: string | null
  selected?: number | null
  final?: number | null
}

/** El eje completo (`GET /axis_value/<id>/`) con su único observable. */
export function makeCpAxis(opts: AxisOptions): Record<string, unknown> {
  const answered = opts.selected !== undefined && opts.selected !== null
  const group = {
    id: CP_GROUP_ID, observable_response: CP_OBSERVABLE_ID,
    question_type: 'a_questions', status: opts.groupStatus,
    a_responses: answered ? [{ id: 601, question: CP_QUESTION_ID,
      selected_option: opts.selected, final_option: opts.final ?? null }]
      : [],
    b_responses: [], reach_responses: [], plan_responses: [],
    special_responses: [], value: null, flow_events: [],
    flow_attachments: [], completion: { errors: [], warnings: [] },
    ruling: { has_rulings: !!opts.final, errors: [] },
  }
  return {
    id: CP_AXIS_ID, survey: 100, axis: 1, status: opts.axisStatus,
    axis_full: { id: 1, order: 1, name: 'Institucional',
      short_name: 'Institucional', slug: null, icon: 'account_balance',
      color: 'indigo', hex_color: null, description: null },
    institution: 5, institution_acronym: 'UP', period: 2025,
    observables_by_status: { [opts.observableStatus]: 1 },
    not_sent_message: 'El eje aún no se ha enviado a revisión.',
    in_review_message: 'El eje está en turno de la revisión.',
    value: null, flow_events: [],
    a_options: A_OPTIONS,
    gen_denominators: {},
    cp_capture: { open: true, reason: null, open_at: null },
    observable_responses: [{
      id: CP_OBSERVABLE_ID, survey: 100, observable: 1,
      axis_value: CP_AXIS_ID, status: opts.observableStatus,
      init_answer: opts.initAnswer,
      value: opts.initAnswer === null ? null : opts.initAnswer !== 'no',
      observable_full: {
        id: 1, number: '1.1', order: 1, name: 'Instancia de igualdad',
        description: null, init_question: '¿La IES cuenta con la medida?',
        a_main_question: null, a_main_subtitle: null, note: null,
        component: 1, component_name: 'Estructura',
        a_questions: [{ id: CP_QUESTION_ID, text: CP_QUESTION_TEXT,
          order: 1 }],
        b_questions: [], reach_questions: [], plan_questions: [],
        special_questions: [],
      },
      group_responses: [group],
      flow_events: [],
    }],
  }
}

// La IES de /respuestas con el eje 201 en su encuesta.
export function cpIesUser(axisStatus: string): Record<string, unknown> {
  const user = structuredClone(mockIesRespuestasUser) as Record<string, any>
  user.institution_details.surveys[0].axis_values = [
    { id: CP_AXIS_ID, axis: 1, status: axisStatus }]
  return user
}

/** GET de un recurso que devuelve siempre el mismo cuerpo. */
export async function mockGet(
  page: Page, url: string | RegExp, body: unknown,
): Promise<void> {
  await page.route(url, async (route: Route) => {
    if (route.request().method() !== 'GET') {
      await route.fallback()
      return
    }
    await route.fulfill({ status: 200, contentType: 'application/json',
      body: JSON.stringify(body) })
  })
}

/**
 * PATCH capturado: devuelve el arreglo de cuerpos enviados y responde con
 * lo que arma `reply` a partir del cuerpo.
 */
export async function capturePatch(
  page: Page, url: string,
  reply: (body: Record<string, unknown>) => Record<string, unknown>,
): Promise<Record<string, unknown>[]> {
  const captured: Record<string, unknown>[] = []
  await page.route(url, async (route: Route) => {
    if (route.request().method() !== 'PATCH') {
      await route.fallback()
      return
    }
    const body = route.request().postDataJSON()
    captured.push(body)
    await route.fulfill({ status: 200, contentType: 'application/json',
      body: JSON.stringify(reply(body)) })
  })
  return captured
}

export const AXIS_LIST_URL = new RegExp(
  `^${API_BASE.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}/axis_value/(\\?.*)?$`)
