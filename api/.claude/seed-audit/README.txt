Seed audit of api/flow/seed.py (ONIGIES).
Run 1: 2026-12-04, HEAD c6b2b83 (api/). Scripts and outputs kept in run1/
(gitignored); run1/ points at run1/seed_c6b2b83.py, so `run1/<script>.py`
still reproduces run 1 (checked: run1/run_cp.py 2p,1 --world=regular gives
302882 states, 5282/11636 and 12/17 traps).
Run 2: 2026-12-04, HEAD 7329bcc. Outputs in out/ (top level). Its scripts
are kept in out/run2_scripts/ with out/run2_scripts/seed_7329bcc.py, so
the explorations still reproduce run 2 (checked: run_cp_lean.py 2p,1
--world=regular gives 285753 states). Its differential needs the 7329bcc
engine and does not reproduce on later HEADs.
Run 3: 2026-12-05, HEAD 2a01453. The scripts in THIS folder model the
engine as it is at 2a01453 (cp_partial / cp_partial_approved only on the
observable, cp_partial on_save, nothing_ruled_in_axis, the «No» door also
reading the observable's own review_started, the gen PATCH turn lock,
has_active_practice on bp_resent). Outputs of run 3: out/run3/.

All scripts are read-only: they load the seed WITHOUT Django (catalog.py
stubs the imports) and model the engine in plain Python. Only the test_*
files touch a database: the pytest TEST database (TOX_PARALLEL_ENV gives
it its own name).

PY=/home/rick/dev/unam/onigies/api/venv/bin/python
cd /home/rick/dev/unam/onigies/api
D=.claude/seed-audit
# fidelity first (model vs real engine, test DB). cp: the sample is built
# once without Django (run 3: run 2's 7300 states + new walks + the trap
# states of the regular/final/revert worlds), then checked in 8 shards:
BASE=$D/out/diff_samples.pkl SEED=20261205 \
  $PY -I $D/make_samples.py $D/out/run3/diff_samples.pkl
cd /home/rick/dev/unam/onigies && for k in 0 1 2 3 4 5 6 7; do \
  SAMPLES=api/.claude/seed-audit/out/run3/diff_samples.pkl SHARD=$k/8 \
  TOX_PARALLEL_ENV=seedaudit3r_s$k api/venv/bin/pytest -c api/pytest.ini \
  api/.claude/seed-audit/test_differential.py -q -p no:cacheprovider -s \
  > api/.claude/seed-audit/out/run3/diff_shard_$k.txt & done
# bp and gen: every model state, real transitions, real Survey PATCH (turn
# lock) and GoodPractice PATCH (on_save), valve (~1 min):
TOX_PARALLEL_ENV=seedaudit3_bpgen api/venv/bin/pytest -c api/pytest.ini \
  api/.claude/seed-audit/test_differential_bpgen.py -q -p no:cacheprovider -s
cd /home/rick/dev/unam/onigies/api
$PY -I $D/static_checks.py                   # part 1 (+ on_save parents)
$PY -I $D/run_cp.py 1p,1 --world=regular     # classic explorer, small trees
$PY -I $D/run_cp_lean.py SPEC --world=regular|final|revert --paths
#   lean explorer (flat arrays), same numbers as run_cp.py on 1p,1; SPEC
#   1p,1 | 2p,1 | 2p,2. revert = final + admin start+revert macro.
$PY -I $D/hunts3_cp.py SPEC WORLD [--hist]   # run 3 hunts: HP HPA HNO H7,
#   F3 with --hist (hist_model.HistTree: one «touched» bit per node)
$PY -I $D/hunts_cp.py SPEC WORLD             # run 2 hunts: H1 H4 H7, N1/N2
$PY -I $D/run_bp_gen.py --paths [--gen-save=ui|server|nolock]   # bp, gen
$PY -I $D/run_deadline.py                    # bp/gen: period closing mid-flow
$PY -I $D/edges_cp.py SPEC final             # part 5: per-edge sanity
$PY -I $D/matrix_cp.py SPEC final            # part 5: frozen child blockers
$PY -I $D/edges_bp_gen.py                    # part 5 for bp and gen
$PY -I $D/phase_cp.py 2p,1                   # final ruling from every state
#   (its moved/stayed lists compare unsorted vs canonical group order: an
#   artifact; the closability count is the result)
$PY -I $D/variant2.py VARIANT[+VARIANT] SPEC WORLD   # run 2 fix options
#   measured on the model; seed untouched
$PY -I $D/variant_check.py / dbg_*.py        # run-1 helpers, model updated
# reproductions with the real engine (each asserts what its run found, so
# it fails once that changes):
cd /home/rick/dev/unam/onigies
TOX_PARALLEL_ENV=seedaudit3_repro api/venv/bin/pytest -c api/pytest.ini \
  api/.claude/seed-audit/test_repro.py -q -p no:cacheprovider -s    # run 1
TOX_PARALLEL_ENV=seedaudit3_repro2 api/venv/bin/pytest -c api/pytest.ini \
  api/.claude/seed-audit/test_repro2.py -q -p no:cacheprovider -s   # run 2
TOX_PARALLEL_ENV=seedaudit3_repro3 api/venv/bin/pytest -c api/pytest.ini \
  api/.claude/seed-audit/test_repro3.py -q -p no:cacheprovider -s   # run 3
# regression tests of the fixes (product code, read-only here):
TOX_PARALLEL_ENV=seedaudit3_dead api/venv/bin/pytest -c api/pytest.ini \
  api/answer/test_flow_dead_ends.py -q

Labels used in outputs (mine): C1 «Sí» after «No» on a closed axis; C2
readjust strand; C3 ruled sibling; C4 adjusted + postponed/partial in one
observable; N1 «preliminar sobre captura» (observable in cp_partial with a
child back in filling/pre_start); N2 «dictamen suelto» (a group keeps a
ruling outside the phase with nothing ruled; N2np: on a not_present
group); X1 «regla bp fuera de su nivel» (test_repro3.py; fixed in 33d29cc,
test_x1 now asserts the 400); HP, HPA, HNO,
F3: hunts3_cp.py docstring; H1/H4/H7: hunts_cp.py docstring; REGULAR/
STRICT/init_reset/coherent close: run_cp.py docstring; «start+revert»:
cp_model.revert_moves; «touched»: hist_model.py.
