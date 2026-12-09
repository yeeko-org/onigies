import { test, expect } from './fixtures'
import { setAuthCookie } from './helpers'
import {
  mockCatalogs, mockCurrentUser, mockFlowStatuses,
} from './mocks/handlers'
import {
  API_BASE, mockIesRespuestasUser, mockRespuestasCatalogs,
} from './mocks/auth'
import { CP_FLOW_STATUSES, mockGet } from './mocks/cp'

const PACKAGE_ID = 900

test.describe('Buenas prácticas — periodo de envío cerrado', () => {
  test('la IES que nunca contestó el Sí/No ve el aviso y no las opciones',
    async ({ page, context }) => {
      const user = structuredClone(mockIesRespuestasUser) as any
      user.institution_details.surveys[0].packages = [
        { id: PACKAGE_ID, status: 'bp_draft' }]
      await setAuthCookie(context, user.token)
      await mockCurrentUser(page, user)
      await mockCatalogs(page, mockRespuestasCatalogs)
      await mockFlowStatuses(page, CP_FLOW_STATUSES)
      await mockGet(page, `${API_BASE}/good_practice_package/${PACKAGE_ID}/`, {
        id: PACKAGE_ID,
        status: 'bp_draft',
        has_good_practices: null,
        good_practices: [],
        flow_events: [],
        survey_full: {
          period_full: {
            is_bp_submission_closed: true, submission_deadline: null },
        },
      })

      await page.goto('/respuestas/2025?tab=bp')

      await expect(page.getByText('El periodo de envío ya cerró.'))
        .toBeVisible()
      await expect(page.getByRole('radio')).toHaveCount(0)
    })
})
