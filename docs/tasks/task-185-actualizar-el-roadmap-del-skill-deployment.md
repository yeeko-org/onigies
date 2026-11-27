---
type: task
id: task-185
title: "Hoja de ruta de la migración: la Fase 3 contra adr-0021"
state: open
date: 2026-09-28
owner: ricardo
related: ["[[adr-0021]]", "[[task-100]]", "[[2026-09-28-panorama-onigies]]"]
---

# Hoja de ruta de la migración: la Fase 3 contra adr-0021

Hallazgo del panorama del 2026-09-28. La Fase 3 del roadmap (entonces ~~.claude/skills/deployment/references/roadmap.md~~, hoy [[2026-11-26-hoja-de-ruta-de-la-migracion]]) decía «Migrate or archive data from the legacy Python 2 Django», pero [[adr-0021]] (2026-09-25) decidió que lo histórico del ONIGIES original se conecta por liga y no se integra. Además el roadmap no se toca desde el 2026-09-11 y no refleja que el cuestionario principal está en producción desde el 25 de septiembre. Es una edición del harness del proyecto: se describe y aterriza con el ok de Ricardo.

## Criterios de aceptación

- [ ] Pregunta a Ricardo: ¿la Fase 3 de la hoja de ruta queda como «lo histórico del ONIGIES original se conecta por liga, no se migra» ([[adr-0021]]), o hay una excepción que deba nombrar? Con su respuesta se corrige la reference [[2026-11-26-hoja-de-ruta-de-la-migracion]], que ya no es harness del proyecto sino un nodo del grafo — Ricardo, 2026-11-27: «Es complejo, no simple de resolver, no respondo ahora»; queda abierta
- [x] El roadmap refleja cp en producción y el estado real de la Fase 1 (nada iniciado con la DGTIC) — la hoja de ruta salió del skill a la reference [[2026-11-26-hoja-de-ruta-de-la-migracion]] el 2026-11-26 y ya lo dice («El cuestionario principal (cp) publicado a las IES reales» marcado; «Nada de esto ha empezado» en la Fase 1); verificado el 2026-11-27
- [x] La contradicción DEBUG/CORS entre task-4 y task-115 queda resuelta en el mismo pase, leyendo el `.env` del servidor — resuelta el 2026-11-26 por la lectura de producción del coordinador: `DJANGO_DEBUG=False` y CORS en lista explícita; tenía razón [[task-4]] ([[task-115]], cerrada)
