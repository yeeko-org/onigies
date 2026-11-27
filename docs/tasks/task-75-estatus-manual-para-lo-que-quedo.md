---
type: task
id: task-75
title: "Flujo después de la fecha límite: estatus terminal para lo que quedó abierto y transiciones de la revisora"
state: open
date: 2026-08-06
owner: ricardo
parent: "[[task-98]]"
source: ["[[2026-08-06-temas-reunion-fer]]"]
related: ["[[task-165]]", "[[task-193]]"]
---

# Flujo después de la fecha límite: estatus terminal para lo que quedó abierto y transiciones de la revisora

Diseño del flujo una vez pasada la fecha límite del periodo, en diálogo con Ricardo y con el skill `flow`, porque toca el catálogo de estatus y las transiciones, no solo un rótulo. Desde el 2026-11-27 reúne dos piezas que tenían que resolverse juntas: el estatus terminal manual (esta task) y las reglas de las transiciones de la revisora con el periodo cerrado (viene de [[task-76]]). Owner `ricardo` porque las reglas son suyas; el nombre del estatus se acuerda con Rubén en el taller de estados de la agenda ([[task-165]], «Flujo y estatus»).

## Estatus terminal para lo que quedó abierto

§15 de la reunión con Fernanda, `[49:43]`–`[58:41]`. Cuando termina el periodo de registro quedan envíos en estatus no finales, parados en la cancha de la IES: borradores que nadie va a mover. Ricardo cree que la revisora debería poder cambiarlos manualmente a algo terminal —«cerrado», «finalizado», «descartado», el nombre exacto sin definir—. Su enfoque tentativo: resolverlo **manual** —que la revisora diga explícitamente «esto ya no es borrador»— antes que automatizarlo.

Matiz que aportó Ricardo en la llamada: «borrador» es simplemente el estado inicial por defecto al crear cualquier registro, no implica que nadie haya trabajado en ello. Ejemplo que puso Fernanda: Sonora se quedó con una sola experiencia capturada tras cerrarse el periodo — ¿puede considerarse valiosa aun así?

**Queda pendiente, sin definir nombre ni mecánica.** Decisión de Ricardo (2026-08-06): cuando se aborde, verlo con detalle **con el skill `flow`**.

## Transiciones de la revisora después de la fecha límite (viene de [[task-76]])

§13 de la reunión con Fernanda, `[35:27]`–`[40:40]`. Al preguntarse si se puede cambiar el estatus de un envío una vez pasada la fecha límite, Ricardo reconoció que **no había contemplado ese escenario** dentro de la lógica de flujos, que ya es compleja.

**Respuesta de Ricardo (2026-08-06):** sí se necesitan esas transiciones, pero **hay que definir muy fino las reglas de cuándo, cómo y quién**. No es un sí genérico al que se le pueda dar forma sobre la marcha.

Es prerrequisito del estatus terminal —no puede existir si el candado de periodo bloquea a la revisora— y contraparte de [[task-193]], que endurece el candado del lado de la IES. Las piezas tienen que ser coherentes entre sí: bloqueo total para la IES, ventana definida para la revisora. La válvula de admin ([[adr-0023]]) ya permite a un admin llevar hijos a status de revisión con la raíz en revisión; no cubre a la revisora ni a raíces en rol IES.

## Criterios de aceptación

- [ ] Está definido qué estatus recibe lo que quedó abierto al cerrar el periodo, y cómo se llama (el nombre, con Rubén en el taller de [[task-165]])
- [ ] Está definido si el cambio es manual, automático o ambos
- [ ] Está definido qué transiciones puede ejecutar la revisora con el periodo cerrado, bajo qué condiciones y con qué rol (viene de [[task-76]])
- [ ] Las reglas son coherentes con el candado de [[task-193]] (viene de [[task-76]])
- [ ] El diseño se revisó con el skill `flow` antes de implementarlo
