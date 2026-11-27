---
type: task
id: task-115
title: "Endurecimiento del servidor actual: DEBUG y CORS"
state: closed
date: 2026-08-11
owner: ai
parent: "[[task-4]]"
source: ["[[2026-08-11-reunion-con-ruben-sobre-la-informacion-base]]"]
related: ["[[task-100]]"]
---

# Endurecimiento del servidor actual: DEBUG y CORS

Rescate de dos puntos que hasta hoy solo vivían en el roadmap del skill `deployment`, en su fase de endurecimiento, sin task que los reclamara. **Aplican al servidor de hoy**, antes y con independencia de la migración a la UNAM ([[task-100]]): no hay razón para esperar a mudarse para cerrarlos, y sí para no esperar — la sección de información base se abre a las IES esta semana.

- **CORS:** la configuración de producción acepta cualquier origen. Hay que sustituirlo por una lista explícita de orígenes permitidos, ahora que la topología está estable: el frontend en Netlify puenteado sobre el dominio de la UNAM, y el API en el servidor de Yeeko.
- **DEBUG:** producción corre hoy con el modo de depuración encendido. Apagarlo, y revisar de paso la lista de hosts permitidos.

**Ejecutar después del jueves 13.** Aunque sea independiente de la migración, apagar el modo de depuración en producción es de los cambios que rompen cosas en silencio, y el jueves se abre la sección de información base a todas las IES. No se arriesga la ventana de apertura por un endurecimiento que puede esperar unos días.

Al apagar el modo de depuración conviene verificar que los archivos subidos se siguen sirviendo. La ruta de los archivos se declaró explícita justamente para sobrevivir a este cambio, pero es lo primero que hay que comprobar después de tocarlo.

## Criterios de aceptación

- [x] Producción corre con el modo de depuración apagado — `settings.DEBUG` es `False` (`.env`: `DJANGO_DEBUG=False`), leído en producción el 2026-11-26 por el coordinador (solo lectura, SSH y `manage.py shell`)
- [x] CORS usa una lista explícita de orígenes permitidos, no el comodín — `CORS_ALLOW_ALL_ORIGINS` es `False` y `CORS_ALLOWED_ORIGINS` lista onigies.unam.mx, onigies.netlify.app y localhost:3018 por https y http, leído en producción el 2026-11-26 por el coordinador (solo lectura, SSH y `manage.py shell`)
- [x] La lista de hosts permitidos está revisada para el host de producción — `ALLOWED_HOSTS` es `['apionigies.yeeko.org']`, leído en producción el 2026-11-26 por el coordinador (solo lectura, SSH y `manage.py shell`)
- [ ] ~~Los archivos subidos se siguen sirviendo tras el cambio~~ — sin objeto tal como está escrito: los archivos se sirven desde S3 ([[adr-0013]], migración del 2026-08-12) y no desde Django, así que el modo de depuración no interviene en servirlos

## 2026-11-26

La premisa de esta task ya no es cierta: producción corre sin modo de depuración y con CORS en lista explícita (lectura del coordinador de ese día, en los criterios). La contradicción que el panorama del 2026-09-28 ([[2026-09-28-panorama-onigies]]) había detectado entre esta task y [[task-4]] se resuelve a favor de [[task-4]]. La cola —si los dos orígenes de localhost:3018 se quedan en la lista de producción— pasa a [[task-4]].
