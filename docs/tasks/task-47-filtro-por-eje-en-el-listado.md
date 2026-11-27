---
type: task
id: task-47
title: Filtro por eje en el listado de buenas prácticas
state: closed
date: 2026-08-03
owner: ai
parent: "[[task-6]]"
source: ["[[2026-07-28-reunion-flujo-bp-e-informacion-base]]"]
---

# Filtro por eje en el listado de buenas prácticas

Anotado por él mismo al final de la reunión, pensando en cuando estén cargadas todas las prácticas: `[40:52]` «De una vez voy a anotar que cuando se muestren todas las buenas prácticas, bueno, una falta del filtro por eje».

Estado actual: en `api/example/catalog_schema.py`, `GoodPracticeSchema.all_filters` solo declara `FilterRef("institutions")`. El grupo de filtro por ejes ya existe y se usa en otras superficies (`DisplayGroup` con `filter_group_name="axes"`), así que basta agregarlo a la lista. El procedimiento está en el skill `manage-collections`.

## Criterios de aceptación

- [x] La barra de filtros del listado de buenas prácticas incluye el eje
- [x] Filtrar por eje devuelve solo las prácticas de ese eje

## Cierre, 2026-11-27

El filtro no era solo declararlo: la vista no tenía filterset y por eso tampoco filtraba el de instituciones. Se añadió `GoodPracticeFilter` (institución, eje, componente) y el corte del grupo de ejes en componente (`forced_level` en `FilterRef`). Verificado contra la base local con el cliente de pruebas; la barra no se vio en navegador.
