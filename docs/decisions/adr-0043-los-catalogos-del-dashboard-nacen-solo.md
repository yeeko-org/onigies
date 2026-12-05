---
type: decision
id: adr-0043
title: Los catálogos del dashboard nacen solo para administración, y el de periodos también
state: accepted
date: 2026-12-05
origin: ricardo
deliberation: confirmed
rationale: recorded
source: ["[[2026-12-04-sesion-implementacion-dictaminacion-final]]"]
affects: ["api/core/settings/__init__.py", "api/ps_schema/registry.py", "api/ies/catalog_schema.py"]
related: ["[[task-101]]"]
---

# Los catálogos del dashboard nacen solo para administración, y el de periodos también

## Contexto y planteamiento del problema

Los catálogos del dashboard declaran su permiso en su esquema, y el permiso por defecto era «editor»: cualquier catálogo que no lo cambiara quedaba editable por todas las revisoras. Así se coló que cualquier revisora pudiera crear, borrar y cambiar el valor de las opciones Sí/No del cuestionario (lo encontró el ejecutor del backend el 4 de diciembre).

## Criterios de decisión

Que nada sea editable por las revisoras sin decirlo explícitamente.

## Opciones consideradas

- **Mantener «editor» por defecto** y corregir caso por caso.
- **Dejar el catálogo de periodos editable para las revisoras**, como estaba, porque ahí editan fechas límite y la apertura del cuestionario (lo dejó así el ejecutor, P63).

## Resultado

- **El permiso por defecto de los catálogos es administración** (`DEFAULT_CATALOG_PERMISSION`), también cuando falta la configuración. Ricardo: «Sí corregir desde ya lo del "Permiso por defecto de los catálogos"».
- **El catálogo de periodos es solo de administración.** Ricardo, P63: «Solo admin».
- El interruptor de apertura del cuestionario es solo de administración y no se le muestra a quien no lo es.
- La escala Sí/Parcialmente/No solo se edita en su texto.

### Consecuencias

- **Bueno:** abrir un catálogo a las revisoras es una decisión explícita en su esquema.
- **Malo:** las revisoras dejan de editar fechas límite y la apertura del cuestionario; lo hace administración.

### Cómo se comprueba

`DEFAULT_CATALOG_PERMISSION` en `api/core/settings/__init__.py` y el respaldo en `api/ps_schema/registry.py`; `PeriodSchema` en `api/ies/catalog_schema.py`.

## Más información

[[2026-12-04-sesion-implementacion-dictaminacion-final]].
