"""Builds the deterministic state sample of the differential test
(test_differential.py) without Django, and pickles it.
Sample = random walks on the model (every move kind, admin included,
extraordinary ones weighted 0.05) + both ends of every trap-entering move
of each exploration world in TRAP_WORLDS + a stratified pick of PER_AXIS
states per axis status from the largest world explored.
Run: api/venv/bin/python -I api/.claude/seed-audit/make_samples.py [OUT]
Env: WALKS (160), STEPS (70), TRAP_WORLDS (regular,final,revert),
     PER_AXIS (40), SEED (20261204), BASE (a previous sample pickle whose
     states go first, e.g. run 2's out/diff_samples.pkl).
Run 3 uses the lean explorer, so the revert world fits.
Run 4: a BASE pickle from run 3 (groups as [status, complete, ruling])
is upgraded to the run-4 layout by `upgrade` (ruled_hist = the group is
in cp_ruled now, the least history a state like that can carry).
"""
import os
import pickle
import random
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from cp_model import Tree, CLOSED_AXIS  # noqa: E402
from explore_lean import (REGULAR, explore, backward_good,  # noqa: E402
                          traps)

WORLD_KINDS = {
    'regular': set(REGULAR),
    'final': set(REGULAR) | {'final_start'},
    'revert': set(REGULAR) | {'final_start', 'revert'},
}


def upgrade(tree, s):
    """Run-3 state -> run-4 layout (group ruled_hist at index 3)."""
    out = []
    for i, x in enumerate(s):
        if tree.M[i] == 'G' and len(x) == 3:
            x = (*x, x[0] == 'cp_ruled')
        out.append(tuple(x))
    return tree.freeze(out)


def build(path):
    tree = Tree([(2, True), (1, False)])
    rnd = random.Random(int(os.environ.get('SEED', 20261204)))
    seen, samples = set(), []
    walked = Counter()

    def add(s):
        if s not in seen:
            seen.add(s)
            samples.append(s)
            return True
        return False

    base = os.environ.get('BASE')
    if base:
        with open(base, 'rb') as fh:
            for s in pickle.load(fh):
                add(upgrade(tree, s))
        print(f'base sample {base}: {len(samples)} states')

    for _ in range(int(os.environ.get('WALKS', 160))):
        s = tree.initial()
        for _ in range(int(os.environ.get('STEPS', 70))):
            add(s)
            mv = [m for m in tree.moves(s, admin=True) if m[3] is not None]
            if not mv:
                break
            weights = [0.05 if m[1] in ('final_start', 'valve', 'revert')
                       else 1 for m in mv]
            pick = rnd.choices(mv, weights)[0]
            walked[pick[1]] += 1
            s = pick[3]
    n_walk = len(samples)
    print(f'after walks: {n_walk} states; moves by kind {dict(walked)}')
    worlds = os.environ.get('TRAP_WORLDS', 'regular,final,revert')
    last = None
    for world in [w for w in worlds.split(',') if w]:
        res = explore(tree, WORLD_KINDS[world])
        goal = [i for i, x in enumerate(res['states'])
                if x[0][0] in CLOSED_AXIS
                and all(y[0] in CLOSED_AXIS | {'cp_not_present'}
                        for y in x[1:])]
        good = backward_good(res, goal, REGULAR)
        before = len(samples)
        for a, b in traps(res, good, REGULAR).values():
            add(res['states'][a])
            add(res['states'][b])
        print(f'{world}: {len(res["states"])} states explored; '
              f'{len(samples) - before} trap-end states added')
        last = res
        del good
    if last is not None:
        by_axis = defaultdict(list)
        for i, x in enumerate(last['states']):
            by_axis[x[0][0]].append(i)
        per = int(os.environ.get('PER_AXIS', 40))
        before = len(samples)
        for axis in sorted(by_axis):
            ids = by_axis[axis]
            for i in rnd.sample(ids, min(per, len(ids))):
                add(last['states'][i])
        print(f'stratified by axis status: {len(samples) - before} added '
              f'({sorted(by_axis)})')
    with open(path, 'wb') as fh:
        pickle.dump(samples, fh)
    print(f'TOTAL {len(samples)} distinct states -> {path}')
    return samples


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        HERE, 'out', 'diff_samples.pkl')
    build(out)
