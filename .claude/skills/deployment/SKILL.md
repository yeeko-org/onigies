---
name: deployment
description: Where ONIGIES runs during the transition — UNAM nginx bridge, Netlify, Yeeko, the private S3 bucket — and what is left to migrate. Use when touching nginx, servers, hosting, production env vars or uploaded files.
metadata:
  rules: 2026-09-05
  type: operations
  reader: both
---

# deployment

How the ONIGIES monorepo is hosted **during the transition** from the legacy system to the new stack. This setup is temporary: it exists until the UNAM virtual machine is provisioned. The deploy procedure is skill `deploy-api`.

## Topology

```
Browser at onigies.unam.mx/dashboard
   │
   ├─ HTML + /_nuxt/  ──► nginx (UNAM) ──proxy──► onigies.netlify.app   new frontend
   │
   └─ /api/... · /files/... ───────────────────► apionigies.yeeko.org   new backend
                                                  cross-origin · token in header

onigies.unam.mx/ · /api · /admin · /media · /static
   └─► nginx (UNAM) ──► legacy Django 127.0.0.1:6000   legacy public site
```

The new dashboard is a **self-contained stack** — frontend on Netlify, API on Yeeko. The nginx bridge only forwards the frontend; it never touches the API. The dashboard behaves identically at `onigies.netlify.app` or `onigies.unam.mx` because `NUXT_API_URL` is baked into the build.

## Hosts

| Component | Runs on | Public URL |
|---|---|---|
| Legacy public site (Vue 2) | UNAM server — static `/var/www/onigies/` | `onigies.unam.mx/` |
| Legacy backend (Python 2 Django) | UNAM server — `127.0.0.1:6000` | `onigies.unam.mx/{api,admin,media,static}` |
| New dashboard (`nuxt/`) | Netlify | `onigies.netlify.app`, bridged onto `onigies.unam.mx` |
| New API (`api/`) | Yeeko server | `apionigies.yeeko.org` |

Netlify build env vars (baked at build time, so the browser always calls Yeeko):

```
NUXT_API_URL=https://apionigies.yeeko.org/api
NUXT_ADMIN_URL=https://apionigies.yeeko.org/admin
```

## The temporary nginx bridge

Lives in the UNAM server's nginx site config (e.g. `/etc/nginx/sites-available/onigies.unam.mx`). Two `location` blocks forward the dashboard's six routes and the Nuxt build assets to Netlify; the legacy `location` blocks (`/`, `/api`, `/admin`, `/media`, `/static`) stay untouched.

```nginx
# Dashboard pages → Netlify
location ~ ^/(dashboard|respuestas|login|register|forgot-password|recover-password)(/|$) {
        proxy_pass https://onigies.netlify.app;
        proxy_ssl_server_name on;
        proxy_set_header Host onigies.netlify.app;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_redirect https://onigies.netlify.app/ /;
}

# Nuxt build assets (JS/CSS) → Netlify
location /_nuxt/ {
        proxy_pass https://onigies.netlify.app;
        proxy_ssl_server_name on;
        proxy_set_header Host onigies.netlify.app;
}
```

Why the non-obvious directives:

| Directive | Reason |
|---|---|
| `Host onigies.netlify.app` | Netlify is multi-tenant and routes by `Host`. The real host returns "site not found". |
| `proxy_ssl_server_name on` | Sends SNI in the TLS handshake so Netlify serves the right certificate. |
| `location /_nuxt/` | Build assets use absolute paths; without proxying them the browser hits the legacy site and gets its `index.html`. |
| no URI after `proxy_pass` | In a regex `location`, a URI part in `proxy_pass` is a syntax error; omitting it forwards the path verbatim. |

Apply on the server: back up the site file (`sudo cp /etc/nginx/sites-available/onigies.unam.mx{,.bak}`), `sudo nginx -t`, then `sudo systemctl reload nginx` (no downtime). Rollback: restore the `.bak` and reload.

## Cross-origin API

The dashboard calls `apionigies.yeeko.org` cross-origin. CORS is an explicit allowlist (`CORS_ALLOWED_ORIGINS` in `api/core/settings/__init__.py`, overridable from the `.env`): the UNAM bridge and Netlify, plus `localhost:3018` only when `DEBUG` is on, so production never accepts the local frontend. A new frontend origin must be added there or its requests fail in the browser; `CORS_ALLOW_ALL_ORIGINS=True` reopens everything and is for dev only. Auth is a token in the `Authorization` header (`nuxt/app/plugins/api.ts`, no `withCredentials`), so CSRF never triggers.

## Uploaded files — private S3 bucket, `/files/` namespace

Production stores user uploads in the private S3 bucket `onigies-v3-temporal`, gated by `USE_S3_FILES=1` in the server `.env` — a bridge until the UNAM server, where files return to disk (`migrate_files_to_s3 --download`). `USE_S3_FILES=1` requires `AWS_STORAGE_BUCKET_NAME` and `AWS_S3_REGION_NAME` in the `.env` — the API refuses to start without them — plus `AWS_LOCATION` and the key pair. Flag off (local dev, or rollback) → local-disk behavior; the pre-migration files remain on the server disk as backup.

Downloads go through a permission-checked endpoint (`/api/flow/<app>/<model>/<pk>/attachments/<id>/download/`): 302 to an ephemeral signed URL; `?redirect=false` returns it as JSON for the authenticated frontend; `Attachment.is_public=True` opens the file to anonymous users. The open `/files/` route dies automatically when the flag is on (`core/urls.py` guards on `MEDIA_URL` containing `://`). File URLs stay **absolute** (`request.build_absolute_uri`), so the UNAM nginx is never in their path.

**Why `/files/` and not `/media/`.** The UNAM nginx routes `onigies.unam.mx/media/...` to the legacy Django, so a new-system file URL resolved against the frontend origin as `/media/...` would hit the legacy backend and 404. `MEDIA_URL = '/files/'` avoids the collision, and the prefix survives in S3 (`AWS_LOCATION=files`), so `FileField` values in the DB are storage-relative and never change between disk and bucket. With the flag off, `core/urls.py` serves `/files/` with an explicit `re_path` to `django.views.static.serve` instead of `static()`, because `static()` registers no routes when `DEBUG=False`: less efficient than an nginx `alias`, acceptable at ONIGIES's scale, and it keeps file serving out of nginx so nothing needs reconfiguring when the API moves to the UNAM VM.

## Migration roadmap

What is left to move onto UNAM infrastructure lives in the documentation graph, reference `2026-11-26-hoja-de-ruta-de-la-migracion` (`docs/reference/`); update it there as steps land.
