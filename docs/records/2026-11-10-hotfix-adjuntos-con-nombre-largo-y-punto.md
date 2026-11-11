---
type: record
id: 2026-11-10-hotfix-adjuntos-con-nombre-largo-y-punto
title: "Hotfix en producción: adjuntos con nombre largo y punto interno ya no truenan con 400"
date: 2026-11-10
---

# Hotfix en producción: adjuntos con nombre largo y punto interno

## Síntoma

La UASLP reportó a Rubén que en «Evidencia probatoria» de un componente del eje 2 subió dos archivos y, a partir del tercero, cualquier archivo (pdf, Word u otro) mostraba en rojo la página HTML cruda de Django «Bad Request (400)».

## Causa

`Attachment.file` (`api/flow/models.py`) tenía el `max_length` por defecto de Django, 100 caracteres. La ruta de un adjunto de cp es `attachments/<siglas>/<periodo>_<eje>/observable_<n>/<nombre>`; la carpeta ocupa unos 47. Cuando la ruta pasa del tope, Django recorta solo lo anterior al **primer punto** del nombre (toma todo lo demás como extensión). La UASLP nombra sus archivos con el número de sección —`Inclusión_2.5_Luminarias_y_otros_servicios.pdf`—, así que no queda nada que recortar y Django lanza `SuspiciousFileOperation`, que sale como el 400 en HTML. Falla antes de escribir fila o archivo.

El segundo archivo pasó porque cupo justo (47 + 46 = 93). «A partir del tercero» fue casualidad: no hay límite de cantidad; cuatro subidas cortas seguidas al mismo grupo dan 201. Se reprodujo con el test client: el mismo nombre largo da 400 con punto interno y 201 sin él.

## Corrección

Commit `a0ea527` (rama `fix-attachment-long-names`, fast-forward a `main`):

- `fit_upload_path` en `api/flow/upload_paths.py`: los puntos internos del nombre pasan a `_`, se conserva solo la última extensión y la raíz se recorta para que la ruta quepa. `resolve_upload_path` la aplica a todos los targets.
- `Attachment.file` sube a `max_length=255` (migración `flow.0010_attachment_file_max_length`, solo `AlterField`).
- Suite del API: 209 pruebas en verde.

Ricardo eligió las dos medidas juntas (margen de 255 más la limpieza que garantiza que no truene).

## Deploy

- `git push origin main:production` (`a0ea527`); el frontend no cambia, así que el build de Netlify es inocuo.
- En Yeeko: respaldo en el servidor `api/_backups/pre-attachment-maxlen-20261110.dump` <!-- nopath --> (pg_dump -Fc, ~900 KB), `git pull`, `migrate` aplicó `flow.0010` sin incidentes, `makemigrations --check` «No changes detected», `supervisorctl restart apionigies`.
- Smoke: `/api/catalogs/all/` y `/api/` 200; URL firmada de S3 de un adjunto existente 200; `max_length` en el modelo de producción = 255; `fit_upload_path` con un nombre de UASLP de 2.8 produce una ruta de 140 caracteres que `get_available_name` acepta. Python de producción: 3.13.
- El check de drift del runbook (`git diff --stat … -- '*/migrations/'`) volvió a no listar la migración nueva, aunque estaba en el commit: es el pathspec roto de [[task-149]].

Mientras no se probara en producción, la salida para la IES era renombrar los archivos sin puntos o con nombres más cortos.

## Lo que Ricardo dejó para después («no ahora»)

- El snackbar muestra tal cual una respuesta de texto (`nuxt/app/composables/useApiError.js`), por eso apareció el HTML crudo; la propuesta es un mensaje genérico con el código cuando la respuesta sea HTML. Misma familia que [[task-158]].
- Una prueba de regresión (subida a `groupresponse` con nombre largo y punto interno, esperar 201), que iría en [[task-94]].
