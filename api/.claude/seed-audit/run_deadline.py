"""bp and gen: the submission period closes in the middle of the flow.
For each state reachable with the period open, can the package still
reach its close once the period is closed? (IES transitions of the package
are rejected by the package hook; the rest unchanged.)
Run: api/venv/bin/python -I api/.claude/seed-audit/run_deadline.py"""
import sys
from collections import Counter, deque

sys.path.insert(0, '/home/rick/dev/unam/onigies/api/.claude/seed-audit')
from bp_gen_model import Flat
from explore import REGULAR, explore

for group, kw, goal_set in (('bp', dict(max_children=2),
                             {'bp_finished', 'bp_discarded'}),
                            ('gen', dict(fixed_children=2),
                             {'gen_finished'})):
    open_m = Flat(group, **kw)
    closed_m = Flat(group, closed=True, **kw)
    res = explore(open_m, REGULAR)
    stuck = Counter()
    example = {}
    for s in res['states']:
        if s[0] in goal_set:
            continue
        seen = {s}
        q = deque([s])
        ok = False
        while q and not ok:
            x = q.popleft()
            if x[0] in goal_set:
                ok = True
                break
            for actor, kind, label, ns in closed_m.moves(x, admin=False):
                if ns not in seen:
                    seen.add(ns)
                    q.append(ns)
        if not ok:
            stuck[s[0]] += 1
            example.setdefault(s[0], open_m.show(s))
    print(group, 'states where closing the period leaves the package '
          'unable to close, by package status:', dict(stuck))
    for k, v in example.items():
        print('   e.g.', v)
