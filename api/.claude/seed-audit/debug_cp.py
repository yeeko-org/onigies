import sys
sys.path.insert(0, '/home/rick/dev/unam/onigies/api/.claude/seed-audit')
from cp_model import Tree
tree = Tree([(1, True), (1, False)])
# state: A need_changes, O1/G1a voluntary_readjust, O2/G2a approved
s = tree.thaw(tree.initial())
s[0][0] = 'cp_need_changes'
s[1] = ['cp_voluntary_readjust', 'yes']
s[2] = ['cp_voluntary_readjust', True, False]
s[3] = ['cp_approved', True, False]
s[4] = ['cp_approved', 'yes']
s[5] = ['cp_approved', True, False]
st = tree.freeze(s)
print(tree.show(st))
seen = {st}
frontier = [st]
depth = 0
while frontier and depth < 8:
    nxt = []
    for x in frontier:
        for actor, kind, label, ns in tree.moves(x, admin=False):
            if kind == 'final_start':
                continue
            if ns not in seen:
                seen.add(ns)
                nxt.append(ns)
                if ns[0][0] in ('cp_approved', 'cp_ruled', 'cp_resent'):
                    print('reach', depth + 1, label, tree.show(ns))
    frontier = nxt
    depth += 1
print(len(seen))
for actor, kind, label, ns in tree.moves(st, admin=False):
    print(actor, kind, label)
