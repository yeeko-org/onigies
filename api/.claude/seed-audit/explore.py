"""Generic exploration over joint states + trap analysis.

Move kinds: regular = menu/save/init/rule (bp: create/delete/edit),
'final_start' = reviewer domain door (extraordinary),
'valve'/'revert' = admin only.
`edge_kinds` decides which moves are followed; the others are only
flagged as available in each state. Shortest paths are cost-weighted:
a regular move costs 1, a final ruling start 1000 (paths avoid it when
they can).
"""
import heapq

REGULAR = {'menu', 'save', 'init', 'init_reset', 'rule', 'create',
           'delete', 'edit'}
STRICT = REGULAR - {'init_reset'}
COST = {'final_start': 1000, 'valve': 100000, 'revert': 100000}


def explore(model, edge_kinds, limit=20_000_000):
    ids, states, dist, parent = {}, [], [], []
    succ = []          # list of (kind, actor, label, nid) followed
    avail = []         # set of kinds available (followed or not)
    init = model.initial()
    ids[init] = 0
    states.append(init)
    dist.append(0)
    parent.append((None, None))
    succ.append(None)
    avail.append(None)
    heap = [(0, 0)]
    done = [False]
    while heap:
        d, sid = heapq.heappop(heap)
        if done[sid] or d > dist[sid]:
            continue
        done[sid] = True
        s = states[sid]
        out, kinds = [], set()
        for actor, kind, label, ns in model.moves(s, admin=True):
            kinds.add((actor, kind))
            if kind not in edge_kinds or ns is None:
                continue
            c = d + COST.get(kind, 1)
            nid = ids.get(ns)
            if nid is None:
                nid = len(states)
                if nid >= limit:
                    raise RuntimeError('state limit')
                ids[ns] = nid
                states.append(ns)
                dist.append(c)
                parent.append((sid, f'{actor}:{label}'))
                succ.append(None)
                avail.append(None)
                done.append(False)
                heapq.heappush(heap, (c, nid))
            elif c < dist[nid] and not done[nid]:
                dist[nid] = c
                parent[nid] = (sid, f'{actor}:{label}')
                heapq.heappush(heap, (c, nid))
            out.append((kind, actor, label, nid))
        succ[sid] = out
        avail[sid] = kinds
    return dict(ids=ids, states=states, dist=dist, parent=parent,
                succ=succ, avail=avail)


def backward_good(res, goal_ids, kinds):
    n = len(res['states'])
    rev = [[] for _ in range(n)]
    for a in range(n):
        for kind, _, _, b in res['succ'][a]:
            if kind in kinds:
                rev[b].append(a)
    good = bytearray(n)
    stack = list(goal_ids)
    for g in goal_ids:
        good[g] = 1
    while stack:
        b = stack.pop()
        for a in rev[b]:
            if not good[a]:
                good[a] = 1
                stack.append(a)
    return good


def path_to(res, sid):
    steps = []
    while True:
        p, label = res['parent'][sid]
        if p is None:
            break
        steps.append(label)
        sid = p
    return list(reversed(steps))


def traps(res, good, kinds):
    """Moves of the given kinds from a good state into a non-good one;
    per distinct label, the example with the cheapest prefix."""
    found = {}
    for a, out in enumerate(res['succ']):
        if not good[a]:
            continue
        for kind, actor, label, b in out:
            if kind not in kinds or good[b]:
                continue
            key = f'{actor}:{label}'
            if key not in found or res['dist'][a] < res['dist'][found[key][0]]:
                found[key] = (a, b)
    return found
