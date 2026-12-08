import { test, expect } from './fixtures'
import { setAuthCookie } from './helpers'
import {
  mockCatalogs, mockCurrentUser, mockFlowStatuses,
} from './mocks/handlers'
import { API_BASE } from './mocks/auth'
import {
  AXIS_LIST_URL, CP_AXIS_ID, CP_FLOW_STATUSES, CP_GROUP_ID,
  CP_OBSERVABLE_ID, CP_QUESTION_ID, CP_QUESTION_TEXT, OPTION_NO,
  OPTION_YES, capturePatch, cpIesCatalogs, cpIesUser, cpReviewerCatalogs,
  makeCpAxis, mockCpReviewerUser, mockGet,
} from './mocks/cp'

const AXIS_URL = `${API_BASE}/axis_value/${CP_AXIS_ID}/`
const OBSERVABLE = '1.1 Instancia de igualdad'

test.describe('Cuestionario principal — dictaminación final', () => {
  test('«Parcialmente» en la pregunta inicial viaja como init_answer',
    async ({ page, context }) => {
      const axis = makeCpAxis({ axisStatus: 'cp_filling',
        observableStatus: 'cp_pre_start', groupStatus: 'cp_pre_start',
        initAnswer: null })
      await setAuthCookie(context, 'test-token-ies-respuestas')
      await mockCurrentUser(page, cpIesUser('cp_filling'))
      await mockCatalogs(page, cpIesCatalogs)
      await mockFlowStatuses(page, CP_FLOW_STATUSES)
      await mockGet(page, AXIS_URL, axis)
      await mockGet(page, AXIS_LIST_URL, { results: [axis], total: 1 })
      const observable = (axis.observable_responses as any[])[0]
      const captured = await capturePatch(page,
        `${API_BASE}/observable_response/${CP_OBSERVABLE_ID}/`,
        (body) => ({ ...observable, ...body, status: 'cp_filling',
          axis_status: 'cp_filling' }))
      await mockGet(page,
        `${API_BASE}/observable_response/${CP_OBSERVABLE_ID}/`,
        { ...observable, init_answer: 'partial', status: 'cp_filling' })

      await page.goto('/respuestas/2025?tab=axis-1')
      await page.getByRole('button', { name: OBSERVABLE }).click()
      await page.getByRole('radio', { name: 'Parcialmente' }).check()

      await expect.poll(() => captured.length).toBe(1)
      expect(captured[0]).toEqual({ init_answer: 'partial' })
    })

  test('la revisora dictamina una pregunta y el PATCH lleva final_option',
    async ({ page, context }) => {
      const axis = makeCpAxis({ axisStatus: 'cp_final_ruling',
        observableStatus: 'cp_final_ruling',
        groupStatus: 'cp_final_ruling', initAnswer: 'yes',
        selected: OPTION_YES })
      await setAuthCookie(context, mockCpReviewerUser.token)
      await mockCurrentUser(page, mockCpReviewerUser)
      await mockCatalogs(page, cpReviewerCatalogs)
      await mockFlowStatuses(page, CP_FLOW_STATUSES)
      await mockGet(page, AXIS_URL, axis)
      await mockGet(page, AXIS_LIST_URL, { results: [axis], total: 1 })
      const group = (axis.observable_responses as any[])[0]
        .group_responses[0]
      const captured = await capturePatch(page,
        `${API_BASE}/group_response/${CP_GROUP_ID}/`,
        (body) => ({ ...group,
          a_responses: [{ ...group.a_responses[0],
            final_option: OPTION_NO }],
          ruling: { has_rulings: true, errors: [] },
          observable_status: 'cp_final_ruling',
          axis_status: 'cp_final_ruling', ...body }))

      await page.goto('/dashboard/axis_value')
      await page.getByText('Institucional').first().click()
      await page.getByRole('button', { name: OBSERVABLE }).click()
      const row = page.locator('[data-testid="cp-ruling-select"]').first()
      await row.click()
      await page.getByRole('option', { name: 'No', exact: true }).click()

      await expect.poll(() => captured.length).toBe(1)
      expect(captured[0]).toEqual({ a_responses: [
        { question: CP_QUESTION_ID, final_option: OPTION_NO }] })
      await expect(page.getByText(CP_QUESTION_TEXT)).toBeVisible()
    })

  test('administración ve la reversión bloqueada con el motivo del eje',
    async ({ page, context }) => {
      const reason = 'Este eje ya tenía respuestas con un dictamen vigente.'
      const axis = { ...makeCpAxis({ axisStatus: 'cp_final_ruling',
        observableStatus: 'cp_final_ruling',
        groupStatus: 'cp_final_ruling', initAnswer: 'yes',
        selected: OPTION_YES }), revert_errors: [reason] }
      const admin = { ...mockCpReviewerUser, is_staff: true }
      await setAuthCookie(context, admin.token)
      await mockCurrentUser(page, admin)
      await mockCatalogs(page, cpReviewerCatalogs)
      await mockFlowStatuses(page, CP_FLOW_STATUSES)
      await mockGet(page, AXIS_URL, axis)
      await mockGet(page, AXIS_LIST_URL, { results: [axis], total: 1 })

      await page.goto('/dashboard/axis_value')
      await page.getByText('Institucional').first().click()
      await expect(page.getByRole('button', { name: OBSERVABLE }))
        .toBeVisible()
      // El chip-menú del eje en el detalle (el del renglón no despliega).
      await page.locator('.v-chip').filter({ hasText: 'expand_more' })
        .filter({ hasText: 'En dictaminación final' }).click()
      const item = page.getByTestId('flow-extra-revert-final-ruling')
      await expect(item).toBeVisible()
      await expect(item).toContainText(reason)
      await expect(item).toHaveClass(/v-list-item--disabled/)
    })
})
