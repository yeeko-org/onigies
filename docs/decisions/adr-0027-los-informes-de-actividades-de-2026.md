---
type: decision
id: adr-0027
title: Los informes de actividades de 2026 siguen mes por mes los conceptos y el cronograma de la cotización
state: accepted
date: 2026-11-23
origin: external
deliberation: dialogued
rationale: recorded
source: ["[[2026-11-23-informes-de-actividades-2026-para-la-cigu]]", "[[mail-admin-cotizacion]]"]
affects: ["docs/records/2026-10-31-informe-de-actividades-octubre-2026.md", "docs/records/2026-11-30-informe-de-actividades-noviembre-2026.md", "docs/records/2026-12-11-informe-de-actividades-diciembre-2026.md"]
related: ["[[2026-10-02-cotizacion-servicio-actualizacion-onigies-2026]]", "[[estado-administrativo-y-de-pagos]]", "[[task-179]]", "[[task-180]]"]
---

# Los informes de actividades de 2026 siguen mes por mes los conceptos y el cronograma de la cotización

## Contexto y planteamiento del problema

La administración de la CIGU pidió a Ricardo un informe de actividades por cada pago del «Servicio de actualización de plataforma ONIGIES». Ricardo citó en la sesión el requisito literal del correo:

> Es importante señalar que todos los informes (octubre, noviembre y diciembre de 2026) que presente Ricardo Sanginés, deberán coincidir con el concepto y cronograma contenido en la cotización aprobada el pasado 5 de octubre (anexa).

Ya antes, al pedir el cronograma de la cotización, Dana había escrito que las actividades «deberán ser las mismas que hizo llegar Rubén Hernández a nuestra Titular» ([[mail-admin-cotizacion]]). El precedente de 2025 ([[2025-12-31-informe-de-actividades-octubre-diciembre-2025]]) había listado el trabajo realmente hecho, sin los nombres de los conceptos cotizados. Y desde el 1 de octubre de 2026 los commits de este repo son todos del dashboard: ninguno toca sitio público, exportación a Excel, cálculo de indicadores, visualizaciones ni compatibilidad con la versión 1 (hallazgo de la sesión, [[2026-11-23-informes-de-actividades-2026-para-la-cigu]]).

## Criterios de decisión

- Que administración, al cotejar, encuentre en cada informe los conceptos y los meses del cronograma de la cotización ([[2026-10-02-cotizacion-servicio-actualizacion-onigies-2026]]).
- Ricardo trata los informes como trámite. Sus palabras: «Es un trámite burocrático, así que da un poco igual, con que tengan la forma de lo que yo entregaba antes, todo en orden».

## Opciones consideradas

- **Por mes según el cronograma**: un informe por mes, con las actividades que el cronograma sombrea en ese mes y sus nombres literales.
- **Reparto equilibrado en dos informes** (lo propuso el coordinador y Ricardo lo aceptó primero): dos informes de unos 30,000 cada uno, con las visualizaciones de población fuera, en un orden «lógico» que se apartaba del cronograma en tres actividades.
- **Al estilo de 2025**: el trabajo realmente hecho, sin los nombres de los conceptos. El coordinador la planteó al inicio y nadie la eligió.

## Resultado

Se eligió **un informe por mes según el cronograma**. Ricardo preguntó si el primer reparto coincidía con el cronograma de la imagen anexa, el coordinador respondió que no, y Ricardo aceptó el reparto por mes: «Sí está bien, lo que sea para alinearme a lo que me piden». Quedan tres informes ([[2026-10-31-informe-de-actividades-octubre-2026]], [[2026-11-30-informe-de-actividades-noviembre-2026]], [[2026-12-11-informe-de-actividades-diciembre-2026]]). Las dos actividades que el cronograma extiende hasta diciembre (interactividad web y fichas intermedias, y diseño de visualizaciones de población) van como «iniciadas» en noviembre y como concluidas en diciembre. Ningún informe lleva montos.

### Consecuencias

- **Bueno:** cada informe coincide con su mes en el cronograma, que es lo que administración dijo que coteja.
- **Malo:** según el repo, desde el 1 de octubre de 2026 no hay commits en los conceptos que los informes dan por realizados (los enumeró el coordinador en la sesión: la versión 1 accesible, la descarga en Excel, las vistas del sitio público, la interactividad, el cálculo del nivel de avance por observable). Es un dato del repo, no algo que Ricardo haya dicho; puede haber trabajo fuera de él. Lo declarado no sirve como medida de lo construido: eso se mide en [[task-179]] y [[task-180]].
- **Malo:** queda sin efecto la frase de Ricardo «dejemos los últimos 20 fuera»: el informe de noviembre menciona como iniciado el renglón de visualizaciones de población, que en el cuadro de Rubén vale los últimos 20,000.

### Cómo se comprueba

Cada informe lista solo las actividades que el cronograma de [[2026-10-02-cotizacion-servicio-actualizacion-onigies-2026]] sombrea en su mes, con su nombre literal.

## Más información

Sesión del 2026-11-23, bitácora `a4ecb7ab-bc8e-4684-9cb3-8232177e9986`: [[2026-11-23-informes-de-actividades-2026-para-la-cigu]]. Estado de pagos: [[estado-administrativo-y-de-pagos]].
