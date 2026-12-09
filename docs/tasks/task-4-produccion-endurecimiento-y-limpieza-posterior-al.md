---
type: task
id: task-4
title: Producción — endurecimiento y limpieza posterior al deploy
state: closed
date: 2026-08-03
owner: ai
source: ["[[2026-07-29-commits-tematicos-y-deploy-flow]]"]
---

# Producción — endurecimiento y limpieza posterior al deploy

Deuda que dejó el deploy del 29 de julio de 2026, elevada de los marcadores 🚧 del registro de esa sesión. Se trabaja en el servidor de Yeeko por SSH, que es del coordinador.

## Respaldos temporales (viene de [[task-25]])

En `api/_backups/` del servidor quedaron el volcado previo al deploy y `files_stale_jul04`, la copia parcial de la carpeta de archivos anterior al cutover `/media/`→`/files/`. Se dejaron a propósito hasta confirmar operación estable; ya pasó más de un mes. <!-- nopath: rutas del servidor -->

## Criterios de aceptación

- [x] El API en producción corre sin `DEBUG` ni CORS abierto (confirmado en producción el 2026-11-26; detalle en [[task-115]], cerrada)
- ~~No quedan respaldos temporales en el servidor: `api/_backups/` vacío o solo con lo que se decida conservar, y resuelto el destino de `api/files/`, los dos `migrate_s3_*.json` y `api/onigies` (viene de [[task-25]])~~ — se quedan: el runbook de deploy (`.claude/skills/deploy-api/SKILL.md`, «Step 1 checks tracked files only») los nombra como sobrantes esperados del clon del servidor (respaldos, archivos subidos, reportes de la migración a S3), aprobado el 8 de diciembre; Ricardo, P51: «Sí» ([[2026-12-08-sesion-deploy-de-la-dictaminacion-final]]) <!-- nopath: rutas del servidor -->
- [x] Pregunta a Ricardo: ¿se quitan de `CORS_ALLOWED_ORIGINS` de producción los dos orígenes `https://localhost:3018` y `http://localhost:3018`? Opciones: quitarlos (producción no debería aceptar al front local) o dejarlos (sirven para probar el front local contra la API de producción) — Ricardo, 2026-11-27: quitarlos, sin perderlos en desarrollo. Hecho en `api/core/settings/__init__.py`: el valor por defecto lleva el puente UNAM y Netlify, y los dos de localhost:3018 solo con `DJANGO_DEBUG=True`
- [x] Próximo deploy de `mantenimiento-grafo` (sesión del 2026-11-27, [[2026-11-27-sesion-mantenimiento-del-grafo]]): fusionar a `main` y `production`; `migrate` (`ies` 0016; `example` 0011 y `question` 0012, las dos sin SQL); el gris de «Por iniciar» según [[task-169]]; luego la casilla del CORS de abajo — entró completa con el deploy de la dictaminación final del 8 de diciembre, que corrió `migrate` y `seed_flow` ([[2026-12-08-sesion-deploy-de-la-dictaminacion-final]], [[task-218]]); su commit `0b41306` está en `production` (`278f150`), y la casilla del gris en [[task-169]] quedó cumplida con ese `seed_flow`
- [x] Tras el próximo deploy, `CORS_ALLOWED_ORIGINS` de producción es `['https://onigies.unam.mx', 'https://onigies.netlify.app']` (leído con `manage.py shell`, como el 2026-11-26); si el `.env` del servidor define `CORS_ALLOWED_ORIGINS`, el cambio no aplica y hay que quitar ahí los dos orígenes — el `.env` del servidor no define `CORS_ALLOWED_ORIGINS` (grep del coordinador del 7 de diciembre, en [[task-218]], «Estado verificado el 7 de diciembre»), así que rige el valor por defecto de `api/core/settings/__init__.py`, que con `DJANGO_DEBUG=False` son exactamente esos dos hosts; no se leyó con `manage.py shell` tras el deploy

## 2026-11-26

- **Respaldos:** el criterio sigue sin cumplirse. El servidor (código en `a0ea527`, leído por el coordinador ese día) conserva sin versionar `api/_backups/`, `api/files/`, dos `migrate_s3_*.json` y `api/onigies`. <!-- nopath: rutas del servidor -->
- **Cola de [[task-115]]:** `CORS_ALLOWED_ORIGINS` de producción incluye todavía `https://localhost:3018` y `http://localhost:3018`. Si se quedan es decisión de Ricardo (casilla de arriba).
