---
name: cp-questionnaire
description: Domain model of the questionnaire per observable (cp) — axes, the five question types, response models, weights, the questionnaire and answer gates. Use when building or debugging questionnaire capture, editing or scoring.
metadata:
  rules: 2026-09-05
  type: domain
  reader: both
---

# cp-questionnaire

The 2026 questionnaire (`cp` flow group): 41 observables in 4 axes. Sibling skill: `gen-general-info` (the Generales section); flow statuses: `flow` skill.

## Hierarchy and seeding

`Axis → Component → Observable` (`indicator/models.py`).

- **`Observable.number` is a `CharField`, not a number.** "1.1" and "1.10" are distinct observables (as Decimal they were equal — that is why it was migrated). Never compare or sort it numerically; it is a label. Uniqueness is `(component, number)`.
- **`Observable.order`** is the global 1..41 traversal order (`Meta.ordering = ['order']`). Use it for display order, never `number`.

Seeding — which command owns what, the install order, why the seed is retired on production — and the questionnaire gate (`QuestionnaireSettings.content_open`: what the dashboard may still edit once the instrument is closed): [instrument.md](references/instrument.md). Read it before touching the instrument's structure or a seed command.

## Question types ↔ response models

Response chain per survey: `ObservableResponse` (survey + observable, `init_answer` — yes / partial / no, null = unanswered — answers `init_question`; the payload also carries a derived boolean `value` for the previously deployed frontend) → `GroupResponse` (one per QuestionType that applies, reverse accessor `statuses`; its `value` is reserved for the score) → typed responses below. The first two are **eager**: `Institution.save` provisions them for every axis, guarded by unique constraints `(survey, observable)` and `(observable_response, question_type)`; the re-runnable backfill that re-saves nothing is `provision_cp_responses` (dry-run by default, `--apply`). Typed responses are **lazy**, created by the first save of their group. The FKs from responses to the instrument (observable, question type, question, AOption) are `PROTECT`: a question row with answers cannot be deleted; the FKs up the response chain stay CASCADE.

`init_answer` governs the flow, not only the content, and has no score of its own (it only opens the questions; it is never ruled on): «No» («Sin la medida») moves the observable and its groups to `cp_not_present` — worth 0 in the average, terminal, never reviewed —; leaving «No» returns them to `cp_filling` (groups without capture, to `cp_approved`); «Parcialmente» behaves as «Sí». On a closed axis the answer no longer changes. Typed answers already captured survive a «No» in case the IES changes its mind. Status semantics: skill `flow` → cp.

**Scoring does not exist yet**: no code fills `GroupResponse.value`, `AxisValue.value` or `ComponentValue.value`, and the formulas are pending the client. Do not derive one from the weights below.

| Question (`question/models.py`) | Response (`answer/models.py`) | Captures |
|---|---|---|
| `AQuestion` — one row per checklist option, key `(observable, order)`; stem in `Observable.a_main_question`, instruction line («Mencione/Marque todas las características…») in `Observable.a_main_subtitle` (40 of 41; 2.1 has none) | `AResponse` → global `AOption` scale (Sí=1 / Parcialmente=0.5 / No=0, offered on every question; the value is never shown; the catalog edits only the option text) | «Armonización e institucionalización»: which options apply |
| `BQuestion` — one per observable (order=1); `text` is the only home of that question (seed key `reach_instances_question`, no longer a model field); flags `includes_academic` / `includes_admin` | `BResponse` — `academic_instances_complying`, `admin_instances_complying` | «Transversalidad orgánica»: in how many instances it holds |
| `ReachQuestion` — `has_main_sectors`, `others_sectors` M2M, `has_general_planning` | `ReachResponse` — `not_focalized` + M2M `sectors` | «Transversalidad sectorial»: population reach |
| `PlanQuestion` — key `(observable, order)` | `PlanResponse` — `media_plans`, `technical_plans`, `superior_plans`, `postgraduate_plans` | Counts per study-plan level |
| `SpecialQuestion` — one per observable | `SpecialResponse` — `total`, `complying` | Ad-hoc proportions |

The five typed models share the abstract `TypedResponse` and are unique per `(group_response, question)`.

Two things hang from these rows and are read only when the work touches them — the reviewer's final values (`final_*` fields, the granted value, when the IES sees them) and the answer history (`django-reversion`, one revision per status change): [rulings-and-history.md](references/rulings-and-history.md).

## Capture (API)

Three endpoints (`api/api/views/answer/`); transitions, comments and attachments go through `/flow/`. The axis is the root and the unit of send, and one read serves the capture: the `GET /axis_value/` detail carries the whole questionnaire of the axis with its answers, the global A scale, the gen denominators the B and plan counts are checked against, and `cp_capture` (the gate state) — the frontend never fetches observables one by one. `PATCH /observable_response/{id}/` sets the initial answer (its flow effect: `answer/services.py`, `set_init_value`). `PATCH /group_response/{id}/` takes only the list of the group's own type, rows keyed by `question`; it **upserts per question and never deletes by omission** (the IES captures across sessions; the shared mechanism is `api/api/views/keyed_upsert.py`, also used by gen), and saving applies the status's `on_save` (first save → `cp_filling`; editing a completed group sends it back to capture). The same endpoint takes the reviewer's `final_*` fields; each side's fields are dropped silently from the other's payload, and the IES receives ruling fields only when the rulings are visible to it ([rulings-and-history.md](references/rulings-and-history.md)).

Both PATCH return the ancestors' status after propagation (`observable_status`, `axis_status`) so the client does not reread them. Each group carries `completion` `{errors, warnings}`: `answer/group_validation.py` holds the rules per type and is also the motor hook that refuses `cp_completed`/`cp_adjusted` with errors. Where a rule depends on a gen value the IES has not declared, it warns instead of blocking. `population` (1.7) has no capturable content here: its groups are born in `cp_approved` and get neither PATCH nor review (criterion: `QuestionType.model_response is None`, not the type name).

**The answer gate** (`survey/cp_gate.py`) — this skill owns its rule. The IES captures only when the period opened answers (`Period.cp_open_at` reached, set in the admin) **and** its gen section is closed (`GeneralPackage` in `gen_finished`). Until then it sees the questionnaire but writes nothing — answers, initial boolean, transitions, attachments (the hooks that enforce it and the `cp_capture` payload: skill `flow` → permissions); direct writes get 403 with `code` `cp_not_open` / `gen_not_approved`. Test institutions skip the date, not the closed gen. Since gen never reopens, closing gen unlocks cp for good. The reviewer never writes the IES's answers — only rulings, and only in the phase (otherwise 403 `not_editable`) — and the gate does not stop its transitions. The submission deadline (`Period.cp_submission_deadline`) is not a third cause of the gate: past it, the IES still saves answers but no longer sends or resends the axis, like the gen and bp sends — the veto lives in the axis hook, and reviewers and test institutions are exempt.

Frontend surfaces and the review mode: skill `flow`, «cp: the live surfaces».

## Reach: POB-ESTÁNDAR and variants

- Standard reach (32 of 35 ReachQuestions): `has_main_sectors=True` + `others_sectors` = `STANDARD_EXTRA_SECTORS` («Población externa», «Público en general») → 13 populations = 11 `is_main` sectors + 2.
- Custom lists: `has_main_sectors=False` + full list in `others_sectors` — 1.6 (Titular / Máximo cuerpo colegiado), 1.13 (6 populations), 1.16 (4 student levels, TSU included).
- Per IES, the capture API (`ReachQuestionReadSerializer.get_sectors`) drops from the offered list every sector the IES declared absent in generales (`PopulationQuantity.is_present=False`) or marked «No aplica» (`no_apply=True`, the authorities' escape); null stays visible, and already-saved `ReachResponse.sectors` are never stripped.
- `has_general_planning` (only 1.4 and 1.9) is an **escape option** («covered by general planning»), not a population; the answer lands in `ReachResponse.not_focalized`.

## Special observables

| Observable | Shape |
|---|---|
| 1.1, 4.1, 1.15, 4.7 | No ReachQuestion; measured only via their BQuestion (instance counts) |
| 1.6 | ReachQuestion with the 2 authority roles as custom list |
| 1.12 | No Reach/BQuestion; 4 PlanQuestions (one per sub-question) |
| 1.14 | SpecialQuestion (research projects led by women) + academic-only BQuestion |
| 1.7 | Only part A here. Its sex-gender composition block is asked in Generales and stored in `PopulationQuantity`; scored via its `population` bridge row (seed key `"population": True`). See `gen-general-info` |

Academic-only BQuestions (`includes_admin=False`): 1.14, 1.15, 1.16, 2.1, 2.2 — set via `b_includes` in `seed_data/axis_N.py` (default is academic + admin).

## QuestionType and the bridge

`QuestionType` (pk `name`: `a_questions`, `reach`, `b_questions`, `plans`, `special`, `population`) is the source of truth for each block's public name, order, icon and colour — the frontend reads them from `cats.question_type`, never hardcodes them. `ObservableQuestionType` holds one row per (observable, type) that applies, with its weight. Effective weights, when the defaults apply and the two catalogs that edit them: [weights.md](references/weights.md). Real weights are pending the client; do not invent them.

## Known text errors kept on purpose (do not "fix" silently)

- 4.4: reach texts seeded verbatim with a known copy-paste error.
- 2.1/2.2: «instancias académicas» without «administrativas» (their `includes_admin=False` may change).

When the client resolves them: correct `docs/reference/cuestionario-2026-reducido.md`; the text itself is fixed from the dashboard, and `seed_data/axis_N.py` only if a fresh install must match.
