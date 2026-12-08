"""Run 3 hunts (HEAD 2a01453) over one explored cp world, lean explorer;
updated for run 4 (2026-12-07: the «No» door without review guards, the
edge cp_partial -> cp_approved, has_postponed_group, ruled_hist) and run 5
(HF reads the ruling in force; HFH added) and run 6 (HR added; the revert
world now has the macro only where no group holds ruled_hist). Run 4
reads: HPA's «variant» is now the seed itself (both columns equal); HNO
«no refused» must be 0; F3 hits are ACCEPTED behaviour (decision of
2026-12-07), counted for information, not defects. New hunt HF.
Labels are mine:
  HP  «combinaciones preliminares»: every reachable combination of an
      observable in cp_partial / cp_partial_approved with the statuses of
      its groups, split by which side holds the axis; per combination the
      number of states, how many cannot reach a coherent close by regular
      moves, and in how many the role holding the turn has no regular
      move that changes the observable's status.
  HPA «preliminar todo aprobado»: an observable in cp_partial whose
      capture groups are all approved, axis on the reviewer side. Shortest
      regular close as is, and with the proposed edge cp_partial ->
      cp_approved (variant, in memory only); whether the close as is needs
      the axis to go back to the IES.
  HNO «No con solicitud pendiente»: the axis on the IES side and an
      observable in cp_partial (the «No» door refuses it). Does the IES
      always have a regular move that takes the observable out of
      cp_partial, and which kinds?
  H7  non-goal states where nobody has a regular move.
  F3  (only with --hist) the «No» door accepted on an observable whose
      own node or a capture group has «touched» = passed a review status
      at some point (hist_model.HistTree); shortest path.
  HR  (run 6) start states (axis outside the phase) where a group holds
      ruled_hist without the ruling bit: there the engine's revert refusal
      (formalized at the start) and «a ruling in force at the start» would
      differ. 0 = the same rule on every reachable state.
  HF  (run 4, redefined in run 5) «dictaminado en manos de la IES»: a
      capture group holding a ruling in force (ruling bit AND ruled_hist:
      a ruling that differs from the declared value, formalized by an
      arrival at cp_ruled no revert undid and no later approval cleared)
      sitting in an IES-role status that is not public, or the axis on
      the IES side and not closed while such a group exists (adr-0035 as
      amended on 2026-12-07: nothing returns to the IES while a ruling is
      in force; once the reviewer approved the group, both bits are
      gone and the return is fine). HFH counts, for information, the
      states where a group kept ruled_hist without a ruling (the run-4
      lock would have refused them) in the same IES-hands positions.
Run: api/venv/bin/python -I api/.claude/seed-audit/hunts3_cp.py SPEC WORLD
     [--hist]
"""
import sys
from collections import Counter, defaultdict, deque

sys.path.insert(0, '/home/rick/dev/unam/onigies/api/.claude/seed-audit')
import catalog  # noqa: E402
from catalog import role  # noqa: E402
from cp_model import Tree, CLOSED_AXIS  # noqa: E402
from explore_lean import (REGULAR, explore, backward_good,  # noqa: E402
                          path_to, edges)

args = sys.argv[1:]
spec_arg = args[0] if args else '2p,1'
world = args[1] if len(args) > 1 else 'final'
spec = [(int(x.rstrip('p')), x.endswith('p')) for x in spec_arg.split(',')]
HIST = '--hist' in args
if HIST:
    from hist_model import HistTree as Model
else:
    Model = Tree
tree = Model(spec)
kinds = {'regular': set(REGULAR),
         'final': set(REGULAR) | {'final_start'},
         'revert': set(REGULAR) | {'final_start', 'revert'}}[world]
res = explore(tree, kinds)
S = res['states']


def is_goal(s):
    return s[0][0] in CLOSED_AXIS and all(
        x[0] in CLOSED_AXIS | {'cp_not_present'} for x in s[1:])


goal = [i for i, s in enumerate(S) if is_goal(s)]
goal_set = set(goal)
good = backward_good(res, goal, REGULAR)
print(f'spec={spec_arg} world={world} hist={HIST} states={len(S)} '
      f'goal={len(goal)} not closable={len(S) - sum(good)}')


def short(st):
    return st.replace('cp_', '')


def bfs_close(model, s0, limit=200000):
    """Shortest regular move list from s0 to a coherent close."""
    prev = {s0: None}
    q = deque([s0])
    while q and len(prev) < limit:
        x = q.popleft()
        if is_goal(x):
            out = []
            while prev[x]:
                x, lab = prev[x]
                out.append(lab)
            return list(reversed(out))
        for actor, kind, label, ns in model.moves(x, admin=False):
            if kind in REGULAR and ns not in prev:
                prev[ns] = (x, f'{actor}:{label}')
                q.append(ns)
    return None


# ---- HP ------------------------------------------------------------------
combo = defaultdict(lambda: [0, 0, 0, None])
for i, s in enumerate(S):
    turn = role(s[0][0])
    side = 'IES side' if turn == 'ies' else (
        'reviewer side' if turn == 'reviewer' else 'closed')
    moves = None
    for o in tree.obs:
        if s[o][0] not in ('cp_partial', 'cp_partial_approved'):
            continue
        kids = tuple(sorted(
            ('pop:' if tree.nocap[g] else '') + short(s[g][0])
            for g in tree.children[o]))
        key = (short(s[o][0]), side, kids)
        c = combo[key]
        c[0] += 1
        if not good[i]:
            c[1] += 1
        if moves is None:
            moves = [(a, k, ns) for a, k, _, ns in tree.moves(s, admin=False)
                     if k in REGULAR]
        if not any(a == turn and ns[o][0] != s[o][0]
                   for a, k, ns in moves):
            c[2] += 1
            if c[3] is None or res['dist'][i] < res['dist'][c[3]]:
                c[3] = i
print('\nHP observable in cp_partial / cp_partial_approved: (observable, '
      'side holding the turn, its groups) -> states, not closable, states '
      'where the turn holder has no move that changes the observable')
for key in sorted(combo):
    n, bad, stuck, ex = combo[key]
    print(f'   {key[0]:17s} {key[1]:14s} {",".join(key[2]):55s} {n:7d} '
          f'{bad:6d} {stuck:7d}')
    if bad:
        print('      NOT CLOSABLE e.g.', tree.show(S[ex]) if ex is not None
              else '')

# ---- HPA -----------------------------------------------------------------
hpa = [i for i, s in enumerate(S) if role(s[0][0]) == 'reviewer'
       and s[0][0] != 'cp_final_ruling' and any(
           s[o][0] == 'cp_partial' and all(
               s[g][0] in ('cp_approved', 'cp_not_present')
               for g in tree.children[o])
           for o in tree.obs)]
print(f'\nHPA observable in cp_partial with every group approved, axis '
      f'with the reviewer (outside the phase): {len(hpa)} states; not '
      f'closable: {sum(1 for i in hpa if not good[i])}')
if hpa:
    variant = Model(spec)
    saved = list(catalog.NEXT['cp_partial'])
    if 'cp_approved' in saved:
        print('   (run 4: the seed already has cp_partial -> cp_approved; '
              'both columns are the seed)')
    lens = Counter()
    needs_ies = 0
    sample = sorted(hpa, key=lambda i: res['dist'][i])[:200]
    for i in sample:
        base = bfs_close(tree, S[i])
        catalog.NEXT['cp_partial'] = saved + ['cp_approved']
        with_edge = bfs_close(variant, S[i])
        catalog.NEXT['cp_partial'] = saved
        lens[(len(base) if base else None,
              len(with_edge) if with_edge else None)] += 1
        if base and any(step.startswith('ies:') for step in base):
            needs_ies += 1
    print(f'   on the {len(sample)} cheapest: (shortest close as is, '
          f'with cp_partial -> cp_approved) -> states: {dict(lens)}; the '
          f'close as is passes through the IES in {needs_ies}')
    i = sample[0]
    print('   e.g.', tree.show(S[i]))
    for st in path_to(res, i):
        print('      path:', st)
    for st in bfs_close(tree, S[i]) or ['NO REGULAR CLOSE']:
        print('      close as is:', st)
    catalog.NEXT['cp_partial'] = saved + ['cp_approved']
    for st in bfs_close(variant, S[i]) or ['NO REGULAR CLOSE']:
        print('      close with the edge:', st)
    catalog.NEXT['cp_partial'] = saved

# ---- HNO -----------------------------------------------------------------
hno = Counter()
hno_kinds = Counter()
hno_ex = None
hno_only_ex = None
for i, s in enumerate(S):
    if role(s[0][0]) != 'ies' or catalog.is_public(s[0][0]):
        continue
    for o in tree.obs:
        if s[o][0] != 'cp_partial':
            continue
        hno['states'] += 1
        if not tree.init_errors(tree.thaw(s), o, 'no') == []:
            hno['no refused'] += 1
        exits = [(k, lab) for a, k, lab, ns in tree.moves(s, admin=False)
                 if a == 'ies' and k in REGULAR and ns[o][0] != 'cp_partial']
        if exits:
            for k, lab in exits:
                hno_kinds[f'{k}:{lab.split(":")[1].split("(")[0]}'] += 1
            if all(k in ('init', 'init_reset') for k, _ in exits):
                hno['only exit = yes/partial switch'] += 1
                if hno_only_ex is None:
                    hno_only_ex = i
        else:
            hno['no IES exit'] += 1
            if hno_ex is None or res['dist'][i] < res['dist'][hno_ex]:
                hno_ex = i
print(f'\nHNO axis on the IES side with an observable in cp_partial: '
      f'{dict(hno)}')
print(f'   exit moves found (kind:what -> count): '
      f'{dict(hno_kinds.most_common(12))}')
if hno_only_ex is not None:
    print('   only the yes/partial switch, e.g.', tree.show(S[hno_only_ex]))
    for st in path_to(res, hno_only_ex):
        print('      path:', st)
if hno_ex is not None:
    print('   NO IES EXIT e.g.', tree.show(S[hno_ex]))
    for st in path_to(res, hno_ex):
        print('      path:', st)

# ---- H7 ------------------------------------------------------------------
h7 = Counter()
ex7 = {}
for i, s in enumerate(S):
    if i in goal_set:
        continue
    if not any(k in REGULAR for k, _ in edges(res, i)):
        key = (s[0][0], role(s[0][0]))
        h7[key] += 1
        if key not in ex7 or res['dist'][i] < res['dist'][ex7[key]]:
            ex7[key] = i
print(f'\nH7 non-goal states with no regular move for anybody: '
      f'{sum(h7.values())}')
for key, v in sorted(h7.items()):
    print(f'   axis {key[0]} (turn {key[1]}): {v}  e.g. '
          f'{tree.show(S[ex7[key]])}')

# ---- HF (run 4) ------------------------------------------------------------
def ies_hands(s, flagged):
    keys = [('group', short(s[g][0])) for g in flagged
            if role(s[g][0]) == 'ies' and not catalog.is_public(s[g][0])]
    if role(s[0][0]) == 'ies' and not catalog.is_public(s[0][0]):
        keys.append(('axis', short(s[0][0])))
    return set(keys)


hf, hfh = Counter(), Counter()
exf, exh = {}, {}
for i, s in enumerate(S):
    caps = [g for g in tree.groups if not tree.nocap[g]]
    for counter, ex, flagged in (
            (hf, exf, [g for g in caps if s[g][2] and s[g][3]]),
            (hfh, exh, [g for g in caps if s[g][3] and not s[g][2]])):
        if not flagged:
            continue
        for key in ies_hands(s, flagged):
            counter[key] += 1
            if key not in ex or res['dist'][i] < res['dist'][ex[key]]:
                ex[key] = i
print(f'\nHF a group with a ruling in force in IES hands (group in an '
      f'IES-role non-public status, or the axis open on the IES side): '
      f'{sum(hf.values())} hits')
for key, v in sorted(hf.items()):
    print(f'   {key}: {v}  e.g. {tree.show(S[exf[key]])}')
    for st in path_to(res, exf[key]):
        print('      path:', st)
print(f'\nHFH (information) ruled_hist without a ruling in IES hands: '
      f'{sum(hfh.values())} hits')
for key, v in sorted(hfh.items()):
    print(f'   {key}: {v}  e.g. {tree.show(S[exh[key]])}')

# ---- HR (run 6) ------------------------------------------------------------
# The engine refuses the revert when a group was formalized just before the
# start (ruled_hist); Ricardo's rule speaks of a ruling in force (ruled_hist
# AND the ruling bit). They differ only in a state outside the phase with
# ruled_hist and no ruling bit: count them (0 = same rule).
hr = [i for i, s in enumerate(S) if s[0][0] != 'cp_final_ruling'
      and any(s[g][3] and not s[g][2] for g in tree.groups)]
print(f'\nHR start states with ruled_hist but no ruling (engine rule vs '
      f'«ruling in force»): {len(hr)} states')
if hr:
    i = min(hr, key=lambda k: res['dist'][k])
    print('   e.g.', tree.show(S[i]))
    for st in path_to(res, i):
        print('      path:', st)

# ---- F3 (history) --------------------------------------------------------
if HIST:
    f3 = Counter()
    ex3 = {}
    for i, s in enumerate(S):
        st = tree.thaw(s)
        for o in tree.obs:
            if s[o][1] == 'no' or tree.init_errors(st, o, 'no'):
                continue
            caps = [g for g in tree.children[o] if not tree.nocap[g]]
            if s[o][-1] or any(s[g][-1] for g in caps):
                key = (short(s[o][0]), tuple(sorted(
                    short(s[g][0]) + ('*' if s[g][-1] else '')
                    for g in caps)), '*' if s[o][-1] else '.')
                f3[key] += 1
                if key not in ex3 or \
                        res['dist'][i] < res['dist'][ex3[key][0]]:
                    ex3[key] = (i, o)
    print(f'\nF3 «No» accepted on an observable whose node or a capture '
          f'group passed the review at some point (* = touched): '
          f'{sum(f3.values())} (state, observable) pairs')
    for key, v in sorted(f3.items(), key=lambda kv: -kv[1])[:25]:
        i, o = ex3[key]
        print(f'   observable {key[0]}{key[2]} groups {key[1]}: {v}')
    if ex3:
        i, o = min(ex3.values(), key=lambda io: res['dist'][io[0]])
        print('   cheapest:', tree.show(S[i]), f'(observable O'
              f'{tree.obs.index(o) + 1})')
        for st in path_to(res, i):
            print('      path:', st)
