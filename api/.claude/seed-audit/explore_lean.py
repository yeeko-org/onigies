"""Memory-lean twin of explore.py for the large worlds (run 2): same
Dijkstra (cost 1 per regular move, 1000 per final ruling start, 100000
per admin move), but edges live in flat int arrays, node tuples are
interned, and move labels are recomputed on demand (path_to, traps) by
regenerating the moves of the source state. Same results as explore.py
on the same model: out/r2_1p1_*.txt (run_cp.py) and out/lean_1p1_*.txt
(run_cp_lean.py) agree on states, edges and every count.
"""
import heapq
from array import array

KINDS = ['menu', 'save', 'init', 'init_reset', 'rule', 'create', 'delete',
         'edit', 'final_start', 'revert', 'valve']
KCODE = {k: i for i, k in enumerate(KINDS)}
ACTORS = ['ies', 'reviewer', 'admin']
REGULAR = {'menu', 'save', 'init', 'init_reset', 'rule', 'create',
           'delete', 'edit'}
STRICT = REGULAR - {'init_reset'}
COST = {'final_start': 1000, 'valve': 100000, 'revert': 100000}


def _bit(actor, kind):
    return 1 << (KCODE[kind] * 3 + ACTORS.index(actor))


def has_avail(res, sid, actor=None, kind=None):
    mask = res['avail'][sid]
    for k in KINDS if kind is None else [kind]:
        for a in ACTORS if actor is None else [actor]:
            if mask & _bit(a, k):
                return True
    return False


def explore(model, edge_kinds, limit=200_000_000):
    intern = {}
    ids, states = {}, []
    dist, parent, pkind = array('q'), array('q'), array('b')
    off_s, off_e = array('q'), array('q')
    dst, kc = array('i'), array('b')
    avail = array('Q')
    allowed = {KCODE[k] for k in edge_kinds}

    def add(st, d, p, k):
        nid = len(states)
        if nid >= limit:
            raise RuntimeError('state limit')
        ids[st] = nid
        states.append(st)
        dist.append(d)
        parent.append(p)
        pkind.append(k)
        off_s.append(-1)
        off_e.append(-1)
        avail.append(0)
        return nid

    init = tuple(intern.setdefault(x, x) for x in model.initial())
    add(init, 0, -1, -1)
    heap = [(0, 0)]
    done = bytearray(1)
    while heap:
        d, sid = heapq.heappop(heap)
        if done[sid] or d > dist[sid]:
            continue
        done[sid] = 1
        s = states[sid]
        mask = 0
        off_s[sid] = len(dst)
        for actor, kind, label, ns in model.moves(s, admin=True):
            mask |= _bit(actor, kind)
            code = KCODE[kind]
            if code not in allowed or ns is None:
                continue
            c = d + COST.get(kind, 1)
            ns = tuple(intern.setdefault(x, x) for x in ns)
            nid = ids.get(ns)
            if nid is None:
                nid = add(ns, c, sid, code)
                done.append(0)
                heapq.heappush(heap, (c, nid))
            elif c < dist[nid] and not done[nid]:
                dist[nid] = c
                parent[nid] = sid
                pkind[nid] = code
                heapq.heappush(heap, (c, nid))
            dst.append(nid)
            kc.append(code)
        off_e[sid] = len(dst)
        avail[sid] = mask
    return dict(model=model, ids=ids, states=states, dist=dist,
                parent=parent, pkind=pkind, off_s=off_s, off_e=off_e,
                dst=dst, kc=kc, avail=avail)


def n_edges(res):
    return len(res['dst'])


def edges(res, a):
    dst, kc = res['dst'], res['kc']
    for j in range(res['off_s'][a], res['off_e'][a]):
        yield KINDS[kc[j]], dst[j]


def backward_good(res, goal_ids, kinds):
    n = len(res['states'])
    allowed = {KCODE[k] for k in kinds}
    dst, kc, off_s, off_e = res['dst'], res['kc'], res['off_s'], res['off_e']
    indeg = array('q', bytes(8 * (n + 1)))
    for a in range(n):
        for j in range(off_s[a], off_e[a]):
            if kc[j] in allowed:
                indeg[dst[j] + 1] += 1
    for i in range(n):
        indeg[i + 1] += indeg[i]
    start = array('q', indeg)
    rev = array('i', bytes(4 * indeg[n]))
    fill = array('q', indeg[:n])
    for a in range(n):
        for j in range(off_s[a], off_e[a]):
            if kc[j] in allowed:
                b = dst[j]
                rev[fill[b]] = a
                fill[b] += 1
    good = bytearray(n)
    stack = list(goal_ids)
    for g in goal_ids:
        good[g] = 1
    while stack:
        b = stack.pop()
        for j in range(start[b], start[b + 1]):
            a = rev[j]
            if not good[a]:
                good[a] = 1
                stack.append(a)
    return good


def label_of(res, a, b, kind):
    """Labels of the moves of `kind` leading from state a to state b."""
    model, sa, sb = res['model'], res['states'][a], res['states'][b]
    return [f'{actor}:{label}' for actor, k, label, ns in
            model.moves(sa, admin=True) if k == kind and ns == sb]


def path_to(res, sid):
    steps = []
    while res['parent'][sid] != -1:
        p = res['parent'][sid]
        kind = KINDS[res['pkind'][sid]]
        labs = label_of(res, p, sid, kind)
        steps.append(labs[0] if labs else f'?{kind}')
        sid = p
    return list(reversed(steps))


def traps(res, good, kinds):
    """Moves of the given kinds from a good state into a non-good one;
    per distinct label, the example with the cheapest prefix."""
    allowed = {KCODE[k] for k in kinds}
    dst, kc, off_s, off_e = res['dst'], res['kc'], res['off_s'], res['off_e']
    found = {}
    for a in range(len(res['states'])):
        if not good[a]:
            continue
        hits = [(KINDS[kc[j]], dst[j]) for j in range(off_s[a], off_e[a])
                if kc[j] in allowed and not good[dst[j]]]
        if not hits:
            continue
        for kind, b in set(hits):
            for key in label_of(res, a, b, kind):
                if key not in found or \
                        res['dist'][a] < res['dist'][found[key][0]]:
                    found[key] = (a, b)
    return found
