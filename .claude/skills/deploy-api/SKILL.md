---
name: deploy-api
metadata:
  rules: 2026-09-05
  type: operations
  reader: both
description: "Deploy ONIGIES to production — the API on the Yeeko server and the Nuxt build on Netlify. Use when deploying, running migrations or data commands on the server, or when a deploy breaks or never publishes."
---

# deploy-api

Runbook for deploying `api/` to production (`apionigies.yeeko.org`, Yeeko server). Topology and hosting live in the `deployment` skill; this skill is the procedure.

## Branch discipline

`production` is always **strictly behind `main`** and only advances with `git merge --ff-only` (never cherry-picks) — see `docs/decisions/adr-0001-flow-primero-fast-forward.md`. Commits meant for production go first on `main`; the fast-forward point is the last of them.

When the working tree has uncommitted changes you don't want to carry (another session's work in progress, for instance), skip the checkout: `git push origin main:production` fast-forwards the remote directly, then `git branch -f production origin/production` realigns the local branch.

**A model change and its migration must land in the same commit.** A field committed without its migration poisons every later commit as a deploy target until the migration lands (see incident below).

## Pre-deploy checklist (local)

1. `pytest` green on the ref to deploy.
2. **Migration-drift check** — for the range being deployed:

   ```bash
   git diff --stat <deployed-ref>..<target-ref> -- '*/models.py' '*/migrations/*'
   ```

   The trailing `*` matters: `'*/migrations/'` matches no migration file, so the check would look clean with migrations missing from the list. Any `models.py` change without an accompanying migration in the same range is a stop-the-line signal. Do NOT trust local `pytest` or `makemigrations --check` run from the working tree for this: they see migration files on disk even when those files sit on the wrong side of the branch cut. `<target-ref>` is the branch being deployed, not local `main` before its fast-forward: until then `main` may lack the new migrations and the diff reads clean.

   > **Incident 2026-07-29:** `Observable.reach_instances_question` was committed in June without its migration; the migration arrived a month later in a commit excluded from production. The deploy passed pytest and a root-URL smoke test, then every endpoint touching `Observable` returned 500 (`UndefinedColumn`). See `docs/records/2026-07-29-incidente-500-migracion-faltante.md`.

3. **Amended-migration check** — if the range being deployed *modifies* an existing migration file instead of adding a new one, verify on the server that it has not already run:

   ```bash
   psql ... -c "SELECT app, name FROM django_migrations WHERE app='survey';"
   ```

   A migration already recorded there will **not** re-run: the amended operations never touch the schema, `migrate` says nothing and `makemigrations --check` still reports "No changes detected" (it compares models against migration *files*, not against the database). The schema diverges in silence — old columns still alive, new fields missing. Amending is only safe while nothing is deployed; if the row is already there, the fix is manual DDL or a follow-up migration, and it is decided with Ricardo before touching anything.

4. If the frontend also changes: push order matters. Pushing `production` triggers the Netlify build (~2-3 min). Safe direction is **new API + old frontend**; if the skew window matters, lock publishing in the Netlify UI (Deploys → "Lock to stop auto publishing"), deploy the API, then unlock. When the change breaks in **both** directions (frontend and API each need the other's new version), no order is safe — accept the window and minimize it: push, then run the server runbook immediately in one continuous sequence (~6 min achieved on 2026-08-12). Before pushing, run the local emulation of the Netlify build (see [Frontend build on Netlify](#frontend-build-on-netlify)) — a failed Netlify build leaves production on the old frontend with no signal other than an unchanged build id.

## Data-writing management commands

Any command in the deploy plan that writes rows (seeds included, migrations aside) requires the following, **written in the deploy's task before the command runs**. Ricardo does not approve each command: the written inventory and expected counts are the check.

1. **Write inventory** — enumerate every model.column the command writes, read from its code, not from its docstring or from what a past record says about it. The task carries the full inventory, never just the one risk currently under discussion. A written safety claim («idempotente, re-ejecutable») is a snapshot with an expiry condition: it must be re-verified against today's code, not cited.
2. **Pre/post data probe** — grouped counts over the affected columns (`SELECT <col>, COUNT(*) ... GROUP BY <col>`) taken before the run, with the expected after-counts written down in advance, and compared after. A number in the output means nothing without a prior expectation — that is how a damage fingerprint reads as success.
3. **Re-runnable commands follow the `repair_preliminary_groups` pattern** (`api/answer/management/commands/repair_preliminary_groups.py`): dry-run by default, explicit `--apply`, `--user` required with `--apply` so every write is signed, filters that only touch what is not repaired yet (a second run finds nothing to move). Never an unconditional write from a source that stopped being authoritative.

> **Incident 2026-08-12:** re-running `migrate_flow_data` (retired since) silently reset 179 advanced flow statuses to their frozen legacy values — no FlowEvents, smoke all green. The deploy decision had assessed only comment resurrection; the status branch was never enumerated. Its own output carried the fingerprint («1 reconciliación bp_draft → bp_completed») and was read as success. See `docs/records/2026-08-12-incidente-migrate-flow-data.md`.

## The questionnaire seed is retired

Since `adr-0015` `load_questionnaire` is a one-shot and it already ran on production (2026-09-10): `QuestionnaireSettings.seeded_at` is set and every invocation aborts unless `--force`. The dashboard is the sole source of the instrument. Never pass `--force` on production without a fresh dump in `~/databases/` and Ricardo's explicit yes: it re-asserts seed structure over what the client built from the dashboard and prunes their extra AQuestion/PlanQuestion rows.

## Server runbook

SSH: `ssh -o IdentityAgent=none -o IdentitiesOnly=yes -i ~/.ssh/servers/yeeko.pem ubuntu@api.yeeko.org` (without `IdentityAgent=none` the session hangs on the local ssh-agent; a local `git fetch` that hangs the same way takes `GIT_SSH_COMMAND="ssh -o IdentityAgent=none"`) — repo at `~/unam/onigies`, venv at `api/venv`, passwordless sudo.

```bash
cd ~/unam/onigies && git status --short --untracked-files=no   # 1. tracked tree must be clean
cd api && mkdir -p _backups                 # 2. backup before schema changes
# pg_dump -Fc with the .env creds: DATABASE_NAME, DATABASE_USER,
# DATABASE_PASSWORD, DATABASE_HOST, DATABASE_PORT (lines carry \r — read them
# with tr -d '\r'; pg_dump comes from postgresql-client, installed from PGDG),
# or take an RDS snapshot instead for big changes
git pull origin production                  # 3. bring the code
venv/bin/pip install -r requirements.txt    # 4. only if requirements changed
venv/bin/python manage.py migrate           # 5. schema
venv/bin/python manage.py makemigrations --check --dry-run   # 6. MUST say "No changes detected" — if not, do NOT reload; a model shipped without its migration
# 7. idempotent seeds if their source changed: seed_flow (overwrites admin
#    edits of the catalog: skill `flow`), migrate_ps_schemas.
#    load_questionnaire is retired (see above): the dashboard owns the
#    instrument, so a seed_data/ change no longer reaches production.
#    load_sectors is NOT part of a deploy either: the client edits the sector
#    catalog from the dashboard and the seed renumbers `order` on every run;
#    a sector change reaches production through the dashboard or a one-off
#    command (add_tsu_sector is the instance to copy).
#    migrate_initial_data is NOT part of a deploy: it only runs InitPeriod,
#    InitFeatures and InitQuestionTypes, and what it seeds for QuestionType
#    already travels in migrations.
#    provision_cp_responses (dry-run, then --apply) is the re-runnable backfill
#    of the eager cp tree: it only bulk_creates missing ObservableResponse and
#    GroupResponse rows (no signals, never updates). Prefer it over
#    resave_institutions, which re-saves every institution and creates any
#    missing eager structure (surveys, packages, gen responses) unasked.
sudo supervisorctl restart apionigies       # 8. reload (brief downtime, seconds)
```

Step 1 checks tracked files only: the server clone always carries untracked paths (backups, uploaded files, S3 migration reports).

Reload gotchas (multi-tenant box, ~20 client apps under one supervisord):
- Reload right after `migrate` and the seeds, before any one-off data command (repairs, history snapshots): until the reload, the old workers serve on the migrated schema. On 2026-12-08 that window lasted about two minutes and returned two 500s. See `docs/records/2026-12-08-sesion-deploy-de-la-dictaminacion-final.md`.
- `supervisorctl` needs **sudo** (plain `supervisorctl` fails with `Permission denied` — do not misread it as a missing socket).
- Zero-downtime alternative to restart: `sudo kill -HUP $(pgrep -f "unam/onigies/api/venv/bin/gunicorn" -P $(pgrep -x supervisord))` — reloads workers in place (the master also runs as root).
- **Never** `systemctl restart supervisor` or `supervisorctl stop/restart all` — it takes every client app down. Only ever touch `apionigies` (port `6018`; the old `[program:onigies]` on `:6005` with venv `~/env/onigies` is NOT this app — this app's venv is `~/unam/onigies/api/venv`).

## Post-deploy smoke

Hit endpoints that exercise real models:

| Check | Expect |
|---|---|
| `curl https://apionigies.yeeko.org/api/catalogs/all/` | 200 — touches most catalog models; this is the endpoint that exposed the 2026-07-29 incident |
| `curl https://apionigies.yeeko.org/api/` | 200 |
| Anonymous GET on a real private attachment's download endpoint (`/api/flow/<app>/<model>/<pk>/attachments/<id>/download/`) | 404 (existence hidden) |
| From `manage.py shell`: `Attachment.objects.exclude(file="").first().file.url` fetched with urllib | 200 — proves S3 signing works end-to-end (with `USE_S3_FILES=0`, the old `/files/<name>` → 200 check applies instead) |
| `tail ~/unam/logs/onigies_api/error.log` | no new tracebacks |
| `sudo grep onigies /var/log/nginx/access.log`, lines with a 5xx status from the `migrate` time on (the log is shared by every client app on the box) | none — Django request 500s never reach gunicorn's `error.log` (the project sets no `LOGGING`) |
| Manual: login on the dashboard, open /respuestas and a BP package | works |
| Manual (from the cp release on): as reviewer, «Ejes del cuestionario» lists and opens an axis; as a test IES (`is_test`), /respuestas shows the cp questionnaire with the gate message while `cp_open_at` is empty | works |

Old workers keep serving during the HUP handoff, so a failed smoke means the new code is bad, not a mid-restart blip — fix forward or `git checkout <previous-ref>` + HUP to roll back.

## Frontend build on Netlify

Netlify builds `nuxt/` on every push to `production` (base `nuxt/`, publish `nuxt/dist`, `NODE_ENV=production`). It runs `nuxt build`, **not** `nuxt generate`: Nitro auto-selects the `netlify` preset, which writes to `dist/`. Topology, env vars and the nginx bridge live in the `deployment` skill; this section is the procedure and its failure modes.

**Dependencies are locked with `nuxt/pnpm-lock.yaml`** (versioned since 2026-09-04, with a `!nuxt/pnpm-lock.yaml` exception under the root `.gitignore`'s `*-lock.yaml` rule). Netlify picks pnpm because the lockfile is there; keep it current — after any `pnpm add`/`update`, the lockfile goes in the same commit as `package.json`.

> **Incident 2026-09-04:** with no lockfile in the repo, Netlify resolved the tree from scratch with npm on every build. A transitive release published between deploys made npm 10.9.8 crash during install (`Cannot read properties of null (reading 'edgesOut')`, an npm arborist bug in peer-set resolution under `nuxt`), with and without Netlify's cache. Nothing in the commit touched `package.json`; the same command failed locally from `package.json` alone. Versioning the pnpm lockfile fixed it in one build.

**Emulate the Netlify build locally before pushing** — `nuxt dev` proves nothing about a production build:

```bash
cd nuxt && rm -rf dist .output && NODE_ENV=production NITRO_PRESET=netlify pnpm run build
ls dist/_nuxt | wc -l        # chunks present
rm -rf .netlify              # the preset drops a scratch dir; don't commit it
```

`pnpm run generate` currently fails at prerender of `/` (`vue/index.mjs does not provide an export named 'default'`, seen 2026-09-04). It is not the Netlify path, so it doesn't block deploys — but it means the build command must stay `nuxt build` until that is fixed.

**Verify publication by build id, not by clock.** Netlify has no webhook back to us; the only signal is the Nuxt app manifest:

```bash
curl -s https://onigies.netlify.app/_nuxt/builds/latest.json   # {"id": ..., "timestamp": ms}
curl -s https://onigies.unam.mx/_nuxt/builds/latest.json       # same id ⇒ the UNAM proxy serves it too
```

Note the id before pushing; a deploy that failed leaves the old id in place with no other trace. Confirming a specific change by grepping `/_nuxt/*.js` only works if you follow the entry chunk's imports — layout and page chunks are lazy and never appear in the HTML.

**When the build fails**, the Netlify log (Deploys → the failed deploy) is the only source; Ricardo pastes it. "Retry" reuses the cache; "Clear cache and retry deploy" is the honest retry. If it fails clean too, reproduce locally from a bare `package.json` + lockfile in a temp dir before touching code.

The server `.env` also carries the S3 storage block the API needs to start: skill `deployment`, «Uploaded files».
