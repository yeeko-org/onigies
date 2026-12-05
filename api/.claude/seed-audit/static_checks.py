"""Part 1 of the audit: static consistency of the seed, per group.
Run: api/venv/bin/python -I api/.claude/seed-audit/static_checks.py"""
import re
import subprocess
import sys

sys.path.insert(0, '/home/rick/dev/unam/onigies/api/.claude/seed-audit')
from catalog import (CAT, NEXT, VCS, SHORT, PARENT_MODEL, CHILD_MODEL,
                     ROOT_MODELS, applies, role, flag, default_for,
                     auto_for, admin_targets, SEED, on_save, HAS_INCOMING)

REPO = '/home/rick/dev/unam/onigies'
out = []
p = out.append

# 1. names
names = set(CAT)
for label, graph in (('NEXT', SEED.NEXT_STATUSES),
                     ('VCS', SEED.VALID_CHILD_STATUSES)):
    for k, vs in graph.items():
        bad = {k, *vs} - names
        if bad:
            p(f'[names] {label} unknown {bad}')
rules_src = open(f'{REPO}/api/flow/entry_rules.py').read()
server_rules = set(re.findall(r"'(\w+)':\s*\n?\s*'[\w.]+'", rules_src))
front_head = subprocess.run(
    ['git', '-C', REPO, 'show', 'HEAD:nuxt/app/composables/flowRules.js'],
    capture_output=True, text=True).stdout
front_wt = open(f'{REPO}/nuxt/app/composables/flowRules.js').read()


def front_rules(src):
    m = re.search(r'const RULES = \{(.*?)\n\}', src, re.S)
    return set(re.findall(r'^\s*(\w+):', m.group(1), re.M)) if m else set()


fh, fw = front_rules(front_head), front_rules(front_wt)
for n, s in CAT.items():
    for r in s['entry']:
        p(f'[entry_rule] {n}: {r} server={r in server_rules} '
          f'front(HEAD)={r in fh} front(worktree)={r in fw}')
p(f'[entry_rule] server registry: {sorted(server_rules)}')
p(f'[entry_rule] front HEAD: {sorted(fh)}; worktree: {sorted(fw)}')

# defaults
for group in ('bp', 'cp', 'gen'):
    d = [n for n, s in CAT.items() if s['group'] == group
         and 'default' in s['flags']]
    p(f'[default] {group}: {d}')

# 3. edge applicability + 2. exits/terminality per model
models_by_group = {'bp': ['P', 'GP'], 'cp': ['A', 'O', 'G'],
                   'gen': ['GPK', 'GEN']}
LBL = {v: k for k, v in SHORT.items()}
for src, tgts in NEXT.items():
    for t in tgts:
        common = CAT[src]['applies'] & CAT[t]['applies']
        if not common:
            p(f'[edge] {src} -> {t}: target applies to no model of source')
        if CAT[src]['group'] != CAT[t]['group']:
            p(f'[edge] {src} -> {t}: crosses groups')
for n, s in CAT.items():
    for m in sorted(s['applies'], key=lambda x: SHORT[x]):
        exits = [t for t in NEXT[n] if applies(t, m)]
        if s['role'] is None and exits:
            p(f'[terminal] {n}@{SHORT[m]} role=None but has exits {exits}')
        if s['role'] is not None and not exits:
            p(f'[no-exit] {n}@{SHORT[m]} role={s["role"]} has NO exit '
              f'for this model')
    unused = [t for t in NEXT[n] if not (CAT[t]['applies'] & s['applies'])]
    if unused:
        p(f'[edge-unused] {n}: {unused}')

# reachability per model in the static graph: from default + domain entries
# + propagation (a status a child/parent can receive) + auto.
DOMAIN_ENTRY = {'cp_not_present', 'cp_final_ruling', 'cp_filling',
                'cp_approved'}  # init No / phase / leave No / nocap birth
for group, mlist in models_by_group.items():
    for ml in mlist:
        m = LBL[ml]
        start = {default_for(m)}
        if group == 'cp':
            start |= {x for x in DOMAIN_ENTRY if applies(x, m)}
        # propagation: up from child, down from parent
        frontier = set(start)
        seen = set()
        changed = True
        reach = set(start)
        while frontier:
            n = frontier.pop()
            seen.add(n)
            for t in NEXT[n]:
                if applies(t, m) and t not in reach:
                    reach.add(t)
                    frontier.add(t)
        # statuses only reachable by propagation
        prop_only = set()
        cm = CHILD_MODEL.get(m)
        pm = PARENT_MODEL.get(m)
        for n, s in CAT.items():
            if s['group'] != group or not applies(n, m) or n in reach:
                continue
            if cm and 'up' in s['flags'] and applies(n, cm):
                prop_only.add(n)
            if pm and 'down' in s['flags'] and applies(n, pm):
                prop_only.add(n)
        unreach = {n for n, s in CAT.items() if s['group'] == group
                   and applies(n, m)} - reach - prop_only
        p(f'[reach] {group}@{ml}: menu-reachable={len(reach)} '
          f'propagation-only={sorted(prop_only)} '
          f'UNREACHABLE={sorted(unreach)}')

# 4. flags
for n, s in CAT.items():
    f = s['flags']
    for m in s['applies']:
        pm, cm = PARENT_MODEL.get(m), CHILD_MODEL.get(m)
        if 'up' in f and pm and not applies(n, pm):
            p(f'[up] {n}: applies to {SHORT[m]} but not to parent '
              f'{SHORT[pm]} (propagation stops there)')
        if 'down' in f and cm and not applies(n, cm):
            p(f'[down] {n}: applies to {SHORT[m]} but not to child '
              f'{SHORT[cm]}')
    if 'up' in f and not any(PARENT_MODEL.get(m) for m in s['applies']):
        p(f'[up] {n}: up flag but applies to no child model')
    if 'down' in f and not any(CHILD_MODEL.get(m) for m in s['applies']):
        p(f'[down] {n}: down flag but applies to no parent model')
    if 'edit' in f and s['role'] == 'reviewer':
        p(f'[edit+reviewer] {n}: content_editable with role reviewer '
          f'(IES edits it only while the root is on its side)')
    if 'edit' in f and s['role'] is None:
        p(f'[edit+terminal] {n}')
    if 'rule' in f and s['role'] != 'reviewer':
        p(f'[rule] {n}: ruling_editable with role {s["role"]}')
    if 'protect' in f and 'comment' not in f and 'comment_opt' not in f:
        p(f'[protect] {n}: protect without comment')
    if 'auto' in f:
        for m in s['applies']:
            a = auto_for(m)
            if a != n:
                p(f'[auto] {n}@{SHORT[m]}: flagged auto but '
                  f'assign_auto_status picks {a} (first by order)')
            d = default_for(m)
            if d and n not in NEXT.get(d, []):
                p(f'[auto] {n}@{SHORT[m]}: not an edge from default {d}')
    is_target = any(n in v for v in NEXT.values())
    if s['action'] is None and is_target:
        p(f'[action] {n}: is a menu target but action_name is None '
          f'(sources: {[k for k, v in NEXT.items() if n in v]})')
    if s['action'] is not None and not is_target:
        p(f'[action] {n}: has action_name {s["action"]!r} but no edge '
          f'enters it')
    if s['confirm'] and not is_target:
        p(f'[confirm] {n}: confirm dialog but no edge enters it')
    if ('comment' in f or 'comment_opt' in f) and not is_target:
        p(f'[comment] {n}: comment flag but no edge enters it')

# 5. child rules: listed statuses apply to the child model
for k, vs in VCS.items():
    if not vs:
        continue
    parents = [m for m in CAT[k]['applies'] if m in CHILD_MODEL]
    if not parents:
        p(f'[vcs] {k}: rule on a status that applies to no parent model')
    for pm in parents:
        cm = CHILD_MODEL[pm]
        bad = [v for v in vs if not applies(v, cm)]
        if bad:
            p(f'[vcs] {k}@{SHORT[pm]}: lists statuses not applicable to '
              f'child {SHORT[cm]}: {bad}')
        if CAT[k]['group'] != CAT[vs[0]]['group']:
            p(f'[vcs] {k}: cross group')

# 6. self-membership
p('[self] status | parent model | has rule | self-member')
for n, s in CAT.items():
    for pm in s['applies']:
        cm = CHILD_MODEL.get(pm)
        if cm and applies(n, cm):
            rule = VCS[n]
            p(f'[self] {n} | {SHORT[pm]}>{SHORT[cm]} | '
              f'{"rule" if rule else "NO RULE"} | '
              f'{"self" if n in rule else ("-" if not rule else "NOT SELF")}')

# admin targets
for g in ('bp', 'cp', 'gen'):
    p(f'[admin_targets] {g}: {sorted(admin_targets(g))}')
    p(f'[no_incoming] {g}: '
      f'{sorted(n for n in CAT if CAT[n]["group"] == g and n not in HAS_INCOMING)}')

# 7. on_save (run 2): target in the same group and applicable; source
# editable; and, per child model, the parent statuses whose child rules
# accept the source but that have no `on_save` themselves while none of
# their exits accepts the demoted child (the parent stays, the child
# drops below what its next move needs: my label «N1-static»).
for n, s_ in CAT.items():
    t = on_save(n)
    if t is None:
        continue
    for m in sorted(s_['applies'], key=lambda x: SHORT[x]):
        if not applies(t, m):
            p(f'[on_save] {n}@{SHORT[m]} -> {t}: target does not apply')
    if 'edit' not in s_['flags']:
        p(f'[on_save] {n}: has on_save but is not content_editable')
    if CAT[t]['group'] != s_['group']:
        p(f'[on_save] {n} -> {t}: crosses groups')
    for m in s_['applies']:
        pm = PARENT_MODEL.get(m)
        if pm is None:
            continue
        for par, ps in CAT.items():
            if ps['group'] != s_['group'] or not applies(par, pm):
                continue
            if n not in VCS[par]:
                continue
            if on_save(par) is not None:
                continue
            exits = [x for x in NEXT[par] if applies(x, pm)]
            ok = [x for x in exits if not VCS[x] or t in VCS[x]]
            p(f'[on_save-parent] child {n}@{SHORT[m]} -> {t}; parent '
              f'{par}@{SHORT[pm]} (role {ps["role"]}) stays; exits '
              f'{exits}; exits accepting {t}: {ok or "NONE"}')
p('[reviewed] ' + str(sorted(n for n in CAT if 'reviewed' in CAT[n]['flags'])))
p('[clear] ' + str(sorted(n for n in CAT if 'clear' in CAT[n]['flags'])))
p('[public] ' + str(sorted(n for n in CAT if 'public' in CAT[n]['flags'])))
p('[auto flag left] ' + str(sorted(n for n in CAT if 'auto' in CAT[n]['flags'])))

print('\n'.join(out))
