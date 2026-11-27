---
type: task
id: task-199
title: "La calificación de bp no se bloquea por turno: una revisora puede recalificar un envío finalizado"
state: abandoned
date: 2026-10-02
owner: ricardo
parent: "[[task-6]]"
related: ["[[adr-0026]]", "[[task-70]]"]
---

# La calificación de bp no se bloquea por turno: una revisora puede recalificar un envío finalizado

La nota privada por criterio (`FeatureGoodPractice.comments`) quedó bajo turno de la raíz ([[task-70]]), pero `final_option` del criterio y `final_value` de la práctica no: `PracticeContentWriteMixin` exime a la revisión del candado de contenido y solo le limita los campos. Una revisora puede recalificar con el envío en `bp_finished` o de vuelta en la IES. Lo señaló el crítico del 2026-10-02 y nunca se le planteó a Ricardo. Decidir si la calificación sigue la misma regla de turno que la nota (lo natural) o se deja libre como válvula de corrección.

## Abandonada, 2026-11-27

Absorbida por [[task-198]], que pasa a reunir los dos candados de turno de buenas prácticas que [[adr-0026]] dejó fuera: el del paquete y el de la calificación. La pregunta a Ricardo (¿la calificación sigue la regla de turno de la nota?) es una casilla de [[task-198]], y el contexto, su sección «La calificación no se bloquea por turno».

## Criterios de aceptación

- [ ] Ricardo decidió si la calificación se bloquea por turno
- [ ] Si se bloquea: candado en `FeatureGoodPracticeSerializer.validate` y en el de práctica, con tests
