# cp: seeding and the questionnaire gate

Detail of [SKILL.md](../SKILL.md): read it when touching a seed command or the editing of the instrument from the dashboard.

## Seeding ownership

| Command | Owns |
|---|---|
| `load_questionnaire [--sync-institutions] [--overwrite-texts]` | Hierarchy structure + order, AQuestion/AOption, BQuestion, ReachQuestion, PlanQuestion, SpecialQuestion, GeneralGroup, and the `ObservableQuestionType` rows (which types apply; never their `weight`) |
| `load_main_axis` | Only `icon`/`color`/`short_name` of Axis (visual metadata) |
| `load_sectors` | Sector catalog (incl. `is_main`, `is_authority`) |
| `migrate_initial_data` | QuestionType: `order`, `required`, model names always; `public_name`, `default_weight`, `icon`, `color` and `description` only on create |

Fresh-install order after `migrate`: `load_sectors` → `migrate_initial_data` → `load_questionnaire`. The seed is idempotent (`update_or_create` on natural keys) and **the dashboard rules over the instrument's texts**: observable `name`, `description`, `init_question`, `a_main_question`, `a_main_subtitle` and every question `text` are written only at creation (`create_defaults`); structure (`order`, flags, sectors, bridge rows) is re-asserted every run. `--overwrite-texts` restores the old behaviour for observables and questions — never for `Axis`/`Component`, which users have edited. A re-run still prunes stale AQuestion/PlanQuestion/GeneralQuestion rows with `stale.delete()`; their answers hold those FKs as `PROTECT`, so a stale question that already has answers raises `ProtectedError` and, since the whole load runs in one `transaction.atomic()`, the entire seed rolls back.

**The seed is retired on production.** `QuestionnaireSettings.seeded_at` is set, so every invocation aborts unless `--force`, and the dashboard is the only source of the instrument's structure. `--force` is a data-loss decision, not a flag: it re-asserts seed structure over whatever the client built. What a deploy may and may not run, and with which safeguards: skill `deploy-api`.

## The questionnaire gate

`QuestionnaireSettings` (`question/models.py`, single row, catalog `questionnaire_settings`, admin) holds `content_open`. **Open**: the dashboard creates and deletes questions in the five families and `ObservableQuestionType` rows, and edits the structural flags of B (`includes_academic`/`includes_admin`) and Reach (`has_main_sectors`, `others_sectors`, `has_general_planning`); creating a question assigns the next `order` and `get_or_create`s its bridge row (type resolved from `QuestionType.model_question`). **Closed**: only `text` and `weight` remain writable; POST/DELETE answer 403. The gate is `ContentGateMixin` + `ContentGatedSerializer` (`api/api/views/content_gate.py`), evaluated per request because the switch flips at runtime. **Closing is one-way from the API**: reopening is a manual act in the Django admin (Ricardo), so a closed instrument cannot be reopened by accident from the screen where it is edited. `Sector` is not under the gate. New questions are created with the text «Nueva pregunta» because `text` rejects blank.
