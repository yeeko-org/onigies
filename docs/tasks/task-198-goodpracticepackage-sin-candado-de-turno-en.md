---
type: task
id: task-198
title: "Candados de turno de buenas prácticas en el servidor: el paquete y la calificación"
state: open
date: 2026-10-02
owner: ai
parent: "[[task-6]]"
related: ["[[adr-0026]]", "[[task-193]]", "[[task-70]]"]
---

# Candados de turno de buenas prácticas en el servidor: el paquete y la calificación

Los dos huecos que [[adr-0026]] (pertenencia y escritura por turno en práctica y criterio) dejó fuera, señalados por el crítico del 2026-10-02 y sin probar. Se cierran en la misma sesión, con el mismo patrón y en los mismos archivos de `api/example/`. La calificación viene de [[task-199]] desde el 2026-11-27, con su pregunta a Ricardo como casilla.

## El paquete: sin candado de turno y con `survey` escribible

`GoodPracticePackageViewSet` quedó fuera de [[adr-0026]]: no tiene candado de contenido por turno y su serializer expone `survey` por `fields='__all__'`, la misma clase de hueco que se cerró para la FK `package` de la práctica (una IES podría apuntar su paquete a otra encuesta). Aplicar el mismo patrón: `survey` solo lectura y `user_can_edit_flow_content` para la IES en `perform_update`.

## La calificación no se bloquea por turno (viene de [[task-199]])

La nota privada por criterio (`FeatureGoodPractice.comments`) quedó bajo turno de la raíz ([[task-70]]), pero `final_option` del criterio y `final_value` de la práctica no: `PracticeContentWriteMixin` exime a la revisión del candado de contenido y solo le limita los campos. Una revisora puede recalificar con el envío en `bp_finished` o de vuelta en la IES. Nunca se le planteó a Ricardo.

## Criterios de aceptación

- [x] `survey` es solo lectura en los serializers del paquete — 2026-11-27: `read_only_fields = ['status', 'survey']` en `GoodPracticePackageSerializer` y `GoodPracticePackageFullSerializer` (`api/api/views/example/serializers.py`); el dashboard no crea paquetes (`hide_create`), nacen con la institución
- [ ] La IES no edita el paquete fuera de su turno (403 probado)
- [x] Pregunta a Ricardo: ¿la calificación de bp (`final_option` del criterio y `final_value` de la práctica) sigue la misma regla de turno que la nota privada? Opciones: bloquearla por turno (lo natural; para corregir fuera de turno ya existe la válvula de admin, [[adr-0023]]) o dejarla libre como válvula de corrección (viene de [[task-199]]) — Ricardo, 2026-11-27: se bloquea por turno, como la nota privada; la válvula de admin cubre las correcciones fuera de turno
- [x] Si se bloquea: candado en `FeatureGoodPracticeSerializer.validate` y en el de práctica (viene de [[task-199]]) — 2026-11-27: `check_review_turn` en `api/api/views/example/serializers.py`, el mismo candado de la nota privada extendido a `final_option`, `reviewers` y `final_value`: la revisión (admin incluido, como ya pasaba con la nota) solo cambia la calificación con el envío en su turno; un valor sin cambios no cuenta. El test `test_reviewer_rates` se adaptó (ahora pone el envío en `bp_sent`) y sin ese ajuste fallaba con 403, que es el candado mordiendo
- [x] Tests en `api/example/tests.py` de lo que se haya cerrado — 2026-11-27: `GradingTurnLockTests`: la revisora con el envío fuera de turno cambia `final_option` → 403, `final_value` → 403, y reenviar el mismo valor → 200; muerde (con `check_review_turn` neutralizado fallan los dos 403). La casilla del candado del paquete no tiene aún nada cerrado que probar
