"""Completeness check: every state from which the axis can no longer reach
a coherent close by STRICT moves must be explained by one of the four
classes (my labels):
  C1 = an observable in capture (filling/completed/partial/postponed) or
       a group in partial under an axis that is closed (approved/ruled) or
       in «Reajuste solicitado» — the «Sí» after «No» on a closed axis;
  C2 = a group or observable in «Reajuste solicitado» under an IES-side
       axis (the readjust strand);
  C3 = a group «Resuelto por dictamen» whose observable or axis is not in
       ruled / readjust / final ruling (the ruled sibling);
  C4 = an observable «En ajustes» with one group «Ajustes atendidos» and
       another «Pospuesta» or «En revisión preliminar».
Run: api/venv/bin/python -I api/.claude/seed-audit/classify.py SPEC WORLD"""
import sys
from collections import Counter
sys.path.insert(0, '/home/rick/dev/unam/onigies/api/.claude/seed-audit')
from cp_model import Tree, CLOSED_AXIS
from catalog import role
from explore import REGULAR, STRICT, explore, backward_good
spec_arg = sys.argv[1] if len(sys.argv) > 1 else '2p,1'
world = sys.argv[2] if len(sys.argv) > 2 else 'final'
spec = [(int(x.rstrip('p')), x.endswith('p')) for x in spec_arg.split(',')]
tree = Tree(spec)
res = explore(tree, set(REGULAR) | ({'final_start'} if world == 'final' else set()))
goal = [i for i, s in enumerate(res['states']) if s[0][0] in CLOSED_AXIS
        and all(x[0] in CLOSED_AXIS | {'cp_not_present'} for x in s[1:])]
good = backward_good(res, goal, STRICT)
CAPTURE = {'cp_pre_start', 'cp_filling', 'cp_completed', 'cp_partial',
           'cp_postponed', 'cp_partial_approved', 'cp_need_changes',
           'cp_in_adjustment', 'cp_adjusted'}
RULED_OK = {'cp_ruled', 'cp_voluntary_readjust', 'cp_final_ruling'}


def classes(s):
    out = set()
    a = s[0][0]
    if a in CLOSED_AXIS | {'cp_voluntary_readjust'}:
        if any(s[o][0] in CAPTURE for o in tree.obs) or any(
                s[g][0] == 'cp_partial' for g in tree.groups):
            out.add('C1')
    if role(a) == 'ies' and any(
            s[i][0] == 'cp_voluntary_readjust' for i in range(1, tree.n)):
        out.add('C2')
    for g in tree.groups:
        if s[g][0] == 'cp_ruled':
            o = tree.parent[g]
            if s[o][0] not in RULED_OK or a not in RULED_OK | CLOSED_AXIS:
                out.add('C3')
    # C3 already committed: a ruled descendant coexists with a returned
    # one (the readjust was answered with «Solicitar ajustes»).
    returned = {'cp_need_changes', 'cp_in_adjustment', 'cp_adjusted'}
    if any(s[i][0] == 'cp_ruled' for i in range(1, tree.n)) and any(
            s[i][0] in returned for i in range(1, tree.n)):
        out.add('C3')
    for o in tree.obs:
        if s[o][0] == 'cp_in_adjustment':
            kids = [s[g][0] for g in tree.children[o]]
            if 'cp_adjusted' in kids and (
                    'cp_postponed' in kids or 'cp_partial' in kids):
                out.add('C4')
    return out


bad = [i for i in range(len(res['states'])) if not good[i]]
tally = Counter()
unexplained = []
for i in bad:
    c = classes(res['states'][i])
    tally[tuple(sorted(c))] += 1
    if not c:
        unexplained.append(i)
print(f'{spec_arg} {world}: states {len(res["states"])}, not strictly '
      f'closable {len(bad)}')
for k, v in tally.most_common():
    print('   ', k or ('UNEXPLAINED',), v)
for i in sorted(unexplained, key=lambda i: res['dist'][i])[:15]:
    print('   UNEXPLAINED', res['dist'][i], tree.show(res['states'][i]))
