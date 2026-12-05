"""Parts 3 and 4 for bp and gen. Run:
api/venv/bin/python -I api/.claude/seed-audit/edges_bp_gen.py"""
import sys
from collections import Counter, defaultdict

sys.path.insert(0, '/home/rick/dev/unam/onigies/api/.claude/seed-audit')
from bp_gen_model import Flat
from catalog import NEXT, VCS, CAT, applies, role
from explore import REGULAR, explore

for group, model in (('bp', Flat('bp', max_children=2)),
                     ('gen', Flat('gen', fixed_children=2))):
    res = explore(model, REGULAR)
    offered, accepted = Counter(), Counter()
    why = defaultdict(Counter)
    blockers = defaultdict(Counter)
    for s in res['states']:
        root, kids = s
        kids = [list(k) for k in kids]
        for idx in [None] + list(range(len(kids))):
            cur = root if idx is None else kids[idx][0]
            lvl = 'P' if idx is None else 'C'
            label = model.root_label if idx is None else model.child_label
            for t in NEXT[cur]:
                if not applies(t, label):
                    continue
                key = (cur, t, lvl)
                offered[key] += 1
                errs = model.validate(root, kids, role(cur), idx, t)
                if errs:
                    why[key][tuple(errs)] += 1
                else:
                    accepted[key] += 1
                if idx is None and VCS[t]:
                    others = [e for e in errs if e != 'child_rule']
                    if not others:
                        for k in kids:
                            if k[0] not in VCS[t]:
                                blockers[t][k[0]] += 1
    print(f'\n######## {group}: {len(res["states"])} states')
    for key in sorted(offered, key=lambda k: (CAT[k[0]]['order'],
                                             CAT[k[1]]['order'])):
        a = accepted[key]
        top = ', '.join(f'{"+".join(k)}:{v}'
                        for k, v in why[key].most_common(3))
        print(f'{key[0]} -> {key[1]} @{key[2]}: offered {offered[key]}, '
              f'accepted {a}{"   <== NEVER" if not a else ""} | {top}')
    print('child-rule matrix (package entering T: rejected child statuses '
          'that were the only blocker):')
    for t, c in blockers.items():
        print(f'   {t} accepts {VCS[t]}; rejected: {dict(c)}')
