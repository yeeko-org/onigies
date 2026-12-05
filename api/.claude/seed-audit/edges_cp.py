"""Parts 3 and 4 for cp: per-edge sanity and the child-rule matrix over
the reachable joint states. Run:
api/venv/bin/python -I api/.claude/seed-audit/edges_cp.py SPEC WORLD
"""
import sys
from collections import Counter, defaultdict

sys.path.insert(0, '/home/rick/dev/unam/onigies/api/.claude/seed-audit')
from cp_model import Tree
from catalog import CAT, NEXT, VCS, applies, role, CHILD_MODEL
from explore import REGULAR, explore

spec_arg = sys.argv[1] if len(sys.argv) > 1 else '1p,1'
world = sys.argv[2] if len(sys.argv) > 2 else 'final'
spec = [(int(x.rstrip('p')), x.endswith('p')) for x in spec_arg.split(',')]
tree = Tree(spec)
kinds = set(REGULAR) | ({'final_start'} if world == 'final' else set())
res = explore(tree, kinds)
LBL = {'A': 'A', 'O': 'O', 'G': 'G'}
from cp_model import LBL as MODEL

offered = Counter()
accepted = Counter()
why = defaultdict(Counter)
src_seen = Counter()
roots = defaultdict(set)
# child-rule matrix: (level, target) -> child status -> count of states
# where everything else passes and that child status is the only blocker
blockers = defaultdict(Counter)
for s in res['states']:
    st = tree.thaw(s)
    for i in range(tree.n):
        m = tree.M[i]
        cur = st[i][0]
        src_seen[(cur, m)] += 1
        for t in NEXT[cur]:
            if not applies(t, MODEL[m]):
                continue
            r = role(cur)
            key = (cur, t, m)
            offered[key] += 1
            errs = tree.validate(st, r, i, t)
            if not errs:
                accepted[key] += 1
                roots[key].add(st[0][0].replace('cp_', ''))
            else:
                why[key][tuple(sorted(set(errs)))] += 1
            if VCS[t] and tree.children[i]:
                others = tree.validate(st, r, i, t, skip_child=True)
                if not others:
                    for c in tree.children[i]:
                        if st[c][0] not in VCS[t]:
                            blockers[(m, t)][st[c][0]] += 1

print(f'spec={spec_arg} world={world} states={len(res["states"])}')
print('\n## Per-edge (src -> tgt @ level): offered = object in src with the '
      'role of src (the menu lists it); accepted = server accepts')
for key in sorted(offered, key=lambda k: (CAT[k[0]]['order'],
                                         CAT[k[1]]['order'], k[2])):
    a = accepted[key]
    r_ = role(key[0])
    mark = '' if a else '   <== NEVER ACCEPTED'
    top = ', '.join(f'{"+".join(k)}:{v}' for k, v in why[key].most_common(3))
    print(f'{key[0]} -> {key[1]} @{key[2]} [{r_ or "-"}]: offered '
          f'{offered[key]}, accepted {a}{mark} in axis {sorted(roots[key])}'
          f' | rejections: {top}')
print('\n## Edges defined in the seed that never fire at any level')
for src, tgts in NEXT.items():
    if CAT[src]['group'] != 'cp':
        continue
    for t in tgts:
        if not any(accepted[(src, t, m)] for m in 'AOG'):
            print(f'   {src} -> {t}')
print('\n## Status x level never reached')
for n, s in CAT.items():
    if s['group'] != 'cp':
        continue
    for m in 'AOG':
        if applies(n, MODEL[m]) and not src_seen[(n, m)]:
            print(f'   {n} @{m}')
print('\n## Child-rule matrix: for a parent at level L entering T, child '
      'statuses that are the ONLY blocker in some reachable state')
for (m, t), cnt in sorted(blockers.items()):
    rule = VCS[t]
    print(f'{m} -> {t}: accepted children {rule}')
    for c, v in cnt.most_common():
        print(f'      rejected child {c}: {v} states')
