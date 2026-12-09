---
type: decision
id: adr-0023
title: "La válvula de admin es la única salida de un terminal: adr-0002 sigue para el flujo normal"
state: accepted
date: 2026-10-02
origin: ricardo
deliberation: dialogued
rationale: recorded
source: ["[[2026-10-02-comentarios-editables-y-valvula-de-admin]]"]
affects: ["api/flow/seed.py", "api/flow/services.py", "api/flow/entry_rules.py", "api/flow/views.py", "api/flow/urls.py", "api/flow/permissions.py", "nuxt/app/composables/useFlowActions.js", "nuxt/app/store/auth.js"]
related: ["[[adr-0002]]", "[[adr-0019]]"]
---

# La válvula de admin es la única salida de un terminal: adr-0002 sigue para el flujo normal

## Contexto y planteamiento del problema

[[adr-0002]] dejó sin transiciones de salida a `gen_approved`, `gen_finished`, `bp_finished`, `bp_rejected` y `bp_for_ruling`, y anotó como consecuencia mala que «un error detectado después de aprobar no tiene camino por la interfaz». Ese camino hacía falta: una revisora devuelve un grupo gen sin devolver el paquete ([[task-58]]) y el grupo queda en rol IES bajo una raíz que sigue en turno revisor; una práctica marcada «recibida para dictamen» por error no vuelve; y el motor, que solo mira el rol del status propio y `next_statuses`, no deja que nadie, staff incluido, lo corrija. Hoy eso es intervención manual en la base.

Ricardo pidió el 2026-10-02 que los usuarios admin puedan llevar un hijo o nieto a cualquier status que la revisión puede establecer, desde cualquier origen, terminales incluidos, mientras la raíz esté del lado de la revisión ([[2026-10-02-comentarios-editables-y-valvula-de-admin]]).

## Criterios de decisión

- Que el flujo normal no cambie: lo que [[adr-0002]] protege (que un aprobado signifique algo firme) sigue valiendo para toda revisora.
- Que el error tenga un camino por la interfaz sin tocar la base.
- Que quien lo use sepa que está fuera del flujo y lo deje escrito.

## Opciones consideradas

- **Solo saltar el rol propio del hijo, conservando `next_statuses`** — desde `gen_need_changes` los destinos son los de la IES, así que no resuelve el caso de [[task-58]].
- **Cualquier destino que establece la revisión, desde cualquier origen no terminal** — respeta [[adr-0002]] a la letra, pero deja sin salida justo los errores sobre terminales (`bp_for_ruling`, `gen_approved`).
- **Cualquier destino que establece la revisión, desde cualquier origen, terminales incluidos, solo para admin y con confirmación explícita** — la elegida.

## Resultado

Se eligió la tercera. Es una válvula, no una transición: no se agrega a `NEXT_STATUSES`, no la ve una revisora y no aparece en el menú de transiciones. Sus límites:

- Solo usuarios con `User.is_admin` (`is_superuser or is_staff`); el frontend lo decide por un getter `is_admin` del store, nunca por `is_staff` en un componente ([[2026-09-28-revisoras-sin-is-staff-en-generales]]).
- Solo hijos y nietos, nunca la raíz, y solo mientras la raíz tenga rol reviewer; en `cp` la raíz es el eje (`AxisValue`), no la encuesta.
- Destinos: los que la revisión establece (destinos de sus transiciones en `NEXT_STATUSES`) más los status de rol `reviewer` del grupo, para deshacer y devolverle el turno; nunca un status de rol IES; y **nunca un destino legal desde el status actual** (ni el actual mismo): para eso está el menú normal, y así todo evento de la válvula queda fuera del grafo por construcción, que es lo que la marca necesita (añadido el 2026-10-02 tras la pasada en navegador). Salta el rol propio del hijo; conserva la regla de hijos y la propagación. (Destinos y reglas de entrada: ver «Corrección y dos decisiones (2026-12-08)», abajo.)
- Comentario obligatorio, que queda en el timeline. No hay columna nueva: un evento cuyo destino no está entre los siguientes legales de su origen y que trae comentario es, por definición, un cambio administrativo, y así se pinta («Cambio administrativo»), visible por igual para la IES y la revisión. El motivo no se borra nunca y solo lo corrige `is_admin`: quien no pudo hacer el cambio no cambia su explicación.
- Endpoint propio (`admin-transitions/`), para que el de transiciones normales no cambie.

[[adr-0002]] no se reemplaza: sigue gobernando el flujo normal y la seed. Este ADR es su única excepción.

**Corrección y dos decisiones (2026-12-08).** El «nunca un status de rol IES» de los destinos no fue cierto nunca: la válvula ofrece los status de rol IES que la revisión establece —`cp_need_changes`, `cp_approved`, `cp_ruled`, `cp_partial_approved`, `bp_need_changes`, `gen_need_changes` y los demás destinos de transiciones que salen de un status de rol reviewer—; lo que nunca ofrece es un status que solo pone la IES. Ese día Ricardo tomó dos decisiones sobre la válvula, a partir de los hallazgos del auditor de `flow` ([[2026-12-08-sesion-deploy-de-la-dictaminacion-final]]):

- **La válvula exige las revisiones de «Dictaminar».** Ricardo: «Sí hagamos la corrección para que pase también por las válvulas», confirmado con «P52. Sí». La válvula sigue saltando las reglas de entrada que ordenan el flujo, pero corre las que dicen qué es el destino (`EVERY_DOOR_RULES` en `api/flow/entry_rules.py`: `group_ruling_ready` y `has_ruled_child`), de modo que nada llega a «Resuelto por dictamen» sin un dictamen completo y dentro de los topes, o sin un hijo resuelto por dictamen. Así se cumple lo que [[adr-0044]] ya decía de las dos salidas de la fase, «por cualquier puerta (menú o válvula de administración)».
- **«Reajuste solicitado» deja de ser destino.** Ricardo: «P46. Opción 1». Los status que se propagan hacia arriba (`propagates_up`; en el catálogo de hoy, el único que era destino es `cp_voluntary_readjust`) quedan fuera de los destinos: los pone la IES con su propia acción y suben hasta la raíz, que la válvula nunca mueve, así que por ella llegarían como una petición que la IES no hizo. Descartada la opción 2: que ningún movimiento de la válvula se propague hacia arriba, más general pero cambia la válvula para todos los status que se propagan.

Código en `f50d70c` (`admin_target_names` y `validate_admin_transition` en `api/flow/services.py`), rama `valvula-reglas-de-entrada`, sin desplegar al escribir esto.

### Consecuencias

- **Bueno:** el error de revisión tiene salida sin tocar la base, y queda en la bitácora con su razón.
- **Neutro:** la válvula no puede reabrir un grupo gen sobre el que el cuestionario principal ya construyó: cp abre solo con el paquete en `gen_finished`, terminal y de nadie, y la válvula exige la raíz en turno revisor. El diálogo lleva solo la advertencia general y el motivo obligatorio (D3, 2026-10-02; la línea específica para `gen` que se había añadido por P25 se retiró).
- **Malo:** `is_staff` gana por primera vez un poder propio en el flujo; hay que mantener la distinción `is_reviewer` / `is_admin` limpia y probada ([[task-189]]).

### Cómo se comprueba

En `api/flow/seed.py` ningún terminal aparece como origen en `NEXT_STATUSES` (igual que hoy). El endpoint de transiciones normales rechaza con 400 un destino fuera del grafo para cualquier usuario; `admin-transitions/` lo acepta solo con `is_admin`, comentario y raíz en rol reviewer, y rechaza con 400 un destino que ya es legal desde el origen.

## Más información

[[2026-10-02-comentarios-editables-y-valvula-de-admin]], [[task-58]], [[task-87]], [[task-71]].
