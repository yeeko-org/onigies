"""Print the cheapest path to the first state matching a shown string,
optionally under a seed variant. Usage: dbg_path.py VARIANT SPEC WORLD 'state'"""
import sys
sys.path.insert(0, '/home/rick/dev/unam/onigies/api/.claude/seed-audit')
import catalog
v, spec_arg, world, want = sys.argv[1:5]
if v == 'no_reopen':
    catalog.NEXT['cp_approved'] = ['cp_voluntary_readjust']
from cp_model import Tree
from explore import REGULAR, explore, path_to
spec = [(int(x.rstrip('p')), x.endswith('p')) for x in spec_arg.split(',')]
tree = Tree(spec)
kinds = set(REGULAR) | ({'final_start'} if world == 'final' else set())
res = explore(tree, kinds)
best = None
for i, s in enumerate(res['states']):
    if tree.show(s) == want and (best is None or res['dist'][i] < res['dist'][best]):
        best = i
print(res['dist'][best])
for st in path_to(res, best):
    print('   ', st)
