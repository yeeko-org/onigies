"""Loads api/flow/seed.py WITHOUT Django (stubbed imports) and exposes the
catalog as plain dicts. No database access.

Run 2 (HEAD 7329bcc): carries `on_save` and the derived flag sets the
engine reads now (`public`, `reviewed` = review_started, `clear` =
clears_rulings); `admin_targets` mirrors the new valve (statuses without
incoming edges are out)."""
import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
SEED_PATH = '/home/rick/dev/unam/onigies/api/flow/seed.py'


def _load_seed():
    stubs = {
        'django': types.ModuleType('django'),
        'django.contrib': types.ModuleType('django.contrib'),
        'django.contrib.contenttypes': types.ModuleType(
            'django.contrib.contenttypes'),
        'django.contrib.contenttypes.models': types.ModuleType(
            'django.contrib.contenttypes.models'),
        'flow': types.ModuleType('flow'),
        'flow.models': types.ModuleType('flow.models'),
    }
    stubs['django.contrib.contenttypes.models'].ContentType = object
    stubs['flow.models'].Status = object
    saved = {k: sys.modules.get(k) for k in stubs}
    sys.modules.update(stubs)
    try:
        mod = types.ModuleType('seed_copy')
        src = open(SEED_PATH, encoding='utf-8').read()
        exec(compile(src, SEED_PATH, 'exec'), mod.__dict__)
    finally:
        for k, v in saved.items():
            if v is None:
                sys.modules.pop(k, None)
            else:
                sys.modules[k] = v
    return mod


SEED = _load_seed()
P, GP, A, O, G, GPK, GEN = (SEED.P, SEED.GP, SEED.A, SEED.O, SEED.G,
                            SEED.GPK, SEED.GEN)
SHORT = {P: 'P', GP: 'GP', A: 'A', O: 'O', G: 'G', GPK: 'GPK', GEN: 'GEN'}
PARENT_MODEL = {GP: P, O: A, G: O, GEN: GPK}
CHILD_MODEL = {v: k for k, v in PARENT_MODEL.items()}
ROOT_MODELS = {P, A, GPK}

CAT = {}
for group, rows in SEED.STATUSES.items():
    for order, s in enumerate(rows, start=1):
        CAT[s.name] = dict(
            name=s.name, group=group, order=order, role=s.role,
            flags=set(s.flags), applies=set(s.applies),
            entry=list(s.entry_rules), public=s.public_name,
            action=s.action_name, description=s.description, hint=s.hint,
            hint_wait=s.hint_wait, comment_prompt=s.comment_prompt,
            confirm=s.confirm, on_save=s.on_save)
NEXT = {n: list(SEED.NEXT_STATUSES.get(n, [])) for n in CAT}
VCS = {n: list(SEED.VALID_CHILD_STATUSES.get(n, [])) for n in CAT}
GROUP_ORDER = {'bp': 0, 'cp': 1, 'gen': 2}
HAS_INCOMING = {t for ts in NEXT.values() for t in ts}


def role(n):
    return CAT[n]['role']


def flag(n, f):
    return f in CAT[n]['flags']


def applies(n, model):
    return model in CAT[n]['applies']


def on_save(n):
    return CAT[n]['on_save']


def is_public(n):
    return flag(n, 'public')


def review_started(n):
    return flag(n, 'reviewed')


def default_for(model):
    rows = [s for s in CAT.values()
            if 'default' in s['flags'] and model in s['applies']]
    rows.sort(key=lambda s: (GROUP_ORDER[s['group']], s['order']))
    return rows[0]['name'] if rows else None


def auto_for(model):
    """Run 1 only (auto_on_first_save is gone in 7329bcc): kept so the
    static checks can report that no status carries the flag any more."""
    rows = [s for s in CAT.values()
            if 'auto' in s['flags'] and model in s['applies']]
    rows.sort(key=lambda s: (GROUP_ORDER[s['group']], s['order']))
    return rows[0]['name'] if rows else None


def admin_targets(group):
    """Mirror of flow.services.admin_target_names (7329bcc): statuses of
    the group with at least one incoming edge that are reviewer-role or
    the target of an edge leaving a reviewer-role status."""
    reviewer = {n for n, s in CAT.items()
                if s['group'] == group and s['role'] == 'reviewer'}
    out = {n for n in reviewer if n in HAS_INCOMING}
    for r in reviewer:
        for t in NEXT[r]:
            if CAT[t]['group'] == group:
                out.add(t)
    return out
