import { test, expect } from './fixtures'
import { setAuthCookie } from './helpers'
import {
  mockCatalogs, mockCurrentUser, mockFlowStatuses,
} from './mocks/handlers'
import { API_BASE } from './mocks/auth'
import {
  AXIS_LIST_URL, CP_AXIS_ID, CP_FLOW_STATUSES, CP_OBSERVABLE_ID,
  capturePatch, cpIesCatalogs, cpIesUser, makeCpAxis, mockGet,
} from './mocks/cp'
import type { Page } from '@playwright/test'

const AXIS_URL = `${API_BASE}/axis_value/${CP_AXIS_ID}/`
const OBSERVABLE_URL = `${API_BASE}/observable_response/${CP_OBSERVABLE_ID}/`
const OBSERVABLE = '1.1 Instancia de igualdad'
const INIT_QUESTION = '¿La IES cuenta con la medida?'
const DIALOG_TITLE = '¿Indicar que no cuentas con la medida?'
const DIALOG_TEXT = 'Al indicar que no cuentas con la medida, el '
  + 'observable y todos sus bloques pasan a «Sin la medida»'

/** La IES en /respuestas con el observable en la respuesta inicial dada;
 * devuelve los PATCH de la respuesta inicial. */
async function openObservable(
  page: Page, context: any, initAnswer: string | null,
): Promise<Record<string, unknown>[]> {
  const answered = initAnswer !== null
  const axis = makeCpAxis({ axisStatus: 'cp_filling',
    observableStatus: answered ? 'cp_filling' : 'cp_pre_start',
    groupStatus: answered ? 'cp_filling' : 'cp_pre_start', initAnswer })
  await setAuthCookie(context, 'test-token-ies-respuestas')
  await mockCurrentUser(page, cpIesUser('cp_filling'))
  await mockCatalogs(page, cpIesCatalogs)
  await mockFlowStatuses(page, CP_FLOW_STATUSES)
  await mockGet(page, AXIS_URL, axis)
  await mockGet(page, AXIS_LIST_URL, { results: [axis], total: 1 })
  const observable = (axis.observable_responses as any[])[0]
  const captured = await capturePatch(page, OBSERVABLE_URL,
    (body) => ({ ...observable, ...body, value: false,
      status: 'cp_not_present', axis_status: 'cp_filling' }))
  await mockGet(page, OBSERVABLE_URL,
    { ...observable, init_answer: 'no', value: false,
      status: 'cp_not_present' })
  await page.goto('/respuestas/2025?tab=axis-1')
  await page.getByRole('button', { name: OBSERVABLE }).click()
  return captured
}

const initRadio = (page: Page, name: string) => page
  .getByRole('radiogroup', { name: INIT_QUESTION })
  .getByRole('radio', { name, exact: true })

test.describe('Cuestionario principal — confirmación del «No» inicial', () => {
  test('desde una respuesta dada pide confirmar; cancelar la conserva',
    async ({ page, context }) => {
      const captured = await openObservable(page, context, 'yes')
      await expect(initRadio(page, 'Sí')).toBeChecked()

      await initRadio(page, 'No').click()
      const dialog = page.getByRole('dialog')
      await expect(dialog.getByText(DIALOG_TITLE)).toBeVisible()
      await expect(dialog.getByText(DIALOG_TEXT)).toBeVisible()
      await dialog.getByRole('button', { name: 'Cancelar' }).click()
      await expect(dialog).toBeHidden()
      await expect(initRadio(page, 'Sí')).toBeChecked()
      await expect(initRadio(page, 'No')).not.toBeChecked()
      expect(captured).toEqual([])

      await initRadio(page, 'No').click()
      await page.getByRole('dialog')
        .getByRole('button', { name: 'Continuar' }).click()
      await expect.poll(() => captured.length).toBe(1)
      expect(captured[0]).toEqual({ init_answer: 'no' })
    })

  test('desde «sin responder» el «No» se guarda sin preguntar',
    async ({ page, context }) => {
      const captured = await openObservable(page, context, null)
      await initRadio(page, 'No').click()
      await expect.poll(() => captured.length).toBe(1)
      expect(captured[0]).toEqual({ init_answer: 'no' })
      await expect(page.getByText(DIALOG_TITLE)).toHaveCount(0)
    })
})
