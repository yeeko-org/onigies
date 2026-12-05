"""Shortest regular escape (to a coherent close) from a given state.
Usage: dbg_escape.py SPEC 'statuses as python list literal'"""
import ast
import sys
from collections import deque
sys.path.insert(0, '/home/rick/dev/unam/onigies/api/.claude/seed-audit')
from cp_model import Tree, CLOSED_AXIS
from explore import REGULAR, STRICT
spec = [(int(x.rstrip('p')), x.endswith('p')) for x in sys.argv[1].split(',')]
tree = Tree(spec)
s0 = tree.freeze(ast.literal_eval(sys.argv[2]))
kinds = STRICT if '--strict' in sys.argv else REGULAR
print(tree.show(s0))
prev = {s0: None}
q = deque([s0])
while q:
    x = q.popleft()
    if x[0][0] in CLOSED_AXIS and all(y[0] in CLOSED_AXIS | {'cp_not_present'} for y in x[1:]):
        path = []
        while prev[x]:
            x, lab = prev[x]
            path.append(lab)
        print('escape in', len(path), 'steps:')
        for p in reversed(path):
            print('   ', p)
        break
    for actor, kind, label, ns in tree.moves(x, admin=False):
        if kind in kinds and ns not in prev:
            prev[ns] = (x, f'{actor}:{label}')
            q.append(ns)
else:
    print('NO ESCAPE with', 'STRICT' if kinds is STRICT else 'REGULAR', '; explored', len(prev))
