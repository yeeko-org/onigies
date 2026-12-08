import { describe, it, expect, vi } from 'vitest'
import { USERS, setupFlowStore } from './helpers/flow_store.js'
import { seedCatalog } from './helpers/flow_catalog.js'
import {
  BP_RULE_MESSAGES, CP_RULE_MESSAGES, runEntryRules,
} from '~/composables/flowRules.js'

vi.mock('~/store/index.js', () => import('./helpers/main_store_stub.js'))
vi.mock('~/store/ies', () => ({ useIesStore: () => ({}) }))

const usersById = Object.fromEntries(
  Object.values(USERS).map((u) => [u.id, u]))

describe('auth.is_admin', () => {
  it.each([
    ['superuser', true],
    ['staff', true],
    ['reviewer', false],
    ['ies', false],
  ])('%s → %s', (key, expected) => {
    const { auth } = setupFlowStore({ user: USERS[key] })
    expect(auth.is_admin).toBe(expected)
  })
})

describe('isAdminEvent', () => {
  const offGraph = { from_status: 'bp_for_ruling',
    to_status: 'bp_need_changes', comment: 'error' }

  it('an event written by the admin valve is an admin event', () => {
    const { flow } = setupFlowStore()
    expect(flow.isAdminEvent({ ...offGraph, kind: 'admin' })).toBe(true)
  })

  it('an off-graph domain write with a reason is not', () => {
    const { flow } = setupFlowStore()
    expect(flow.isAdminEvent({ ...offGraph, kind: 'domain' })).toBe(false)
  })

  it('a legal edge with a comment is a normal transition', () => {
    const { flow } = setupFlowStore()
    const ev = { from_status: 'bp_completed', to_status: 'bp_rejected',
      comment: 'no cumple', kind: 'flow' }
    expect(flow.isAdminEvent(ev)).toBe(false)
  })

  it('a pure comment is not an admin event', () => {
    const { flow } = setupFlowStore()
    const ev = { from_status: null, to_status: null, comment: 'nota' }
    expect(flow.isAdminEvent(ev)).toBe(false)
  })
})

describe('getAdminTargets', () => {
  const names = (targets) => targets.map((t) => t.name).sort()

  it('reads per-status admin_targets, sorted by priority', () => {
    const catalog = seedCatalog()
    catalog.bp_for_ruling.admin_targets = ['bp_rejected', 'bp_need_changes']
    const { flow } = setupFlowStore({ catalog })
    const targets = flow.getAdminTargets(
      'bp_for_ruling', 'example', 'goodpractice')
    expect(targets.map((t) => t.name))
      .toEqual(['bp_need_changes', 'bp_rejected'])
  })

  it('subtracts next_statuses from per-status admin_targets too', () => {
    const catalog = seedCatalog()
    catalog.bp_completed.admin_targets = [
      'bp_completed', 'bp_adjusted', 'bp_need_changes', 'bp_for_ruling',
      'bp_rejected']
    const { flow } = setupFlowStore({ catalog })
    const targets = flow.getAdminTargets(
      'bp_completed', 'example', 'goodpractice')
    expect(names(targets)).toEqual(['bp_adjusted'])
  })
})

describe('canEditComment / eventSide', () => {
  const sent = { status: 'bp_sent' }
  const byReviewer = { user: USERS.reviewer.id, comment: 'nota' }

  function asReviewer() {
    return setupFlowStore({ user: USERS.reviewer, users: usersById }).flow
  }

  it('reviewer edits a reviewer-side event while the root is theirs', () => {
    const flow = asReviewer()
    expect(flow.eventSide(byReviewer)).toBe('reviewer')
    expect(flow.canEditComment(byReviewer, sent)).toBe(true)
  })

  it('not once the root is in the IES turn', () => {
    const flow = asReviewer()
    expect(flow.canEditComment(byReviewer, { status: 'bp_need_changes' }))
      .toBe(false)
  })

  it('not with a terminal root', () => {
    const flow = asReviewer()
    expect(flow.canEditComment(byReviewer, { status: 'bp_finished' }))
      .toBe(false)
  })

  it('not on an event of the other side', () => {
    const flow = asReviewer()
    const byIes = { user: USERS.ies.id, comment: 'respuesta' }
    expect(flow.eventSide(byIes)).toBe('ies')
    expect(flow.canEditComment(byIes, sent)).toBe(false)
  })

  it('an author missing from the catalog counts as reviewer', () => {
    const flow = asReviewer()
    const byUnknown = { user: 999, comment: 'staff' }
    expect(flow.eventSide(byUnknown)).toBe('reviewer')
    expect(flow.canEditComment(byUnknown, sent)).toBe(true)
  })
})

describe('canEditComment: current round only', () => {
  const at = (minute) => `2026-10-02T10:${String(minute).padStart(2, '0')}:00Z`
  const move = (from, to, minute) => ({ from_status: from, to_status: to,
    created_at: at(minute), user: USERS.ies.id })
  // bp_sent (1) → bp_need_changes (3) → bp_resent (5)
  const root = { status: 'bp_resent', flow_events: [
    move('bp_draft', 'bp_sent', 1),
    move('bp_sent', 'bp_need_changes', 3),
    move('bp_need_changes', 'bp_resent', 5),
  ] }
  const note = (minute, user = USERS.reviewer.id) => (
    { user, comment: 'nota', created_at: at(minute) })

  function as(user) {
    return setupFlowStore({ user, users: usersById }).flow
  }

  it('reviewer: a comment of the first round is frozen', () => {
    expect(as(USERS.reviewer).canEditComment(note(2), root)).toBe(false)
  })

  it('reviewer: a comment after the root came back is editable', () => {
    expect(as(USERS.reviewer).canEditComment(note(6), root)).toBe(true)
  })

  it('IES: only what was written after bp_need_changes', () => {
    const iesRoot = { ...root, status: 'bp_need_changes',
      flow_events: root.flow_events.slice(0, 2) }
    const flow = as(USERS.ies)
    expect(flow.canEditComment(note(0, USERS.ies.id), iesRoot)).toBe(false)
    expect(flow.canEditComment(note(4, USERS.ies.id), iesRoot)).toBe(true)
  })

  it('a root that never changed side keeps every comment editable', () => {
    const flow = as(USERS.ies)
    const draft = { status: 'bp_draft', flow_events: [] }
    expect(flow.canEditComment(note(0, USERS.ies.id), draft)).toBe(true)
  })

  it('a root without flow_events falls back to turn and side', () => {
    expect(as(USERS.reviewer).canEditComment(note(2), { status: 'bp_resent' }))
      .toBe(true)
  })
})

describe('canEditComment: admin reason', () => {
  const root = { status: 'bp_sent' }
  const reason = { from_status: 'bp_for_ruling', kind: 'admin',
    to_status: 'bp_need_changes', comment: 'error', user: USERS.staff.id }

  it('a reviewer without admin cannot edit it', () => {
    const flow = setupFlowStore({ user: USERS.reviewer, users: usersById })
      .flow
    expect(flow.canEditComment(reason, root)).toBe(false)
  })

  it('an admin account can', () => {
    const flow = setupFlowStore({ user: USERS.staff, users: usersById }).flow
    expect(flow.canEditComment(reason, root)).toBe(true)
  })
})

describe('getAdminRootBlock', () => {
  it('open when the root is on the reviewer side', () => {
    const { flow } = setupFlowStore()
    expect(flow.getAdminRootBlock({ status: 'bp_sent' })).toEqual([])
  })

  it('names the root not_sent_message while in the IES turn', () => {
    const { flow } = setupFlowStore()
    const root = { status: 'bp_need_changes', not_sent_message: 'Aún no' }
    expect(flow.getAdminRootBlock(root)).toEqual(['Aún no'])
  })

  it('falls back to a generic text without not_sent_message', () => {
    const { flow } = setupFlowStore()
    const reasons = flow.getAdminRootBlock({ status: 'bp_draft' })
    expect(reasons).toHaveLength(1)
    expect(reasons[0]).toMatch(/no ha enviado/)
  })

  it('reports a closed root as closed', () => {
    const { flow } = setupFlowStore()
    const reasons = flow.getAdminRootBlock({ status: 'bp_finished' })
    expect(reasons).toHaveLength(1)
    expect(reasons[0]).toMatch(/cerrado/)
  })
})

describe('getRootNotInTurn', () => {
  const as = (user) => setupFlowStore({ user }).flow

  it('IES with the root in review: the root in_review_message', () => {
    const root = { status: 'cp_in_review', in_review_message: 'En revisión' }
    expect(as(USERS.ies).getRootNotInTurn(root)).toEqual(['En revisión'])
  })

  it('IES with the root in review: generic text without the message', () => {
    const reasons = as(USERS.ies).getRootNotInTurn({ status: 'cp_in_review' })
    expect(reasons).toHaveLength(1)
    expect(reasons[0]).toMatch(/turno de la revisión/)
  })

  it('reviewer with the root on the IES side: not_sent_message', () => {
    const root = { status: 'cp_filling', not_sent_message: 'Sin enviar' }
    expect(as(USERS.reviewer).getRootNotInTurn(root)).toEqual(['Sin enviar'])
    const fallback = as(USERS.reviewer).getRootNotInTurn(
      { status: 'cp_filling' })
    expect(fallback[0]).toMatch(/no ha enviado/)
  })

  it('nobody holds a terminal root', () => {
    for (const user of [USERS.ies, USERS.reviewer]) {
      const reasons = as(user).getRootNotInTurn({ status: 'bp_finished' })
      expect(reasons).toHaveLength(1)
      expect(reasons[0]).toMatch(/cerrado/)
    }
  })

  it('no reasons in the user turn', () => {
    expect(as(USERS.ies).getRootNotInTurn({ status: 'cp_filling' }))
      .toEqual([])
    expect(as(USERS.reviewer).getRootNotInTurn({ status: 'cp_final_ruling' }))
      .toEqual([])
  })

  it('a null or unknown root does not block: the POST decides', () => {
    const flow = as(USERS.ies)
    expect(flow.getRootNotInTurn(null)).toEqual([])
    expect(flow.getRootNotInTurn({ status: 'unknown' })).toEqual([])
  })
})

describe('entry rules: nothing_ruled_in_axis', () => {
  const ctxOf = (root) => ({ modelName: 'groupresponse', root,
    children: [] })
  const axisWith = (group) => ({ status: 'cp_in_review',
    observable_responses: [{ status: 'cp_completed',
      group_responses: [group] }] })

  it('lets an approved-only axis return to the institution', () => {
    setupFlowStore({ user: USERS.reviewer })
    const group = { status: 'cp_voluntary_readjust',
      ruling: { has_rulings: false } }
    const res = runEntryRules(['nothing_ruled_in_axis'], group,
      ctxOf(axisWith(group)))
    expect(res.ok).toBe(true)
  })

  it('a ruling not in force does not block the return', () => {
    setupFlowStore({ user: USERS.reviewer })
    const group = { status: 'cp_completed',
      ruling: { has_rulings: true, in_force: false } }
    const res = runEntryRules(['nothing_ruled_in_axis'], group,
      ctxOf(axisWith(group)))
    expect(res.ok).toBe(true)
  })

  it('refuses while any group of the axis holds a ruling in force', () => {
    setupFlowStore({ user: USERS.reviewer })
    const axis = axisWith({ status: 'cp_ruled',
      ruling: { has_rulings: true, in_force: true } })
    const res = runEntryRules(['nothing_ruled_in_axis'], axis,
      { ...ctxOf(axis), modelName: 'axisvalue' })
    expect(res.missing).toEqual([CP_RULE_MESSAGES.AXIS_HAS_RULED])
  })

  it('decides by the ruling in force, never by a status name', () => {
    setupFlowStore({ user: USERS.reviewer })
    const axis = { ...axisWith({ status: 'cp_ruled',
      ruling: { has_rulings: false, in_force: false } }),
    status: 'cp_ruled' }
    const res = runEntryRules(['nothing_ruled_in_axis'], axis,
      { ...ctxOf(axis), modelName: 'axisvalue' })
    expect(res.ok).toBe(true)
  })
})

describe('entry rules of 2026-12-07: preliminary request and ruled history',
  () => {
    const obsCtx = (children) => ({ modelName: 'observableresponse',
      root: { status: 'cp_filling' }, children })

    it('a preliminary request needs one postponed block', () => {
      setupFlowStore({ user: USERS.ies })
      const obs = { status: 'cp_filling' }
      const none = runEntryRules(['has_postponed_group'], obs,
        obsCtx([{ status: 'cp_completed' }, { status: 'cp_approved' }]))
      expect(none.missing).toEqual([CP_RULE_MESSAGES.NO_POSTPONED_GROUP])
      const one = runEntryRules(['has_postponed_group'], obs,
        obsCtx([{ status: 'cp_completed' }, { status: 'cp_postponed' }]))
      expect(one.ok).toBe(true)
    })

    it('the readjust of the only ruled block refuses the return until '
      + 'the reviewer approves it', () => {
      setupFlowStore({ user: USERS.reviewer })
      const group = { status: 'cp_voluntary_readjust',
        ruling: { has_rulings: true, in_force: true } }
      const axis = { status: 'cp_voluntary_readjust',
        observable_responses: [{ status: 'cp_voluntary_readjust',
          group_responses: [group] }] }
      const ctx = { modelName: 'groupresponse', root: axis, children: [] }
      const res = runEntryRules(['nothing_ruled_in_axis'], group, ctx)
      expect(res.missing).toEqual([CP_RULE_MESSAGES.AXIS_HAS_RULED])
      // «Aprobar» borra el dictamen: el servidor lo manda sin vigencia.
      group.status = 'cp_approved'
      group.ruling = { has_rulings: false, in_force: false }
      const obs = axis.observable_responses[0]
      const after = runEntryRules(['nothing_ruled_in_axis'], obs,
        { modelName: 'observableresponse', root: axis, children: [group] })
      expect(after.ok).toBe(true)
    })
  })

describe('entry rules: reopen_approved_group reads the axis from the store',
  () => {
    it('an approved group reopens only with the axis in adjustment', () => {
      setupFlowStore({ user: USERS.ies })
      const group = { status: 'cp_approved' }
      const inRound = runEntryRules(['reopen_approved_group'], group,
        { modelName: 'groupresponse', root: { status: 'cp_need_changes' } })
      expect(inRound.ok).toBe(true)
      const closed = runEntryRules(['reopen_approved_group'], group,
        { modelName: 'groupresponse', root: { status: 'cp_approved' } })
      expect(closed.missing).toEqual([CP_RULE_MESSAGES.REOPEN_AXIS_CLOSED])
    })
  })

describe('entry rules: has_active_practice', () => {
  const ctx = (children) => ({ modelName: 'goodpracticepackage', children })

  it('refuses a package whose practices are all discarded', () => {
    const res = runEntryRules(['has_active_practice'], {},
      ctx([{ status: 'bp_discarded' }]))
    expect(res.missing).toEqual([BP_RULE_MESSAGES.NO_ACTIVE_PRACTICE])
  })

  it('the resend carries the rule too', () => {
    expect(seedCatalog().bp_resent.entry_rules)
      .toContain('has_active_practice')
  })

  it('accepts one practice that is not discarded', () => {
    const res = runEntryRules(['has_active_practice'], {},
      ctx([{ status: 'bp_discarded' }, { status: 'bp_completed' }]))
    expect(res.ok).toBe(true)
  })
})
