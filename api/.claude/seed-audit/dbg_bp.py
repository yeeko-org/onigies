import sys
sys.path.insert(0, '/home/rick/dev/unam/onigies/api/.claude/seed-audit')
from bp_gen_model import Flat
from explore import REGULAR, explore, path_to
m = Flat('bp', max_children=2)
res = explore(m, REGULAR)
for i, s in enumerate(res['states']):
    if s[0] == 'bp_discarded' and any(k[0] == 'bp_completed' for k in s[1]):
        print(m.show(s)); print(path_to(res, i)); break
for i, s in enumerate(res['states']):
    if s[0] == 'bp_finished' and not s[1]:
        print(m.show(s)); print(path_to(res, i)); break
# practices discarded individually
for i, s in enumerate(res['states']):
    if s[0] == 'bp_sent' and any(k[0] == 'bp_discarded' for k in s[1]):
        print(m.show(s)); print(path_to(res, i)); break
