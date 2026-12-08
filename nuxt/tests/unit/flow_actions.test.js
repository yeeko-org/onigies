import { describe, it, expect, vi, beforeAll } from 'vitest'
import { computed, ref, toValue } from 'vue'
import { USERS, setupFlowStore } from './helpers/flow_store.js'
import { CP_RULE_MESSAGES } from '~/composables/flowRules.js'
import { groupTransitionBlockers } from '~/utils/cp_capture.js'
import { useFlowActions } from '~/composables/useFlowActions.js'

vi.mock('~/store/index.js', () => import('./helpers/main_store_stub.js'))
vi.mock('~/store/ies', () => ({ useIesStore: () => ({}) }))
vi.mock('~/store/dash.js', () => ({
  useDashboardStore: () => ({ showSnackbar: () => {} }),
}))
vi.mock('~/composables/useFlow.js', () => ({
  useFlow: () => ({ sending: { value: false }, transition: vi.fn() }),
}))

// useFlowActions lee los auto-imports de Nuxt como globales.
beforeAll(() => {
  vi.stubGlobal('computed', computed)
  vi.stubGlobal('ref', ref)
  vi.stubGlobal('toValue', toValue)
})

const PHASE = 'cp_final_ruling'
const INCOMPLETE = ['Falta responder: Opción 2']

function phaseGroup(extra = {}) {
  return ref({ id: 1, status: PHASE, flow_events: [],
    completion: { errors: [], warnings: [] },
    ruling: { has_rulings: true, in_force: false, errors: [] }, ...extra })
}

function kernelOf(group) {
  const axis = { status: PHASE, observable_responses: [] }
  return useFlowActions(group, 'answer', 'groupresponse', {
    root: () => axis,
    blockedBy: (t) => groupTransitionBlockers(group.value, t),
  })
}

const find = (kernel, name) => kernel.transitions.value
  .find((t) => t.name === name)

describe('reviewer menu pre-blocks «Aprobar» and «Dictaminar»', () => {
  it('«Aprobar» is blocked with the reasons of an incomplete block', () => {
    setupFlowStore({ user: USERS.reviewer })
    const group = phaseGroup({
      completion: { errors: INCOMPLETE, warnings: [] } })
    const kernel = kernelOf(group)
    expect(find(kernel, 'cp_approved').blocked).toEqual(INCOMPLETE)
    kernel.onSelect(find(kernel, 'cp_approved'))
    expect(kernel.blockedDialog.value).toBe(true)
    expect(kernel.blockedReasons.value).toEqual(INCOMPLETE)
  })

  it('«Dictaminar» is blocked while a value is missing or nothing differs',
    () => {
      setupFlowStore({ user: USERS.reviewer })
      const missing = kernelOf(phaseGroup({ ruling: {
        has_rulings: true, in_force: false, errors: INCOMPLETE } }))
      expect(find(missing, 'cp_ruled').blocked).toEqual(INCOMPLETE)
      const none = kernelOf(phaseGroup({ ruling: {
        has_rulings: false, in_force: false, errors: [] } }))
      expect(find(none, 'cp_ruled').blocked)
        .toEqual([CP_RULE_MESSAGES.NO_RULING_MESSAGE])
    })

  it('a complete block with a ruling offers both, unblocked', () => {
    setupFlowStore({ user: USERS.reviewer })
    const kernel = kernelOf(phaseGroup())
    expect(find(kernel, 'cp_approved').blocked).toBeUndefined()
    expect(find(kernel, 'cp_ruled').blocked).toBeUndefined()
  })
})
