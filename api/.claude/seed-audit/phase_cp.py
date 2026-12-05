"""Part 5: the final ruling started from every reachable state.
For each reachable state (regular world + final ruling), apply the start
and check: what moves, what stays, and whether the phase can be closed
coherently with the reviewer's phase moves only (menu + rulings).
Run: api/venv/bin/python -I api/.claude/seed-audit/phase_cp.py SPEC"""
import sys
from collections import Counter, defaultdict, deque

sys.path.insert(0, '/home/rick/dev/unam/onigies/api/.claude/seed-audit')
from cp_model import Tree, CLOSED_AXIS
from explore import REGULAR, explore

spec_arg = sys.argv[1] if len(sys.argv) > 1 else '1p,1'
spec = [(int(x.rstrip('p')), x.endswith('p')) for x in spec_arg.split(',')]
tree = Tree(spec)
res = explore(tree, set(REGULAR) | {'final_start'})
moved = defaultdict(Counter)
stayed = defaultdict(Counter)
not_closable = []
cache = {}
for s in res['states']:
    if s[0][0] == 'cp_final_ruling':
        continue
    ns = [m for m in tree.moves(s, admin=False) if m[1] == 'final_start'][0][3]
    for i in range(1, tree.n):
        lvl = tree.M[i]
        if ns[i][0] == 'cp_final_ruling':
            moved[s[0][0]][(lvl, s[i][0])] += 1
        else:
            stayed[s[0][0]][(lvl, s[i][0])] += 1
    if ns in cache:
        ok = cache[ns]
    else:
        seen = {ns}
        q = deque([ns])
        ok = False
        while q:
            x = q.popleft()
            if x[0][0] in CLOSED_AXIS and all(
                    y[0] in CLOSED_AXIS | {'cp_not_present'} for y in x[1:]):
                ok = True
                break
            for actor, kind, label, y in tree.moves(x, admin=False):
                if actor != 'reviewer' or kind not in ('menu', 'rule'):
                    continue
                if y not in seen:
                    seen.add(y)
                    q.append(y)
        cache[ns] = ok
    if not ok:
        not_closable.append(s)
print(f'spec={spec_arg}: start applied from {len(res["states"])} states; '
      f'phase not closable by phase moves: {len(not_closable)}')
for a in sorted(moved, key=lambda x: x):
    mv = sorted({f'{l}:{st.replace("cp_", "")}' for (l, st) in moved[a]})
    sy = sorted({f'{l}:{st.replace("cp_", "")}' for (l, st) in stayed[a]})
    print(f'\nfrom axis {a}:\n   moved into the phase: {mv}\n   stayed: {sy}')
for s in not_closable[:5]:
    print('NOT CLOSABLE:', tree.show(s))
