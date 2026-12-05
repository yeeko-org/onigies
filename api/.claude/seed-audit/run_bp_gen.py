"""Part 2 for bp and gen (run 2). Run:
api/venv/bin/python -I api/.claude/seed-audit/run_bp_gen.py [--closed]
    [--paths] [--gen-save=ui|server|nolock]
--gen-save=server: what the Survey PATCH accepts since run 3 (turn lock,
no period check); nolock: the run-2 server (any state); ui (default):
where GeneralGroupList lets it. Adds the bp census of packages resent or
finished with no active practice (all discarded or none).
"""
import sys
from collections import Counter

sys.path.insert(0, '/home/rick/dev/unam/onigies/api/.claude/seed-audit')
from bp_gen_model import Flat
from catalog import role, VCS
from explore import REGULAR, explore, backward_good, path_to, traps

args = sys.argv[1:]
closed = '--closed' in args
gen_save = next((a.split('=')[1] for a in args
                 if a.startswith('--gen-save=')), 'ui')
for group, model, goal_set in (
        ('bp', Flat('bp', max_children=2, closed=closed),
         {'bp_finished', 'bp_discarded'}),
        ('gen', Flat('gen', fixed_children=2, closed=closed,
                     gen_save=gen_save),
         {'gen_finished'})):
    res = explore(model, REGULAR)
    n = len(res['states'])
    goal = [i for i, s in enumerate(res['states']) if s[0] in goal_set]
    good = backward_good(res, goal, REGULAR)
    print(f'\n######## {group} closed={closed} gen_save={gen_save} '
          f'states={n} '
          f'edges={sum(len(x) for x in res["succ"])} goal={len(goal)} '
          f'cannot reach {sorted(goal_set)}: {n - sum(good)}')
    # child-rule invariant after entry
    viol = Counter()
    for s in res['states']:
        rule = VCS[s[0]]
        if rule:
            for k in s[1]:
                if k[0] not in rule:
                    viol[(s[0], k[0])] += 1
    print('child-rule broken after entry (parent, child): ', dict(viol))
    no_move = [i for i in range(n) if not res['succ'][i]]
    print(f'states with no regular move: {len(no_move)}')
    for i in sorted(no_move, key=lambda i: res['dist'][i]):
        adm = [l for a, l in res['avail'][i] if a == 'admin']
        print('   ', res['dist'][i], model.show(res['states'][i]),
              '| admin moves:', bool(adm))
        if '--paths' in args:
            for step in path_to(res, i):
                print('      ', step)
    found = traps(res, good, REGULAR)
    print(f'trap-entering moves: {len(found)}')
    for key, (a, b) in sorted(found.items(),
                              key=lambda kv: res['dist'][kv[1][0]]):
        print(f'-- {key} [cost {res["dist"][a]}]')
        print('   before:', model.show(res['states'][a]))
        print('   after: ', model.show(res['states'][b]))
        if '--paths' in args:
            for step in path_to(res, a):
                print('      ', step)
    if group == 'bp':
        for st in ('bp_sent', 'bp_resent', 'bp_finished'):
            empty = [i for i, x in enumerate(res['states']) if x[0] == st
                     and not any(k[0] != 'bp_discarded' for k in x[1])]
            print(f'package {st} with no active practice: {len(empty)}')
            for i in sorted(empty, key=lambda i: res['dist'][i])[:2]:
                print('   ', res['dist'][i], model.show(res['states'][i]))
                if '--paths' in args:
                    for step in path_to(res, i):
                        print('      ', step)
    if group == 'gen':
        # demotion under the reviewer's turn (server-only path)
        odd = [i for i, x in enumerate(res['states'])
               if role(x[0]) == 'reviewer'
               and any(k[0] == 'gen_draft' for k in x[1])]
        print(f'gen package on the reviewer side with a group back in '
              f'«Borrador»: {len(odd)}')
        for i in sorted(odd, key=lambda i: res['dist'][i])[:2]:
            print('   ', res['dist'][i], model.show(res['states'][i]))
            if '--paths' in args:
                for step in path_to(res, i):
                    print('      ', step)
    globals()[f'res_{group}'] = res
