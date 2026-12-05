"""Part 4 for cp: child-rule matrix with the actor's view. For each
parent level and target T with a child rule, each rejected child status
that is the ONLY blocker in some reachable state, marked:
  movable = the actor in turn (role of the parent's status) can move that
            child by menu in at least one such state;
  frozen  = never (the child's own role is the other side).
Run: api/venv/bin/python -I api/.claude/seed-audit/matrix_cp.py SPEC WORLD"""
import sys
from collections import defaultdict
sys.path.insert(0, '/home/rick/dev/unam/onigies/api/.claude/seed-audit')
from cp_model import Tree
from catalog import NEXT, VCS, applies, role
from cp_model import LBL as MODEL
from explore import REGULAR, explore
spec_arg = sys.argv[1] if len(sys.argv) > 1 else '1p,1'
world = sys.argv[2] if len(sys.argv) > 2 else 'final'
spec = [(int(x.rstrip('p')), x.endswith('p')) for x in spec_arg.split(',')]
tree = Tree(spec)
res = explore(tree, set(REGULAR) | ({'final_start'} if world == 'final' else set()))
info = defaultdict(lambda: [0, 0, set()])  # count, movable count, parent sources
for s in res['states']:
    st = tree.thaw(s)
    for i in range(tree.n):
        if not tree.children[i]:
            continue
        cur = st[i][0]
        r = role(cur)
        for t in NEXT[cur]:
            if not VCS[t] or not applies(t, MODEL[tree.M[i]]):
                continue
            if tree.validate(st, r, i, t, skip_child=True):
                continue
            for c in tree.children[i]:
                cs = st[c][0]
                if cs in VCS[t]:
                    continue
                k = (tree.M[i], t, cs)
                info[k][0] += 1
                info[k][2].add(cur)
                if any(not tree.validate(st, r, c, t2) for t2 in NEXT[cs]):
                    info[k][1] += 1
for (lvl, t, cs), (n, mv, srcs) in sorted(info.items()):
    print(f'{lvl} -> {t:22s} rejects child {cs:22s} in {n:6d} states '
          f'(parent from {sorted(x.replace("cp_", "") for x in srcs)}); '
          f'actor can move it in {mv}'
          f'{"   FROZEN" if mv == 0 else ""}')
