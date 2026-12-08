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

Run 4: 2026-12-07, HEAD 4926424 + working tree (Ricardo's rules of
2026-12-07). cp_model.py models: the «No» door without review guards,
has_postponed_group on cp_partial, the edge cp_partial -> cp_approved,
nothing_ruled_in_axis reading the ruling history (group bit ruled_hist,
index 3 of the group state), IES saves that never clear a ruling. The
cap check on «Aprobar» is NOT modelled (declared values assumed within
caps). The run-3 model is kept in out/run3/cp_model_run3_backup.py.
Outputs of run 4: out/run4/ (same commands, run4 instead of run3; the
differential sample is out/run4/diff_samples.pkl, built with
BASE=out/run3/diff_samples.pkl upgraded by make_samples.upgrade,
SEED=20261207). New hunt HF in hunts3_cp.py; out/run4/hf_oldrule.py
reruns it with the run-3 rule to show it catches the hole F closed.

Run 5: 2026-12-07, same HEAD + working tree, second pass of the day
(«dictamen vigente»). cp_model.py models: the lock nothing_ruled_in_axis
reads only the ruling in force (ruling bit AND ruled_hist; no status
name), entering a clears_rulings status drops both bits (the approval
ends the formalization, `answer.rulings.ruling_formalized`), every
arrival of a group at a clears_rulings status needs the declared content
complete (hook; menu and valve), an IES save over a stored ruling may
leave it equal to the declared value (ruling bit falls: an equal ruling
does not count), and the start+revert macro lets a complete moved group
be approved inside the reverted phase. «Dictaminar» is modelled as
needing only the ruling bit: a ruling move is assumed to leave the
granted values complete. The run-4 model and differential are kept in
out/run4/cp_model_run4_backup.py and out/run4/test_differential_run4_
backup.py. HF now hunts a ruling in force in IES hands; HFH (information)
counts ruled_hist without a ruling there. Outputs of run 5: out/run5/
(driver: out/run5/audit5.sh; sample BASE=out/run4/diff_samples.pkl,
SEED=20261207). test_repro5.py reproduces on the real engine the two
trap families run 5 found in the revert world (R5a, R5b: its docstring).

Run 6: 2026-12-07, same HEAD + working tree, third pass of the day.
Ricardo closed R5a/R5b with a rule (option 1): the revert of the final
ruling exists only when no group of the axis held a ruling in force when
the phase started (`answer.final_ruling.revert_rule_errors`; the engine
reads «formalized just before the start event»). cp_model.py: the
start+revert macro only from a state where no group holds ruled_hist
(`Tree.revert_allowed`); the differential checks the refusal where the
model has ruled_hist; hunts3_cp.py adds HR (start states with ruled_hist
and no ruling bit, where «formalized» and «in force» would differ).
test_repro5.py now walks R5a/R5b up to the refused revert and closes the
axis with «Aprobar» / «Dictaminar»; R5c shows the «after the last
approval» clause of ruling_formalized is still reachable. Run-5 copies:
out/run5/{cp_model,test_differential,hunts3_cp}_run5_backup.py. Outputs
of run 6: out/run6/ (driver out/run6/audit6.sh; sample
BASE=out/run5/diff_samples.pkl, SEED=20261207).

Accepted behaviour (Ricardo, 2026-12-07; the rules are not touched): a
block in «En llenado» inside a postponed observable may travel when the
axis is sent. The child rule of cp_postponed admits only resolved or
postponed blocks when the observable is postponed, but editing one of its
completed blocks afterwards sends that block back to «En llenado» (its
`on_save`) while the observable, whose status declares no `on_save`,
stays postponed; cp_sent checks only the observables.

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
TOX_PARALLEL_ENV=seedaudit5_repro5 api/venv/bin/pytest -c api/pytest.ini \
  api/.claude/seed-audit/test_repro5.py -q -p no:cacheprovider -s   # run 5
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
