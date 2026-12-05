---
name: gen-general-info
description: The «Información base» (Generales, flow group gen) section — where each answer is stored, the Sector flags, the capture surface and the period lock. Use when building or debugging the Generales capture or its populations and authorities.
metadata:
  rules: 2026-09-05
  type: domain
  reader: both
---

# gen-general-info

The Generales section (`gen` flow group) captures institutional facts per Survey (= institution + period), before the per-observable questionnaire. Sibling skill: `cp-questionnaire`; flow statuses: `flow` skill. gen is terminal-absolute and a prerequisite for cp: the cp answer gate opens only once the `GeneralPackage` is in `gen_finished` (rule: skill `cp-questionnaire`).

## The 5 GeneralGroups and where each answer lives

Catalog: `question/seed_data/catalogs.py` (`GENERAL_GROUPS`). `GeneralGroup.order` (the model's `Meta.ordering`) fixes the instrument's order — `autoridades`, seeded last, would otherwise land at the end. `GeneralGroup.fields` is a **UI schema** (`{name, label, type}` with `type ∈ {integer, boolean}`) — the values themselves are NOT stored on the group response:

| Group | fields | Values stored in |
|---|---|---|
| `estructuras` | `academic_instances`, `admin_instances` (integer) | `GeneralQuestionResponse` rows (`value_integer`) |
| `poblaciones` | `[]` — checklist from the Sector catalog (POB-ESTÁNDAR: the `is_main` sectors + «Población externa», «Público en general») | `PopulationQuantity` rows: presence in `is_present`, plus the men/women counts |
| `autoridades` | `[]` — checklist from the Sectors with `is_authority=True` | `PopulationQuantity` |
| `planes_estudio` | `media_plans`, `technical_plans`, `superior_plans`, `postgraduate_plans` (integer) | `GeneralQuestionResponse` rows (`value_integer`), each with per-row «No aplica» |
| `forma_gobierno` | `decentralized`, `centralized` (boolean) | **Gotcha:** a single question `name=is_centralized` — the two UI options map to one `value_boolean` row; the frontend must translate |

### GeneralQuestionResponse: where scalar answers live

Every scalar answer lives in a `GeneralQuestionResponse` row per (survey, question): `value_integer` or `value_boolean` — the question's `q_type` dictates which — plus `no_apply`. The old same-named `Survey` columns are gone; `Survey.measures_non_binary` is the ONE deliberate exception, an operational column that feeds no indicator, whose toggle-cleanup rule (false → nulls `number_non_binary`) is untouched. Per-row «No aplica» is governed by `addl_config.allow_no_apply` on the `GeneralQuestion` (seeded true only for the plan questions). `GeneralQuestion.name` is not a Survey column name: it is the question's stable key (seed identity, UI error keys like `question:{name}`). `Institution.is_centralized` (catalog) never reaches the answer: the IES always answers the government question itself.

`GeneralGroupResponse` (`survey/models.py`) is the flow wrapper per (survey, group): status, `flow_events`, `flow_attachments`. It carries no answer data. Its parent `GeneralPackage` (1:1 with Survey, root of the gen flow, mirror of `GoodPracticePackage`) holds the package status and a `sent_at` stamped by its own `save()`, and vetoes the IES's transitions once the period closed (`validate_flow_transition`).

## Sector catalog flags

Four booleans (`indicator/models.py`) are enough to build the whole section; a sector with none of them is not captured here:

- `is_main=True` — the core populations (11, TSU included).
- `is_standard_extra=True` — «Población externa», «Público en general», the 2 that complete POB-ESTÁNDAR (`is_main=False`), appended to every standard ReachQuestion. Kept as explicit extras on purpose: the `is_main` sectors are exactly the composition list of 1.7.
- `is_authority=True` — the 4 authorities: «Titular de la IES», «Máximo cuerpo colegiado de toda la IES», «Titulares de instancias académicas», «Titulares de instancias administrativas». Note: «Autoridades y alto funcionariado» is NOT an authority — it is a population item of 1.13's custom list.
- `is_ies_head=True` — «Titular de la IES» only: the single-person authority, captured as «¿Mujer?» instead of a head count, so the UI singles it out from the other three.
- `needs_name` — the sector requires a free-text name when selected.

The client edits the sector catalog from the dashboard; `load_sectors` is a fresh-install seed, not a deploy step (skill `deploy-api`).

## PopulationQuantity: composition capture with a dual role

`survey.PopulationQuantity` — per (survey, sector): `is_present`, `number_men`, `number_women`, `number_non_binary`, `no_apply`, `name` (optional). `is_present` is **tri-state**: true «está presente», false an explicit «no», null a row nobody answered — never read null as «no». `no_apply` is the per-row «No aplica» of the authorities: an authority marked so is not counted. `Survey.sectors` is derived (the sectors whose row has `is_present` true) and read-only.

1. **Population visualizations** — direct men/women data per sector.
2. **Scores observable 1.7** (integración paritaria) via its `population` row in `ObservableQuestionType` (weight null → the type's `default_weight`; see `cp-questionnaire`). 1.7's sex-gender composition block was moved OUT of the observable and is asked here (autoridades + poblaciones groups); the observable keeps only its part A.

1.7's composition uses **only the `is_main` sectors** (not the 2 extras). «Titular de la IES» is captured as total 1 with `number_women` 0/1 (the «Mujer: sí/no» answer); percentages for the other authorities derive from men/women.

## Where the content is written

Everything goes in one **PATCH `/survey/{id}/`** — nested `question_responses` (the scalar rows) and nested `population_quantities` (`api/api/views/survey/serializers.py`); `sectors` does not travel. The flow wrappers accept no content and the flow travels through the generic `/flow/` endpoints. Saving from any group persists the whole section. The server refuses an IES write while the package is not in its turn, and rolls the save back if a group whose content changed is not content-editable (403 `not_editable`); the reviewer and admin paths are untouched.

Saving content of a group already marked complete or adjusted sends that group — only the one whose content changed — back to capture (the status's `on_save`); the PATCH response carries `general_group_statuses` so the client applies it. Both nested lists are **upserts that never delete by omission** (`api/api/views/keyed_upsert.py`): `population_quantities` by `(survey, sector)`, `question_responses` by `(survey, general_question)` — a row answered without counts must survive. The frontend sends every row that carries an answer (`buildPayload`): an explicit «no», a «No aplica» or a count. The server clears the counts of a row that arrives with `is_present` false or `no_apply`, and the value of a question response marked «No aplica», so no stale number survives under an answer that says it does not apply.

## Capture surface (one dual-audience component)

`GeneralGroupList` (`components/dashboard/survey/`) is the section — the Survey with its nested `general_package`, `persist()` (the PATCH), the package send and the period lock — with one `GeneralGroupPanel` per group and the per-group `General*.vue` bodies; `composables/useGeneralSurvey.js` holds the row logic and `buildPayload()` (`''` → `null`). It is **dual-audience**: it resolves role, editability (`flowStore.canEditContent(group, general_package)`) and the available transitions by itself, so the reviewer's `SurveyEditSimple` just mounts it — read-only, since the reviewer transitions and comments but does not edit content. Entry points: IES `/respuestas/[period]`, tab «Información base»; reviewer, the Survey collection «Cuestionarios de las IES» (plus a menu-less «Envíos de preguntas generales» over `GeneralPackage`).

**Period lock.** `Period.gen_submission_deadline` + `Period.is_gen_submission_closed` (the deadline day still counts as open; unlike bp there is no manual publication flag). The server computes the flag and vetoes the package send with it; the frontend reads the flag, it never recomputes it with the client clock. Content writes past the deadline are blocked only on the client: the `Survey` PATCH has no period check yet.

## Backfill after adding a GeneralGroup

After adding a GeneralGroup, existing Surveys lack its `GeneralGroupResponse` and silently miss the new group until backfilled. `load_questionnaire --sync-institutions` no longer does it (the seed lock makes it abort). The gen backfill is `resave_institutions`, which re-saves every Institution: on production it falls under the data-writing rules of `deploy-api`.
