---
type: reference
id: 2026-11-26-hoja-de-ruta-de-la-migracion
title: Hoja de ruta de la migración a la infraestructura de la UNAM
state: current
date: 2026-11-26
related: ["[[task-100]]", "[[task-102]]", "[[task-103]]", "[[task-115]]", "[[task-185]]", "[[adr-0013]]", "[[adr-0021]]"]
---

# Hoja de ruta de la migración a la infraestructura de la UNAM

Lista viva de lo que falta para sacar el monorepo de ONIGIES del montaje temporal (frontend en Netlify detrás del nginx de la UNAM, API en el servidor de Yeeko) y llevarlo a la infraestructura de la UNAM. La topología vigente y el runbook estable viven en el skill `deployment`; esto se corrige aquí cuando un paso avanza, no se escribe otro documento.

Venía de `references/roadmap.md` dentro del skill, que se declaraba esqueleto. Al mudarlo solo se actualizó lo verificable; la revisión de fondo de la Fase 3 contra [[adr-0021]] sigue en [[task-185]].

## Fase 0 — Puente temporal (hecha)

- [x] API nueva en `apionigies.yeeko.org` (servidor de Yeeko)
- [x] Dashboard nuevo en Netlify (`onigies.netlify.app`)
- [x] El nginx del servidor de la UNAM reenvía a Netlify las seis rutas del dashboard y `/_nuxt/`
- [x] Archivos subidos servidos bajo `/files/`, en vez de `/media/`, que choca con el sitio heredado
- [x] Archivos subidos en el bucket privado de S3 `onigies-v3-temporal` (puente, `USE_S3_FILES=1`, [[adr-0013]]); la copia en el disco del servidor queda de respaldo
- [x] El cuestionario principal (cp) publicado a las IES reales

## Fase 1 — Máquina virtual de la UNAM

**Nada de esto ha empezado.** ONIGIES no ha pedido servidor a la DGTIC ni tiene interlocutor ahí; la máquina virtual y la reunión con la DGTIC que a veces aparecen en las conversaciones del proyecto son de STIG, otro proyecto del mismo cliente. Quién puede abrir el ticket: [[interlocucion-con-la-cigu]]; el paso pendiente: [[task-102]].

- [ ] Pedir la máquina virtual a la DGTIC por el área TIC de la entidad (sin pedir)
- [ ] Aprobación y entrega de la máquina virtual
- [ ] Aprovisionarla: sistema, Python, Node + pnpm, acceso a PostgreSQL, nginx
- [ ] Desplegar `api/` en ella
- [ ] Regresar los archivos a su disco (`migrate_files_to_s3 --download`, luego `USE_S3_FILES=0`) y retirar el bucket puente
- [ ] Decidir dónde vive `nuxt/` a largo plazo (máquina virtual o Netlify) — [[task-103]]
- [ ] Apuntar `NUXT_API_URL` / `NUXT_ADMIN_URL` al host definitivo del API
- [ ] Cambiar el puente de nginx por servicio directo y quitar los bloques que reenvían a Netlify

## Fase 2 — Endurecimiento

Verificado en producción el 2026-11-26 ([[task-115]]):

- [x] CORS con lista explícita `CORS_ALLOWED_ORIGINS` y `CORS_ALLOW_ALL_ORIGINS` en falso (`api/core/settings/__init__.py`)
- [x] `DEBUG` en falso en producción
- [ ] Revisar `ALLOWED_HOSTS` para el host definitivo, cuando exista

## Fase 3 — Retiro del sistema heredado

- [ ] Reconstruir el sitio público (hoy la app Vue 2 de 2017–2018)
- [ ] Lo histórico del Django heredado (Python 2): la versión anterior decía «migrar o archivar»; [[adr-0021]] decidió conectarlo por liga, no integrarlo. Cómo queda este paso lo confirma Ricardo en [[task-185]]
- [ ] Retirar el Django heredado (`127.0.0.1:6000`) y `/var/www/onigies/`

## Decisiones abiertas

- Casa definitiva de la app Nuxt: máquina virtual de la UNAM, o Netlify con un puente permanente.
- Dominios: mantener `apionigies.yeeko.org` o mover el API bajo `onigies.unam.mx`.
