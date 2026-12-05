"""Run 2: what each candidate fix would do to the new families, measured
on the model (NOT a recommendation; the seed is untouched: variants patch
the in-memory catalog/model only). Lean explorer.
Variants (labels mine):
  none                 HEAD 7329bcc as is
  partial_on_save      cp_partial gets on_save = cp_filling (an observable
                       in preliminary review returns to capture when the
                       IES saves anything under it)
  vcs_filling          cp_filling accepted as a child by cp_need_changes
                       and cp_partial_approved
  deep_send            sending/resending the axis also requires the
                       children of observables in cp_partial to satisfy
                       the cp_partial child rule (engine change)
  revert_clears        the admin revert empties the rulings of the groups
                       it moves back
  rulings_by_status    axis_without_rulings looks only at cp_ruled
                       statuses, not at stored rulings
  reviewer_clears      the reviewer may empty a group's ruling while the
                       axis is on her side, outside the phase too
Run: api/venv/bin/python -I api/.claude/seed-audit/variant2.py VARIANT SPEC
     WORLD      (VARIANT may join several with '+')
"""
import sys

sys.path.insert(0, '/home/rick/dev/unam/onigies/api/.claude/seed-audit')
import catalog  # noqa: E402
import cp_model  # noqa: E402
from cp_model import Tree, CLOSED_AXIS  # noqa: E402
from explore_lean import (REGULAR, explore, backward_good,  # noqa: E402
                          traps)
from families import census  # noqa: E402

v_all, spec_arg, world = sys.argv[1:4]
spec = [(int(x.rstrip('p')), x.endswith('p')) for x in spec_arg.split(',')]

for v in v_all.split('+'):
  if v == 'partial_on_save':
      catalog.CAT['cp_partial']['on_save'] = 'cp_filling'
  elif v == 'vcs_filling':
      for t in ('cp_need_changes', 'cp_partial_approved'):
          catalog.VCS[t] = catalog.VCS[t] + ['cp_filling']
  elif v == 'deep_send':
      base = Tree.child_errors

      def child_errors(self, s, i, t):
          errs = base(self, s, i, t)
          if t in ('cp_sent', 'cp_resent') and i == 0:
              for o in self.obs:
                  if s[o][0] == 'cp_partial' and any(
                          s[g][0] not in catalog.VCS['cp_partial']
                          for g in self.children[o]):
                      errs = errs + ['deep_child_rule']
          return errs
      Tree.child_errors = child_errors
  elif v == 'revert_clears':
      Tree.revert_moves = lambda self, s0: []
  elif v == 'rulings_by_status':
      def axis_has_rulings(self, s):
          return (s[0][0] == 'cp_ruled'
                  or any(s[i][0] == 'cp_ruled' for i in range(1, self.n)))
      Tree.axis_has_rulings = axis_has_rulings
  elif v == 'reviewer_clears':
      base_moves = Tree.moves

      def moves(self, t_state, admin=True):
          out = base_moves(self, t_state, admin)
          if catalog.role(t_state[0][0]) == 'reviewer' \
                  and t_state[0][0] != 'cp_final_ruling':
              for g in self.groups:
                  if t_state[g][2]:
                      s = self.thaw(t_state)
                      s[g][2] = False
                      out.append(('reviewer', 'rule',
                                  f'{self.name(g)}:clear_ruling',
                                  self.freeze(s)))
          return out
      Tree.moves = moves
  elif v != 'none':
      raise SystemExit(f'unknown variant {v}')

tree = Tree(spec)
kinds = {'regular': set(REGULAR),
         'final': set(REGULAR) | {'final_start'},
         'revert': set(REGULAR) | {'final_start', 'revert'}}[world]
res = explore(tree, kinds)
S = res['states']
goal = [i for i, s in enumerate(S) if s[0][0] in CLOSED_AXIS
        and all(x[0] in CLOSED_AXIS | {'cp_not_present'} for x in s[1:])]
good = backward_good(res, goal, REGULAR)
found = traps(res, good, REGULAR)
print(f'variant={v_all} spec={spec_arg} world={world} states={len(S)} '
      f'not closable={len(S) - sum(good)} traps={len(found)}')
for key, (a, b) in sorted(found.items(), key=lambda kv: res['dist'][kv[1][0]]):
    print(f'   {key} [{res["dist"][a]}] after: {tree.show(S[b])}')
census(tree, res, good, 'REGULAR', show=4)
