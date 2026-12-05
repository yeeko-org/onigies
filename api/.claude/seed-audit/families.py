"""Family census (run 2). Labels are mine:
  C1 «Sí tras No con el eje cerrado»: an observable in capture
     (pre_start/filling/completed/partial/postponed) or a group in partial
     under an axis that is closed (public) or in «Reajuste solicitado».
  C2 «reajuste varado»: a group or observable in «Reajuste solicitado»
     under an IES-side axis.
  C3 «hermano dictaminado»: a ruled group whose observable or axis is not
     in ruled / readjust / final ruling / closed, or a ruled node that
     coexists with a returned one (need_changes / in_adjustment /
     adjusted).
  C4 «ronda mixta»: an observable «En ajustes» with one group «Ajustes
     atendidos» and another «Pospuesta» or «En revisión preliminar».
  N1 «preliminar sobre captura» (new in run 2): an observable in
     «En revisión preliminar» (cp_partial) with a child in pre_start or
     filling — what the on_save demotion of a completed group leaves.
  N2 «dictamen suelto» (new in run 2): a group keeps a ruling while the
     axis is outside the phase and nothing is ruled (what an admin revert
     leaves); axis_without_rulings then refuses every return.
  N2np: the same with the ruling on a group «Sin la medida».
census() prints, over all reachable states and over the non-closable
ones, how many fall in each family and which non-closable states no
family explains."""
from collections import Counter

CAPTURE_O = {'cp_pre_start', 'cp_filling', 'cp_completed', 'cp_partial',
             'cp_postponed'}
RULED_OK = {'cp_ruled', 'cp_voluntary_readjust', 'cp_final_ruling',
            'cp_approved'}
RETURNED = {'cp_need_changes', 'cp_in_adjustment', 'cp_adjusted'}


def classes(tree, s):
    from catalog import role, is_public
    out = set()
    a = s[0][0]
    if is_public(a) or a == 'cp_voluntary_readjust':
        if any(s[o][0] in CAPTURE_O for o in tree.obs) or any(
                s[g][0] == 'cp_partial' for g in tree.groups):
            out.add('C1')
    if role(a) == 'ies' and any(
            s[i][0] == 'cp_voluntary_readjust' for i in range(1, tree.n)):
        out.add('C2')
    for g in tree.groups:
        if s[g][0] == 'cp_ruled':
            o = tree.parent[g]
            if s[o][0] not in RULED_OK or a not in RULED_OK:
                out.add('C3')
    if any(s[i][0] == 'cp_ruled' for i in range(tree.n)) and any(
            s[i][0] in RETURNED for i in range(1, tree.n)):
        out.add('C3')
    for o in tree.obs:
        kids = [s[g][0] for g in tree.children[o]]
        if s[o][0] == 'cp_in_adjustment' and 'cp_adjusted' in kids and (
                'cp_postponed' in kids or 'cp_partial' in kids):
            out.add('C4')
        if s[o][0] == 'cp_partial' and any(
                k in ('cp_pre_start', 'cp_filling') for k in kids):
            out.add('N1')
    if a != 'cp_final_ruling' and not any(
            s[i][0] == 'cp_ruled' for i in range(tree.n)):
        stray = [g for g in tree.groups if s[g][2]]
        if stray:
            out.add('N2')
            if any(s[g][0] == 'cp_not_present' for g in stray):
                out.add('N2np')
    return out


def census(tree, res, good, title, show=12):
    states = res['states']
    all_c, bad_c = Counter(), Counter()
    combos = Counter()
    unexplained = []
    for i, s in enumerate(states):
        c = classes(tree, s)
        for k in c:
            all_c[k] += 1
        if not good[i]:
            for k in c:
                bad_c[k] += 1
            combos[tuple(sorted(c))] += 1
            if not c:
                unexplained.append(i)
    n_bad = len(states) - sum(good)
    print(f'\n## family census ({title}): reachable states per family; '
          f'of them not closable')
    for k in ('C1', 'C2', 'C3', 'C4', 'N1', 'N2', 'N2np'):
        print(f'   {k}: reachable {all_c[k]}, not closable {bad_c[k]}')
    print(f'   not closable: {n_bad}; by family combination:')
    for k, v in combos.most_common():
        print(f'      {k or ("UNEXPLAINED",)}: {v}')
    for i in sorted(unexplained, key=lambda i: res['dist'][i])[:show]:
        print('   UNEXPLAINED', res['dist'][i], tree.show(states[i]))
    return unexplained
