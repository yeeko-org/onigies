# ONIGIES monorepo

National observatory on gender equality in Mexican higher-education institutions (IES). This monorepo is the active rewrite of a system first built in 2017–2018.

| Directory | Stack | Port |
|-----------|-------|------|
| `api/` | Django REST Framework | 8018 |
| `nuxt/` | Nuxt 4 + Vuetify 3 | 3018 |
| `docs/` | process documentation (`documenter` skill) | — |
| `design-system/` | brand handoff bundle: palette, type, UI kits | — |

Each subproject has its own `CLAUDE.md` with stack-specific conventions. Tests — levels, commands, fixtures and credentials: `api/TESTING.md` and `nuxt/TESTING.md`.

`docs/` follows the `documenter` scheme. A pre-commit hook (`.githooks/`) validates it; new clones need `git config core.hooksPath .githooks`.

## Context

The original ONIGIES (Python 2 + Vue 2) still serves the public site and is **not** in this repo. This monorepo is the new system — the `api/` backend plus the `nuxt/` authenticated app (dashboard + IES survey flows). The legacy public site stays live until it is rebuilt.

Both systems have a Django admin, with separate databases and accounts: `onigies.unam.mx/admin` is the legacy one, `apionigies.yeeko.org/admin` the new one. Ricardo has an account in each, with different data; when he speaks of «the admin» or of his account, confirm which system before reasoning about it.

STIG (`~/dev/unam/stig`) is a sister project for the same client (CIGU) but a fully independent system: separate repo, servers, tickets with Cómputo UNAM and roadmap. Nothing said about one applies to the other.

The new dashboard owns six routes (`/dashboard`, `/respuestas`, `/login`, `/register`, `/forgot-password`, `/recover-password`); everything else under `onigies.unam.mx` is still the legacy public site. Deployment topology — currently a temporary nginx bridge to Netlify — lives in the `deployment` skill.

## Domain and language conventions

- **Client**: CIGU — Coordinación para la Igualdad de Género de la UNAM. Rubén (also «Rubí» in older docs) belongs to its structure and leads ONIGIES there. Rubén is non-binary: any gendered word addressing or describing Rubén takes the «-e» form («Estimade maestre Rubén Hernández:»), in documents and in prose alike.
- **Who decides**: the methodology formally belongs to ANUIES; CIGU took the project on, so in practice Rubén alone makes many methodological and operational decisions. Attribute decisions to Rubén, not to «the CIGU».
- **«sexo-género»** (hyphenated, as Rubén standardized it), never «sexo y género» nor just «sexo», in base/general questions and legends.
- **Column order: Mujeres before Hombres**, everywhere (tables, forms, exports).
- **UI wording: «De prueba»**, never «test», for test institutions and related labels.
- **Operational matters between Rubén and the IES** (review pace, per-section deadlines) stay outside the platform and are not recorded in the graph.

## Budget

Never a reason to cut scope or to ask before building; Ricardo absorbs what Rubén cannot fund.

## Modules and skills

Load the skill before touching its module.

| Module | Skill | Backend | Frontend |
|---|---|---|---|
| Validation flow: statuses, turns, comments, attachments, admin valve | `flow` | `flow/` | `components/dashboard/flow/`, `store/flow.js` |
| Questionnaire per observable (cp) | `cp-questionnaire` | `question/`, `indicator/`, `answer/` | `components/dashboard/answer/`, `utils/cp_capture.js` |
| Información base (gen) | `gen-general-info` | `survey/` | `components/dashboard/survey/` |
| Buenas prácticas (bp) review | `bp-validation-ux` | `example/` | `components/dashboard/example/` |
| Dashboard collections, catalogs, filters | `dashboard-collections`, `manage-collections` | `ps_schema/`, `*/catalog_schema.py` | `components/dashboard/common/`, `composables/cats.js` |
| Email | `send-mail` | `email_send/` | — |
| Toasts | `snackbar` | — | `store/dash.js` |
| E2E tests | `playwright-e2e` | — | `e2e/` |
| Hosting and deploy | `deployment`, `deploy-api` | server, Netlify, nginx | — |
