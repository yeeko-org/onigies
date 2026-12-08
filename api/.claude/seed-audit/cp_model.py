"""Abstract model of the cp hierarchy under the real seed and the engine
rules as coded at HEAD 4926424 plus the working tree of 2026-12-07, third
pass (run 6: the start+revert macro only from a state where no group holds
ruled_hist, `revert_allowed`; run 5 in out/run5/cp_model_run5_backup.py;
run 4 is kept in out/run4/cp_model_run4_backup.py, run 3 at
2a01453 in out/run3/cp_model_run3_backup.py, run 2 at 7329bcc in
out/run2_scripts/). Run 5 changes: «ruling in force» = ruling bit (index
2: a ruling that differs from the declared value) AND ruled_hist (index
3: formalized by an arrival at cp_ruled that no revert undid and no later
approval cleared, `answer.rulings.ruling_in_force`); entering a
clears_rulings status drops both bits; nothing_ruled_in_axis refuses
only while some group holds a ruling in force (no status name read);
every arrival of a group at a clears_rulings status needs the declared
content complete (the hook, menu and valve alike); an IES save on a group
with a stored ruling may leave the ruling equal to the declared value
(ruling bit falls, extra save outcome); the start+revert macro also lets
a complete moved group be approved inside the reverted phase (both bits
fall). Run 4 changes: the «No» door has
no review guard (only turn, closed axis, gate); cp_partial carries the
entry rule has_postponed_group and the edge cp_partial -> cp_approved
(from the seed); nothing_ruled_in_axis also reads the ruling history
(group bit «ruled_hist», index 3: the group reached cp_ruled and no
admin revert of the phase undid it, `answer.rulings.group_was_ruled`);
an IES save never clears a ruling (no `clear_ruling` save move any
more). Mirrors:
- flow.services.validate_transition / _apply_transition / _propagate_up /
  _propagate_down / assign_auto_status (now `Status.on_save`, applied to
  the object and to each ancestor independently, no propagation) /
  assign_status_tree
- flow.permissions.root_turn_errors / user_can_edit_flow_content /
  user_can_edit_rulings
- answer.flow_rules (6 entry rules; nothing_ruled_in_axis reads cp_ruled
  statuses and ruled_hist, not stored rulings), the
  GroupResponse / ObservableResponse / AxisValue hooks, GroupResponse.save
  (a status with `clears_rulings` empties the rulings)
- answer.services.init_value_errors / set_init_value (closed axis = any
  public axis status; run 4: no review-active refusal)
- answer.final_ruling.start_final_ruling and revert_final_ruling (the
  revert as a macro move, see `revert_moves`)
- flow.services.validate_admin_transition (valve; targets need an
  incoming edge)
Assumptions (the model's simplifications): answer gate open; cp submission
period open (variant flag send_closed); ruling caps (ruling_errors) always
satisfiable and a ruling move leaves the granted values complete (so
«Dictaminar» needs only the ruling bit; run 5: `ruling_errors` is the
whole completion gate on granted values); declared values within the
capture caps; a group's content completeness is one boolean the IES sets
on any save, and run 5 reads it for «Aprobar» too; rulings are one
boolean per group; «Parcialmente» is the «Sí»
branch: the stored value is the same abstract 'yes', and the move
`init=partial` from 'yes' is the yes<->partial switch (a content save of
the observable).
"""
import os
import sys
from itertools import product

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from catalog import (CAT, NEXT, VCS, A as LA, O as LO, G as LG, applies,
                     role, flag, on_save, is_public, review_started,
                     default_for, admin_targets)

LBL = {'A': LA, 'O': LO, 'G': LG}
APPROVED, RULED, NP = 'cp_approved', 'cp_ruled', 'cp_not_present'
PHASE, FILLING = 'cp_final_ruling', 'cp_filling'
CP = [n for n, s in CAT.items() if s['group'] == 'cp']
# Closed axis = public axis status (answer.flow_rules.axis_is_closed).
CLOSED_AXIS = {n for n in CP if is_public(n) and applies(n, LA)}
# Resolved = what the start of the final ruling leaves alone.
RESOLVED = {n for n in CP if is_public(n) or role(n) is None}
REVIEW_ACTIVE = {n for n in CP if review_started(n)}
VALIDATED = {'cp_completed', 'cp_adjusted'}
SEND = {'cp_sent', 'cp_resent'}
ADMIN_TARGETS = admin_targets('cp')
DEFAULT = {m: default_for(LBL[m]) for m in 'AOG'}


def axis_in_adjustment(st):
    """answer.flow_rules.axis_in_adjustment."""
    return role(st) == 'ies' and not is_public(st) and review_started(st)


class Tree:
    """spec: list of (n_capture_groups, has_nocap_group) per observable."""

    def __init__(self, spec, init_none=False, send_closed=False):
        self.M, self.parent, self.nocap = ['A'], [None], [False]
        self.children = {0: []}
        self.groups_of = {}
        for capture, has_nocap in spec:
            oi = len(self.M)
            self.M.append('O'); self.parent.append(0); self.nocap.append(False)
            self.children[0].append(oi); self.children[oi] = []
            caps = []
            for _ in range(capture):
                gi = len(self.M)
                self.M.append('G'); self.parent.append(oi)
                self.nocap.append(False)
                self.children[oi].append(gi); self.children[gi] = []
                caps.append(gi)
            if has_nocap:
                gi = len(self.M)
                self.M.append('G'); self.parent.append(oi)
                self.nocap.append(True)
                self.children[oi].append(gi); self.children[gi] = []
            self.groups_of[oi] = caps
        self.n = len(self.M)
        self.obs = [i for i in range(self.n) if self.M[i] == 'O']
        self.groups = [i for i in range(self.n) if self.M[i] == 'G']
        self.init_answers = ('yes', 'partial', 'no', None) if init_none \
            else ('yes', 'partial', 'no')
        self.send_closed = send_closed
        # tree order of final_ruling._tree: observable, then its groups
        self.tree_order = []
        for oi in self.obs:
            self.tree_order.append(oi)
            self.tree_order.extend(self.children[oi])

    # ---- state helpers -------------------------------------------------
    def initial(self):
        s = []
        for i in range(self.n):
            if self.M[i] == 'A':
                s.append(['cp_pre_start'])
            elif self.M[i] == 'O':
                s.append(['cp_pre_start', None])
            elif self.nocap[i]:
                s.append([APPROVED, True, False, False])
            else:
                s.append(['cp_pre_start', False, False, False])
        return self.freeze(s)

    def freeze(self, s):
        """Canonical tuple: capture groups of one observable are
        interchangeable, so they are sorted."""
        out = [tuple(x) for x in s]
        for oi, caps in self.groups_of.items():
            vals = sorted((out[g] for g in caps), key=repr)
            for g, v in zip(caps, vals):
                out[g] = v
        return tuple(out)

    @staticmethod
    def thaw(t):
        return [list(x) for x in t]

    # ---- engine ---------------------------------------------------------
    def set_status(self, s, i, t):
        s[i][0] = t
        if self.M[i] == 'G' and flag(t, 'clear'):
            # GroupResponse.save clears the rulings; the approval also ends
            # the formalization (ruling_formalized reads arrivals after it)
            s[i][2] = False
            s[i][3] = False
        if self.M[i] == 'G' and t == RULED:
            s[i][3] = True           # an arrival event at cp_ruled

    def prop_up(self, s, i, t):
        if not applies(t, LBL[self.M[i]]):
            return
        if s[i][0] == t:
            return
        self.set_status(s, i, t)
        if flag(t, 'up') and self.parent[i] is not None:
            self.prop_up(s, self.parent[i], t)

    def prop_down(self, s, i, t):
        for c in self.children[i]:
            if not applies(t, LBL[self.M[c]]):
                continue
            if s[c][0] == t:
                continue
            self.set_status(s, c, t)
            self.prop_down(s, c, t)

    def apply(self, s, i, t):
        self.set_status(s, i, t)
        if flag(t, 'up') and self.parent[i] is not None:
            self.prop_up(s, self.parent[i], t)
        if flag(t, 'down'):
            self.prop_down(s, i, t)

    def apply_on_save(self, s, i):
        """flow.services._apply_on_save."""
        t = on_save(s[i][0])
        if t is None or not applies(t, LBL[self.M[i]]):
            return
        self.set_status(s, i, t)

    def assign_auto(self, s, i):
        """flow.services.assign_auto_status: the object and every
        ancestor take their own `on_save`."""
        while i is not None:
            self.apply_on_save(s, i)
            i = self.parent[i]

    def force_tree(self, s, i, t):
        if applies(t, LBL[self.M[i]]) and s[i][0] != t:
            self.set_status(s, i, t)
        for c in self.children[i]:
            self.force_tree(s, c, t)

    def axis_has_rulings(self, s):
        """Run 2 rule (axis_without_rulings): ruled statuses or a stored
        ruling on any group."""
        return (s[0][0] == RULED
                or any(s[o][0] == RULED for o in self.obs)
                or any(s[g][0] == RULED or s[g][2] for g in self.groups))

    def anything_ruled(self, s):
        """Run 5 rule (nothing_ruled_in_axis): some group holds a ruling in
        force (ruling bit and ruled_hist)."""
        return any(s[g][2] and s[g][3] for g in self.groups)

    def in_force(self, s, g):
        return bool(s[g][2] and s[g][3])

    def entry_errors(self, s, i, t):
        errs = []
        cur = s[i][0]
        axis = s[0][0]
        for r in CAT[t]['entry']:
            if r == 'readjust_closed_axis':
                if self.M[i] != 'G':
                    errs.append('entry:readjust_group_only')
                elif axis not in CLOSED_AXIS:
                    errs.append('entry:readjust_axis_open')
            elif r == 'reopen_approved_group':
                if cur == APPROVED:
                    if self.M[i] != 'G':
                        errs.append('entry:reopen_group_only')
                    elif not axis_in_adjustment(axis):
                        errs.append('entry:reopen_axis_closed')
            elif r == 'axis_without_rulings':
                if self.axis_has_rulings(s):
                    errs.append('entry:axis_has_rulings')
            elif r == 'nothing_ruled_in_axis':
                if self.anything_ruled(s):
                    errs.append('entry:axis_has_ruled')
            elif r == 'group_ruling_ready':
                if self.M[i] == 'G' and not s[i][2]:
                    errs.append('entry:no_ruling')
            elif r == 'has_postponed_group':
                if self.M[i] != 'G' and not any(
                        s[c][0] == 'cp_postponed'
                        for c in self.children[i] if not self.nocap[c]):
                    errs.append('entry:no_postponed_group')
            elif r == 'has_ruled_child':
                if self.M[i] != 'G' and not any(
                        s[c][0] == RULED for c in self.children[i]):
                    errs.append('entry:no_ruled_child')
            else:
                raise ValueError(r)
        return errs

    def hook_errors(self, s, i, t, user):
        errs = []
        m = self.M[i]
        if m == 'A':
            if t in SEND and self.send_closed and user == 'ies':
                errs.append('hook:send_closed')
        elif m == 'O':
            if t in VALIDATED and s[i][1] is None:
                errs.append('hook:init_missing')
        else:
            if s[i][0] == APPROVED and self.nocap[i]:
                return ['hook:nocap']
            if (t in VALIDATED or flag(t, 'clear')) and not s[i][1]:
                errs.append('hook:incomplete')
        return errs

    def child_errors(self, s, i, t):
        rule = VCS[t]
        if rule and self.children[i]:
            bad = [s[c][0] for c in self.children[i] if s[c][0] not in rule]
            if bad:
                return ['child_rule']
        return []

    def validate(self, s, user, i, t, skip_child=False):
        cur = s[i][0]
        if t not in NEXT[cur]:
            return ['graph']
        errs = []
        if not applies(t, LBL[self.M[i]]):
            errs.append('applies')
        r = role(cur)
        if r and r != user:
            errs.append('own_role')
        if i != 0:
            rr = role(s[0][0])
            if not (rr is not None and rr == user):
                errs.append('root_turn')
        if not skip_child:
            errs += self.child_errors(s, i, t)
        errs += self.entry_errors(s, i, t)
        errs += self.hook_errors(s, i, t, user)
        return errs

    def can_edit_content(self, s, gi):
        st = s[gi][0]
        return (flag(st, 'edit') and role(s[0][0]) == 'ies'
                and not self.nocap[gi])

    def can_edit_rulings(self, s, gi):
        return flag(s[gi][0], 'rule') and role(s[0][0]) == 'reviewer'

    def init_errors(self, s, oi, answer):
        """answer.services.init_value_errors (gate open)."""
        axis = s[0][0]
        if role(axis) != 'ies':
            return ['init:not_ies_turn']
        if is_public(axis):
            return ['init:closed_axis']
        return []

    def init_effect(self, s, oi, answer):
        """answer.services.set_init_value on a thawed state (no checks).
        'partial' is stored as the abstract 'yes'."""
        prev = s[oi][1]
        stored = 'yes' if answer == 'partial' else answer
        if answer == prev or (answer == 'yes' and prev == 'yes'):
            return
        s[oi][1] = stored
        if answer == 'no':
            self.force_tree(s, oi, NP)
            self.assign_auto(s, 0)
        else:
            if prev == 'no':
                self.force_tree(s, oi, FILLING)
                for g in self.children[oi]:
                    if self.nocap[g] and s[g][0] != APPROVED:
                        self.force_tree(s, g, APPROVED)
            self.assign_auto(s, oi)

    # ---- moves ----------------------------------------------------------
    def moves(self, t_state, admin=True):
        """Yields (actor, kind, label, new_state_tuple)."""
        s0 = t_state
        out = []
        # menu transitions
        for i in range(self.n):
            cur = s0[i][0]
            for t in NEXT[cur]:
                for user in ('ies', 'reviewer'):
                    s = self.thaw(s0)
                    if self.validate(s, user, i, t):
                        continue
                    self.apply(s, i, t)
                    out.append((user, 'menu',
                                f'{self.name(i)}:{cur}->{t}',
                                self.freeze(s)))
        # IES content saves
        for gi in self.groups:
            if not self.can_edit_content(s0, gi):
                continue
            # run 5: with a stored ruling, the new declared value may equal
            # it, and a ruling equal to the declared value does not count
            equal = (False, True) if s0[gi][2] else (False,)
            for complete in (True, False):
                for now_equal in equal:
                    s = self.thaw(s0)
                    s[gi][1] = complete
                    if now_equal:
                        s[gi][2] = False
                    self.assign_auto(s, gi)
                    tag = ',ruling_now_equal' if now_equal else ''
                    out.append(('ies', 'save',
                                f'{self.name(gi)}:save(complete={complete}'
                                f'{tag})'
                                f'(from {s0[gi][0].replace("cp_", "")})',
                                self.freeze(s)))
        # IES initial answer
        for oi in self.obs:
            for ans in self.init_answers:
                s = self.thaw(s0)
                if self.init_errors(s, oi, ans):
                    continue
                if ans == 'partial' and s0[oi][1] != 'yes':
                    continue      # same as 'yes' from any other value
                self.init_effect(s, oi, ans)
                # A move into or out of «No» that rewrites statuses the
                # review already touched is a «reset» (my label): legal, but
                # it erases the observable's review history. The yes/partial
                # switch only applies `on_save`, like a group save.
                reset = (ans == 'no' or s0[oi][1] == 'no') and any(
                    s0[i][0] != s[i][0] and review_started(s0[i][0])
                    and not self.nocap[i]
                    for i in [oi] + self.children[oi])
                out.append(('ies', 'init_reset' if reset else 'init',
                            f'{self.name(oi)}:init={ans}'
                            f'(from {s0[oi][0].replace("cp_", "")})',
                            self.freeze(s)))
        # reviewer rulings
        for gi in self.groups:
            if self.nocap[gi] or not self.can_edit_rulings(s0, gi):
                continue
            for val in (True, False):
                if s0[gi][2] == val:
                    continue
                s = self.thaw(s0)
                s[gi][2] = val
                out.append(('reviewer', 'rule',
                            f'{self.name(gi)}:ruling={val}', self.freeze(s)))
        # final ruling start (reviewer, domain door)
        if s0[0][0] != PHASE:
            out.append(('reviewer', 'final_start',
                        f'A:start_final_ruling(from {s0[0][0]})',
                        self.final_start(s0)))
        if admin:
            out += self.admin_moves(s0)
            out += self.revert_moves(s0)
        return out

    def final_start(self, s0):
        s = self.thaw(s0)
        self.set_status(s, 0, PHASE)
        for i in self.tree_order:
            if s[i][0] not in RESOLVED:
                self.set_status(s, i, PHASE)
        return self.freeze(s)

    def moved_by_start(self, s0):
        return [i for i in self.tree_order if s0[i][0] not in RESOLVED]

    def revert_allowed(self, s0):
        """Run 6 (Ricardo, option 1): the revert exists only when no group
        held a ruling in force when the phase started from s0. The engine
        reads it as «formalized just before the start event»
        (`answer.final_ruling.revert_rule_errors`), i.e. ruled_hist alone;
        hunts3 HR checks that no reachable start state has ruled_hist
        without the ruling bit, where the two readings would differ."""
        return not any(s0[g][3] for g in self.groups)

    def revert_moves(self, s0):
        """Macro move (my label «start+revert»): the reviewer starts the
        final ruling from s0, writes rulings / approves / rules inside the
        phase, and an admin reverts it. revert_final_ruling puts every
        moved object back to its status in s0 and keeps the rulings
        (adr-0031); the objects the start left alone cannot move inside
        the phase (approved/ruled have role ies, not_present is terminal).
        So the outcome is s0 with any ruling bits on the capture groups
        the start moved: rule toggles freely in the phase, ruling keeps
        True and its arrival is undone (ruled_hist as in s0). Run 5: a
        complete moved group may also be approved inside the phase, which
        clears its rulings and ends its formalization (both bits False,
        tag «A»); the revert puts its status back."""
        if s0[0][0] == PHASE or not self.revert_allowed(s0):
            return []
        moved = [g for g in self.moved_by_start(s0)
                 if self.M[g] == 'G' and not self.nocap[g]]
        options = []
        for g in moved:
            opts = [('-', False, s0[g][3]), ('R', True, s0[g][3])]
            if s0[g][1]:
                opts.append(('A', False, False))
            options.append(opts)
        out = []
        seen = set()
        for picks in product(*options):
            s = self.thaw(s0)
            for g, (_, ruling, hist) in zip(moved, picks):
                s[g][2] = ruling
                s[g][3] = hist
            ns = self.freeze(s)
            if ns == s0 or ns in seen:
                continue
            seen.add(ns)
            tag = ''.join(p[0] for p in picks)
            out.append(('admin', 'revert',
                        f'A:start+revert(from {s0[0][0]};rulings={tag})',
                        ns))
        return out

    def admin_moves(self, s0):
        out = []
        if role(s0[0][0]) == 'reviewer':
            for i in range(1, self.n):
                cur = s0[i][0]
                for t in sorted(ADMIN_TARGETS):
                    if t == cur or t in NEXT[cur]:
                        continue
                    s = self.thaw(s0)
                    if not applies(t, LBL[self.M[i]]):
                        continue
                    if self.child_errors(s, i, t):
                        continue
                    if self.hook_errors(s, i, t, 'reviewer'):
                        continue
                    self.apply(s, i, t)
                    out.append(('admin', 'valve',
                                f'{self.name(i)}:{cur}=>{t}',
                                self.freeze(s)))
        return out

    def name(self, i):
        if i == 0:
            return 'A'
        if self.M[i] == 'O':
            return f'O{self.obs.index(i) + 1}'
        oi = self.parent[i]
        k = self.children[oi].index(i)
        tag = 'p' if self.nocap[i] else 'abcdefgh'[k]
        return f'G{self.obs.index(oi) + 1}{tag}'

    def show(self, t_state):
        parts = []
        for i in range(self.n):
            x = t_state[i]
            st = x[0].replace('cp_', '')
            if self.M[i] == 'O':
                parts.append(f'{self.name(i)}={st}[{x[1]}]')
            elif self.M[i] == 'G' and not self.nocap[i]:
                extra = (('c' if x[1] else '') + ('R' if x[2] else '')
                         + ('H' if len(x) > 3 and x[3] else ''))
                parts.append(f'{self.name(i)}={st}'
                             + (f'[{extra}]' if extra else ''))
            else:
                parts.append(f'{self.name(i)}={st}')
        return ' '.join(parts)
