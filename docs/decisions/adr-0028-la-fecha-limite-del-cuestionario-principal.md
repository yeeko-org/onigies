---
type: decision
id: adr-0028
title: La fecha límite del cuestionario principal vive en el periodo y solo veta el envío y el reenvío del eje
state: accepted
date: 2026-11-27
origin: ricardo
deliberation: dialogued
rationale: recorded
source: ["[[2026-11-27-sesion-mantenimiento-del-grafo]]"]
affects: ["api/ies/models.py", "api/ies/admin.py", "api/ies/migrations/0016_period_cp_submission_deadline.py", "api/survey/models.py", "api/api/views/ies/serializers.py", "api/flow/tests/test_period_lock.py"]
related: ["[[task-169]]", "[[task-175]]", "[[task-208]]", "[[task-75]]"]
---

# La fecha límite del cuestionario principal vive en el periodo y solo veta el envío y el reenvío del eje

## Contexto y planteamiento del problema

Generales y buenas prácticas tienen cada uno su fecha límite en `Period` y su cierre por periodo; el cuestionario principal (cp) no tenía ninguna. En la ronda de decisiones de una línea del 2026-11-27 el coordinador recomendó no agregarla «hasta que Rubén la pida». Ricardo fue en contra de la recomendación: «D2: sí se agrega de una vez, aunque eso implique una migración». Con el campo ya creado, quedó por decidir cómo bloquea, porque el código ofrecía dos lugares con efectos distintos.

## Criterios de decisión

- Que la IES pueda seguir guardando respuestas pasada la fecha: el primer guardado promueve el eje a «en captura» y bloquearlo rompería la captura.
- Simetría con Generales y buenas prácticas, que la revisora ya conoce.
- Que la revisión y las instituciones de prueba no topen con el cierre, como en las otras dos secciones.

## Opciones consideradas

- **Como Generales y buenas prácticas, en el gancho de transición del eje**: pasada la fecha la IES no envía ni reenvía un eje; sigue guardando; la revisión y las instituciones de prueba exentas.
- **Como tercera razón de la compuerta de captura** (`survey/cp_gate.py`): cierra respuestas, transiciones y adjuntos, incluido ajustar lo que la revisora devolvió después de la fecha.
- **Como la anterior, dejando pasar lo devuelto por la revisora.**

## Resultado

Se eligió **la primera**: Ricardo, «P1. Opción 1, de una vez». `Period.cp_submission_deadline` (fecha, opcional, visible en el admin) y la propiedad `is_cp_submission_closed`, expuesta en `PeriodSimpleSerializer` igual que las de Generales y buenas prácticas. El veto vive en `AxisValue.validate_flow_transition` y aplica solo a los destinos `cp_sent` y `cp_resent` (`CP_SEND_STATUSES`): a diferencia de Generales y buenas prácticas, que bloquean toda transición de la IES, aquí bloquear todo impediría la promoción automática a «en captura». El ejecutor hizo ese ajuste y lo reportó como desviación; el coordinador coincidió y se lo presentó así a Ricardo.

El porqué de lo caro de esta decisión, tener el campo y su migración ahora y no cuando Rubén lo pida, lo dio Ricardo el mismo 2026-11-27 ([[task-175]]): «Porque es algo obvio que necesitaremos igual.» El argumento de la simetría para elegir la primera opción fue del coordinador, y Ricardo lo aceptó sin comentarlo.

### Consecuencias

- **Bueno:** las tres secciones tienen fecha límite en el periodo, con exención para revisión e instituciones de prueba.
- **Malo:** no hay aviso en pantalla: Generales y buenas prácticas muestran su plazo con avisos propios de cada componente y no existe un mecanismo genérico. Hasta [[task-208]], una IES pasada la fecha se entera solo al intentar enviar, por el error de la transición.
- **Malo:** la migración `ies/0016` todavía no está en producción.
- **Malo:** el texto de ayuda del campo dice «al día siguiente el periodo cierra solo», en el mismo sentido que el de Generales: cierra el envío, no la captura.

### Cómo se comprueba

`flow/tests/test_period_lock.py`: con la fecha vencida, una IES real no envía el eje y una institución de prueba sí. El ejecutor neutralizó el veto a mano, vio fallar la prueba y lo restauró.
