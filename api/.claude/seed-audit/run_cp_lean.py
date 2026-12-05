"""Part 2 (run 2) for the large cp worlds with the lean explorer: same
output as run_cp.py (sizes, closability by regular / strict / with the
final ruling, child-rule invariant, trap-entering moves with shortest
paths, no-strict-move states) plus a family census of the non-closable
states (families.py).
Run: api/venv/bin/python -I api/.claude/seed-audit/run_cp_lean.py SPEC
     --world=regular|final|revert [--paths] [--show=N]
"""
import sys
import time
from collections import Counter

sys.path.insert(0, '/home/rick/dev/unam/onigies/api/.claude/seed-audit')
from cp_model import Tree, CLOSED_AXIS  # noqa: E402
from catalog import role, VCS  # noqa: E402
from explore_lean import (REGULAR, STRICT, explore, backward_good,  # noqa
                          path_to, traps, edges, n_edges, has_avail)
from families import census  # noqa: E402

args = sys.argv[1:]
spec_arg = next((a for a in args if not a.startswith('--')), '1p,1')
spec = [(int(x.rstrip('p')), x.endswith('p')) for x in spec_arg.split(',')]
world = next((a.split('=')[1] for a in args if a.startswith('--world=')),
             'regular')
show_n = int(next((a.split('=')[1] for a in args
                   if a.startswith('--show=')), '6'))
tree = Tree(spec, send_closed='--send-closed' in args)
KINDS = {'regular': set(REGULAR),
         'final': set(REGULAR) | {'final_start'},
         'revert': set(REGULAR) | {'final_start', 'revert'}}[world]


def frozen(s):
    rr = role(s[0][0])
    out = []
    for i in range(1, tree.n):
        r = role(s[i][0])
        if r is not None and r != rr:
            out.append(f'{tree.name(i)}={s[i][0].replace("cp_", "")}'
                       f'({r})')
    return out


def report(res, good, kinds, title):
    found = traps(res, good, kinds)
    print(f'\n=== {title}: {len(found)} distinct trap-entering moves ===')
    for key, (a, b) in sorted(found.items(),
                              key=lambda kv: (res['dist'][kv[1][0]],
                                              kv[0])):
        d = res['dist'][a]
        extra = ''
        if d >= 100000:
            extra = f'; uses {d // 100000} admin move(s)'
        elif d >= 1000:
            extra = f'; uses {d // 1000} final ruling(s)'
        print(f'\n-- {key}  [prefix cost {d}{extra}]')
        print('   before:', tree.show(res['states'][a]))
        print('   after: ', tree.show(res['states'][b]))
        print('   frozen after:', frozen(res['states'][b]))
        if '--paths' in args:
            for step in path_to(res, a):
                print('      ', step)


t0 = time.time()
res = explore(tree, KINDS)
n = len(res['states'])
goal = [i for i, s in enumerate(res['states'])
        if s[0][0] in CLOSED_AXIS
        and all(x[0] in CLOSED_AXIS | {'cp_not_present'} for x in s[1:])]
goal_set = set(goal)
incoherent = [i for i, s in enumerate(res['states'])
              if s[0][0] in CLOSED_AXIS and i not in goal_set]
print(f'axis closed with an unclosed descendant: {len(incoherent)}')
for i in sorted(incoherent, key=lambda i: res['dist'][i])[:3]:
    print('   ', tree.show(res['states'][i]))
    if '--paths' in args:
        for step in path_to(res, i):
            print('      ', step)
good = backward_good(res, goal, REGULAR)
strict = backward_good(res, goal, STRICT)
print(f'\n######## world={world} spec={spec_arg} states={n} '
      f'edges={n_edges(res)} ({time.time() - t0:.0f}s)')
print(f'axis closed: {len(goal)} states; cannot close by regular '
      f'moves: {n - sum(good)}; cannot close by strict moves: '
      f'{n - sum(strict)}')
good_f = None
if world != 'regular':
    good_f = backward_good(res, goal, set(REGULAR) | {'final_start'})
    print(f'cannot close even with the final ruling: {n - sum(good_f)}')
no_reg = [i for i in range(n)
          if not any(k in STRICT for k, _ in edges(res, i))]
print(f'no strict move at all: {len(no_reg)} (final ruling available in '
      f'{sum(1 for i in no_reg if has_avail(res, i, "reviewer", "final_start"))};'
      f' admin move available in '
      f'{sum(1 for i in no_reg if has_avail(res, i, "admin"))})')
viol = Counter()
vex = {}
for i, s in enumerate(res['states']):
    for p in range(tree.n):
        rule = VCS[s[p][0]]
        if not rule or not tree.children[p]:
            continue
        for c in tree.children[p]:
            if s[c][0] not in rule:
                k = (tree.M[p], s[p][0], s[c][0])
                viol[k] += 1
                if k not in vex or res['dist'][i] < res['dist'][vex[k]]:
                    vex[k] = i
print('\nchild-rule invariant broken after entry (parent level, parent '
      'status, child status: states):')
for k, v in sorted(viol.items()):
    print(f'   {k}: {v}  e.g. cost {res["dist"][vex[k]]}: '
          f'{tree.show(res["states"][vex[k]])}')
census(tree, res, good, 'REGULAR')
report(res, good, REGULAR, f'{world}: REGULAR traps')
report(res, strict, STRICT, f'{world}: STRICT traps (escape needs an '
       f'init reset, a final ruling or admin)')
by_axis = Counter(res['states'][i][0][0] for i in no_reg)
print('\nno-strict-move states by axis status:', dict(by_axis))
for i in sorted(no_reg, key=lambda i: res['dist'][i])[:show_n]:
    print('   ', res['dist'][i], tree.show(res['states'][i]),
          '| frozen:', frozen(res['states'][i]))
print(f'\nwall time {time.time() - t0:.0f}s')
