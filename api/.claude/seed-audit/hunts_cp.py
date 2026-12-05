"""Part 4 of run 2: targeted hunts over one explored cp world (lean
explorer). Labels are mine.
  H1 «dictamen sin salida»: states with a node in cp_ruled; how many are
     closable by regular moves, by axis status.
  H4 «reajuste sobre dictamen»: states with the axis in «Reajuste
     solicitado» and something ruled; closable? and the shortest regular
     close from the cheapest one where the readjusted group was approved.
  H7 «espera cruzada»: non-goal states where the role holding the axis
     turn has no regular move at all, by axis status and role.
  N1 / N2: shortest reproducing path to the cheapest non-closable state
     of each new family.
Run: api/venv/bin/python -I api/.claude/seed-audit/hunts_cp.py SPEC WORLD
"""
import sys
from collections import Counter, deque

sys.path.insert(0, '/home/rick/dev/unam/onigies/api/.claude/seed-audit')
from cp_model import Tree, CLOSED_AXIS  # noqa: E402
from catalog import role  # noqa: E402
from explore_lean import (REGULAR, explore, backward_good, path_to,  # noqa
                          edges)
from families import classes  # noqa: E402

spec_arg = sys.argv[1] if len(sys.argv) > 1 else '2p,1'
world = sys.argv[2] if len(sys.argv) > 2 else 'final'
spec = [(int(x.rstrip('p')), x.endswith('p')) for x in spec_arg.split(',')]
tree = Tree(spec)
kinds = {'regular': set(REGULAR),
         'final': set(REGULAR) | {'final_start'},
         'revert': set(REGULAR) | {'final_start', 'revert'}}[world]
res = explore(tree, kinds)
S = res['states']
goal = [i for i, s in enumerate(S) if s[0][0] in CLOSED_AXIS
        and all(x[0] in CLOSED_AXIS | {'cp_not_present'} for x in s[1:])]
goal_set = set(goal)
good = backward_good(res, goal, REGULAR)
print(f'spec={spec_arg} world={world} states={len(S)} goal={len(goal)} '
      f'not closable={len(S) - sum(good)}')


def escape(s0, kinds_=REGULAR):
    """Shortest move list from s0 to a coherent close (BFS)."""
    prev = {s0: None}
    q = deque([s0])
    while q:
        x = q.popleft()
        if x[0][0] in CLOSED_AXIS and all(
                y[0] in CLOSED_AXIS | {'cp_not_present'} for y in x[1:]):
            out = []
            while prev[x]:
                x, lab = prev[x]
                out.append(lab)
            return list(reversed(out))
        for actor, kind, label, ns in tree.moves(x, admin=False):
            if kind in kinds_ and ns not in prev:
                prev[ns] = (x, f'{actor}:{label}')
                q.append(ns)
    return None


# H1
ruled = [i for i, s in enumerate(S)
         if any(x[0] == 'cp_ruled' for x in s)]
by = Counter((S[i][0][0], bool(good[i])) for i in ruled)
print(f'\nH1 states with something ruled: {len(ruled)}; not closable: '
      f'{sum(1 for i in ruled if not good[i])}')
for (a, g), v in sorted(by.items()):
    print(f'   axis {a:24s} closable={g}: {v}')

# H4
h4 = [i for i in ruled if S[i][0][0] == 'cp_voluntary_readjust']
print(f'\nH4 axis in readjust with something ruled: {len(h4)}; not '
      f'closable: {sum(1 for i in h4 if not good[i])}')
cand = [i for i in h4 if any(
    S[i][g][0] == 'cp_voluntary_readjust' and not S[i][g][2]
    for g in tree.groups)]
if cand:
    i = min(cand, key=lambda i: res['dist'][i])
    print('   cheapest with an approved group in readjust:', tree.show(S[i]))
    for st in path_to(res, i):
        print('      path:', st)
    for st in escape(S[i]) or ['NO REGULAR ESCAPE']:
        print('      close:', st)

# H7
h7 = Counter()
ex = {}
for i, s in enumerate(S):
    if i in goal_set:
        continue
    turn = role(s[0][0])
    moves = [k for k, _ in edges(res, i) if k in REGULAR]
    if not moves:
        key = (s[0][0], turn)
        h7[key] += 1
        if key not in ex or res['dist'][i] < res['dist'][ex[key]]:
            ex[key] = i
print(f'\nH7 non-goal states with no regular move for anybody: '
      f'{sum(h7.values())}')
for key, v in sorted(h7.items()):
    i = ex[key]
    print(f'   axis {key[0]} (turn {key[1]}): {v}  e.g. {tree.show(S[i])}'
          f'  | families {sorted(classes(tree, S[i]))}')

# N1 / N2 shortest paths
for fam in ('N1', 'N2', 'N2np'):
    bad = [i for i in range(len(S)) if not good[i]
           and fam in classes(tree, S[i])]
    print(f'\n{fam}: not closable {len(bad)}')
    if not bad:
        continue
    i = min(bad, key=lambda i: res['dist'][i])
    print('   cheapest:', tree.show(S[i]), 'cost', res['dist'][i])
    for st in path_to(res, i):
        print('      path:', st)
    mv = [f'{a}:{lab}' for a, k, lab, ns in tree.moves(S[i], admin=True)]
    print('   every move from there (incl. extraordinary):')
    for m in mv:
        print('      ', m)
