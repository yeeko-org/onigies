import sys
sys.path.insert(0, '/home/rick/dev/unam/onigies/api/.claude/seed-audit')
from cp_model import Tree
from explore import REGULAR, STRICT, explore, path_to, backward_good
tree = Tree([(2, True), (1, False)])
res = explore(tree, set(REGULAR))
goal = [i for i, s in enumerate(res['states'])
        if s[0][0] in ('cp_approved', 'cp_ruled')
        and all(x[0] in ('cp_approved', 'cp_ruled', 'cp_not_present') for x in s[1:])]
good = backward_good(res, goal, REGULAR)
want = sys.argv[1]
for i, s in sorted(enumerate(res['states']), key=lambda x: res['dist'][x[0]]):
    if tree.show(s) == want:
        print('good' if good[i] else 'TRAP', res['dist'][i])
        for st in path_to(res, i):
            print('   ', st)
        for actor, kind, label, ns in tree.moves(s, admin=True):
            print('   move:', actor, kind, label, '->', 'good' if (ns in res['ids'] and good[res['ids'][ns]]) else 'bad')
        break
