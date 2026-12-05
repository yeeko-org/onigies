"""Re-run the regular-world trap search with seed variants, to attribute
each trap class to a seed piece. Run:
api/venv/bin/python -I api/.claude/seed-audit/variant_check.py VARIANT
VARIANT: no_reopen (drop cp_approved -> cp_in_adjustment)
         adj_in_postponed (cp_adjusted accepted in the cp_postponed rule)
         postponed_in_adjusted (cp_postponed/cp_partial accepted in the
                                cp_adjusted rule)
         no_readjust_in_nc (cp_voluntary_readjust out of cp_need_changes)
"""
import sys
sys.path.insert(0, '/home/rick/dev/unam/onigies/api/.claude/seed-audit')
import catalog
v = sys.argv[1]
if v == 'no_reopen':
    catalog.NEXT['cp_approved'] = ['cp_voluntary_readjust']
elif v == 'adj_in_postponed':
    catalog.VCS['cp_postponed'] = catalog.VCS['cp_postponed'] + ['cp_adjusted']
elif v == 'postponed_in_adjusted':
    catalog.VCS['cp_adjusted'] = catalog.VCS['cp_adjusted'] + [
        'cp_postponed', 'cp_partial']
elif v == 'ruled_edges':
    # regular entries into cp_ruled for O and A (has_ruled_child gates them)
    for src_ in ('cp_adjusted', 'cp_completed', 'cp_in_review'):
        catalog.NEXT[src_] = catalog.NEXT[src_] + ['cp_ruled']
elif v == 'readjust_in_resent':
    catalog.VCS['cp_resent'] = catalog.VCS['cp_resent'] + [
        'cp_voluntary_readjust']
elif v == 'no_readjust_in_nc':
    catalog.VCS['cp_need_changes'] = [
        x for x in catalog.VCS['cp_need_changes']
        if x != 'cp_voluntary_readjust']
from cp_model import Tree, CLOSED_AXIS
from explore import REGULAR, STRICT, explore, backward_good, traps
spec_arg = sys.argv[2] if len(sys.argv) > 2 else '2p,1'
world = sys.argv[3] if len(sys.argv) > 3 else 'regular'
spec = [(int(x.rstrip('p')), x.endswith('p')) for x in spec_arg.split(',')]
tree = Tree(spec)
res = explore(tree, set(REGULAR) | ({'final_start'} if world == 'final'
                                     else set()))
goal = [i for i, s in enumerate(res['states']) if s[0][0] in CLOSED_AXIS
        and all(x[0] in CLOSED_AXIS | {'cp_not_present'} for x in s[1:])]
for name, kinds in (('REGULAR', REGULAR), ('STRICT', STRICT)):
    good = backward_good(res, goal, kinds)
    found = traps(res, good, kinds)
    print(f'{v} {name}: states={len(res["states"])} '
          f'not closable={len(good) - sum(good)} traps={len(found)}')
    for key, (a, b) in sorted(found.items(),
                              key=lambda kv: res['dist'][kv[1][0]]):
        print(f'   {key} [{res["dist"][a]}]  after: '
              f'{tree.show(res["states"][b])}')
