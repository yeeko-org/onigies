---
type: task
id: task-76
title: Reglas de las transiciones de la revisora después de la fecha límite
state: abandoned
date: 2026-08-06
owner: ricardo
parent: "[[task-98]]"
source: ["[[2026-08-06-temas-reunion-fer]]"]
related: ["[[task-75]]", "[[task-193]]"]
---

# Reglas de las transiciones de la revisora después de la fecha límite

§13 de la reunión con Fernanda, `[35:27]`–`[40:40]`. Al preguntarse si se puede cambiar el estatus de un envío una vez pasada la fecha límite, Ricardo reconoció que **no había contemplado ese escenario** dentro de la lógica de flujos, que ya es compleja.

**Respuesta de Ricardo (2026-08-06):** sí se necesitan esas transiciones, pero **hay que definir muy fino las reglas de cuándo, cómo y quién**. Queda pendiente con esa anotación: no es un sí genérico al que se le pueda dar forma sobre la marcha.

Es prerrequisito de [[task-75]] —el estatus manual post-cierre no puede existir si el candado de periodo bloquea a la revisora— y contraparte de [[task-193]] (antes [[task-10]], absorbida), que endurece el candado del lado de la IES. Las tres tienen que ser coherentes entre sí: bloqueo total para la IES, ventana definida para la revisora.

## Abandonada, 2026-11-27

Absorbida por [[task-75]], que pasa a ser el diseño del flujo después de la fecha límite: el estatus terminal para lo que quedó abierto y las reglas de las transiciones de la revisora con el periodo cerrado. Las dos se definen juntas, en el mismo diálogo con Ricardo y con el skill `flow`; esta task ya lo decía («Las tres tienen que ser coherentes entre sí»). Su contexto y sus criterios están en la sección «Transiciones de la revisora después de la fecha límite» de [[task-75]].

## Criterios de aceptación

- [ ] Está definido qué transiciones puede ejecutar la revisora con el periodo cerrado
- [ ] Está definido bajo qué condiciones y con qué rol
- [ ] Las reglas son coherentes con el candado de [[task-193]] y con [[task-75]]
