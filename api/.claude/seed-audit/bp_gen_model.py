"""Abstract models of the bp (package -> practices) and gen (package ->
groups) hierarchies under the real seed (run 2, HEAD 7329bcc). Mirrors
validate_transition, _apply_transition (propagation), root_turn_errors,
the entry rules (practice_complete; has_active_practice on bp_sent;
features_rated assumed satisfiable: the reviewer rates in her own turn),
the admin valve (targets need an incoming edge), and the content writes:
- bp (api/views/example): create needs the package editable in the IES
  turn; delete and edit need the practice editable in the IES turn; an
  edit applies the practice's `on_save` (bp_completed -> bp_draft,
  bp_adjusted -> bp_need_changes); the package has no `on_save`.
- gen (SurveySerializer.update -> _content_saved): every group whose
  content changed takes its `on_save` (gen_completed -> gen_draft,
  gen_adjusted -> gen_need_changes). Since run 3 (2a01453) the SERVER
  locks that PATCH by turn: the package must be in the IES turn and every
  changed group content_editable (gen_turn_errors + _content_saved), but
  it still has no period check (task-55); the UI (GeneralGroupList.
  canEdit) also needs the period open. `gen_save='ui'` (default) models
  the UI, 'server' the PATCH as the server accepts it, 'nolock' the run-2
  server (any PATCH). gen content completeness is one boolean per group
  set on save;
  gen_completed / gen_adjusted need it (completion_errors).
Assumption: periods open (variant flag `closed` = submission closed for
the IES: GoodPracticePackage/GeneralPackage hooks reject every IES
transition of the package; the UI also stops gen editing).
"""
import sys

sys.path.insert(0, '/home/rick/dev/unam/onigies/api/.claude/seed-audit')
from catalog import (CAT, NEXT, VCS, P as LP, GP as LGP,  # noqa: E402
                     GPK as LGPK, GEN as LGEN, applies, role, flag,
                     admin_targets, on_save)

GEN_VALIDATED = {'gen_completed', 'gen_adjusted'}


class Flat:
    def __init__(self, group, max_children=2, fixed_children=None,
                 closed=False, gen_save='ui'):
        self.group = group
        self.root_label = LP if group == 'bp' else LGPK
        self.child_label = LGP if group == 'bp' else LGEN
        self.max_children = max_children
        self.fixed = fixed_children   # gen: fixed number of groups
        self.closed = closed
        self.gen_save = gen_save
        self.targets = admin_targets(group)

    def initial(self):
        if self.group == 'bp':
            return ('bp_draft', ())
        return ('gen_draft', tuple(('gen_draft', False)
                                   for _ in range(self.fixed)))

    @staticmethod
    def freeze(root, kids):
        return (root, tuple(sorted(tuple(k) for k in kids)))

    def child_rule_ok(self, kids, t):
        rule = VCS[t]
        return not rule or all(k[0] in rule for k in kids)

    def validate(self, root, kids, user, idx, t):
        """idx None = the package."""
        cur = root if idx is None else kids[idx][0]
        if t not in NEXT[cur]:
            return ['graph']
        errs = []
        label = self.root_label if idx is None else self.child_label
        if not applies(t, label):
            errs.append('applies')
        r = role(cur)
        if r and r != user:
            errs.append('own_role')
        if idx is not None:
            rr = role(root)
            if not (rr is not None and rr == user):
                errs.append('root_turn')
        if idx is None and not self.child_rule_ok(kids, t):
            errs.append('child_rule')
        for rule in CAT[t]['entry']:
            if rule == 'practice_complete' and idx is not None \
                    and not kids[idx][1]:
                errs.append('entry:practice_incomplete')
            elif rule == 'has_active_practice' and idx is None \
                    and not any(k[0] != 'bp_discarded' for k in kids):
                errs.append('entry:no_active_practice')
        if (self.group == 'gen' and idx is not None
                and t in GEN_VALIDATED and not kids[idx][1]):
            errs.append('hook:gen_incomplete')
        if idx is None and self.closed and user == 'ies':
            errs.append('hook:period_closed')
        return errs

    def apply(self, root, kids, idx, t):
        kids = [list(k) for k in kids]
        if idx is None:
            root = t
            if flag(t, 'down'):
                for k in kids:
                    if applies(t, self.child_label) and k[0] != t:
                        k[0] = t
        else:
            kids[idx][0] = t
            if flag(t, 'up') and applies(t, self.root_label) and root != t:
                root = t
        return root, kids

    def save_child(self, kids, idx, complete):
        k2 = [list(x) for x in kids]
        k2[idx][1] = complete
        t = on_save(k2[idx][0])
        if t is not None and applies(t, self.child_label):
            k2[idx][0] = t
        return k2

    def moves(self, state, admin=True):
        root, kids = state
        kids = [list(k) for k in kids]
        out = []
        for idx in [None] + list(range(len(kids))):
            cur = root if idx is None else kids[idx][0]
            for t in NEXT[cur]:
                for user in ('ies', 'reviewer'):
                    if self.validate(root, kids, user, idx, t):
                        continue
                    r2, k2 = self.apply(root, kids, idx, t)
                    who = 'P' if idx is None else f'C{idx + 1}'
                    out.append((user, 'menu', f'{who}:{cur}->{t}',
                                self.freeze(r2, k2)))
        ies_turn = role(root) == 'ies'
        if self.group == 'bp':
            if ies_turn and flag(root, 'edit') \
                    and len(kids) < self.max_children:
                k2 = kids + [['bp_draft', False]]
                out.append(('ies', 'create', 'create practice',
                            self.freeze(root, k2)))
            for idx, k in enumerate(kids):
                if ies_turn and flag(k[0], 'edit'):
                    k2 = [list(x) for x in kids]
                    del k2[idx]
                    out.append(('ies', 'delete', f'C{idx + 1}:delete',
                                self.freeze(root, k2)))
                    for c in (True, False):
                        k2 = self.save_child(kids, idx, c)
                        out.append(('ies', 'edit',
                                    f'C{idx + 1}:edit(complete={c})'
                                    f'(from {k[0]})',
                                    self.freeze(root, k2)))
        else:
            for idx, k in enumerate(kids):
                editable = ies_turn and flag(k[0], 'edit')
                if self.gen_save == 'ui' and not (
                        editable and not self.closed):
                    continue
                if self.gen_save == 'server' and not editable:
                    continue
                for c in (True, False):
                    k2 = self.save_child(kids, idx, c)
                    out.append(('ies', 'save',
                                f'C{idx + 1}:save(complete={c})'
                                f'(from {k[0]})',
                                self.freeze(root, k2)))
        if admin and role(root) == 'reviewer':
            for idx, k in enumerate(kids):
                cur = k[0]
                for t in sorted(self.targets):
                    if t == cur or t in NEXT[cur]:
                        continue
                    if not applies(t, self.child_label):
                        continue
                    if (self.group == 'gen' and t in GEN_VALIDATED
                            and not k[1]):
                        continue      # GeneralGroupResponse hook
                    r2, k2 = self.apply(root, kids, idx, t)
                    out.append(('admin', 'valve', f'C{idx + 1}:{cur}=>{t}',
                                self.freeze(r2, k2)))
        return out

    def show(self, state):
        root, kids = state
        pre = f'{self.group}_'
        return (f'P={root.replace(pre, "")} ' + ' '.join(
            f'C={k[0].replace(pre, "")}{"[c]" if k[1] else ""}'
            for k in kids))
