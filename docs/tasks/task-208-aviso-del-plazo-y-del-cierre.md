---
type: task
id: task-208
title: Aviso del plazo y del cierre de envío del cuestionario principal en /respuestas
state: open
date: 2026-11-27
owner: ai
parent: "[[task-2]]"
related: ["[[task-169]]"]
---

# Aviso del plazo y del cierre de envío del cuestionario principal en /respuestas

El 2026-11-27 Ricardo eligió que la fecha límite de cp (`Period.cp_submission_deadline`) cierre solo el envío y el reenvío del eje, como gen y bp ([[task-169]]). El backend ya lo hace cumplir y `period_full.is_cp_submission_closed` viaja con el periodo; el frontend de `/respuestas` todavía no lo muestra, así que una IES con la fecha vencida solo se entera al intentar enviar, por el error de la transición.

gen y bp lo resuelven cada uno con avisos propios, no con un mecanismo genérico: «Tienes hasta el … para enviar» mientras está abierto y un aviso de cierre después (`nuxt/app/components/dashboard/survey/GeneralGroupList.vue`, `nuxt/app/components/dashboard/example/good_practice/GoodPracticeList.vue`). A diferencia de gen, en cp el cierre no debe inhabilitar la captura: la IES sigue guardando respuestas; solo se ocultan o deshabilitan «Enviar a revisión» y «Reenviar a revisión» del eje.

## Criterios de aceptación

- [ ] La captura de cp muestra a la IES el plazo de envío mientras está abierto y el aviso de cierre cuando venció, leyendo `is_cp_submission_closed` del servidor, nunca el reloj del cliente
- [ ] Con el envío cerrado la IES no ve ofrecidos el envío ni el reenvío del eje, y sigue guardando respuestas
