---
type: task
id: task-201
title: Entregar los informes de actividades de 2026 y ajustar la fecha del de diciembre
state: open
date: 2026-11-23
owner: ricardo
parent: "[[task-154|cuadre de pagos con la CIGU]]"
source: ["[[2026-11-23-informes-de-actividades-2026-para-la-cigu]]"]
related: ["[[2026-10-31-informe-de-actividades-octubre-2026]]", "[[2026-11-30-informe-de-actividades-noviembre-2026]]", "[[2026-12-11-informe-de-actividades-diciembre-2026]]", "[[estado-administrativo-y-de-pagos]]"]
---

# Entregar los informes de actividades de 2026 y ajustar la fecha del de diciembre

Los tres informes de actividades de 2026 del «Servicio de actualización de plataforma ONIGIES» quedaron escritos el 2026-11-23 ([[2026-11-23-informes-de-actividades-2026-para-la-cigu]]), uno por pago, como pidió administración de la CIGU. Falta entregarlos a Rubén y ajustar el de diciembre, que se redactó por adelantado.

- **Octubre** ([[2026-10-31-informe-de-actividades-octubre-2026]]): oficio fechado el 4 de noviembre de 2026.
- **Noviembre** ([[2026-11-30-informe-de-actividades-noviembre-2026]]): oficio fechado el 30 de noviembre de 2026, con periodo del 1 al 30 de noviembre. Según el coordinador, no puede entregarse con esa fecha antes del 30; si lo piden antes, la fecha que necesite el expediente la dice Rubén, y el .docx se regenera.
- **Diciembre** ([[2026-12-11-informe-de-actividades-diciembre-2026]]): periodo del 1 al 31 de diciembre, por la regla de Ricardo («del 1 al 30-31 de cada mes»); fecha del oficio provisional (31 de diciembre de 2026). Ricardo: «De una vez hagamos el informe de diciembre, cambio la fecha después». Ricardo no había visto el texto del informe de diciembre cuando arrancó el cierre de la sesión: falta que lo lea antes de entregarlo.

El .docx de cada uno se regenera desde su record con `node docs/scripts/informes/build-informe.js <record.md> <salida.docx>` (dependencias: `npm install` en esa carpeta).

## Criterios de aceptación

- [ ] Informe de octubre entregado a Rubén
- [ ] Informe de noviembre entregado, con la fecha del oficio que corresponda a la entrega
- [x] Texto del informe de diciembre leído por Ricardo
- [ ] Fecha y periodo del informe de diciembre ajustados en su record y su .docx regenerado
- [ ] Informe de diciembre entregado

## 2026-11-23, tras leer el correo de administración

Ricardo leyó el texto del informe de diciembre y lo aceptó («P3. Ok»). El correo «Solicitud documentación Ricardo Sanginés» fija las fechas de entrega: octubre, 5 de noviembre de 2026 (vencido; es el único que administración reclama hoy); noviembre, 4 de diciembre de 2026; diciembre, 5 de enero de 2027. El mismo correo dice que el compromiso con el proveedor concluye el 11 de diciembre de 2026: al ajustar el periodo del informe de diciembre hay que elegir entre el mes completo (regla de Ricardo, como está hoy) y el corte del 11. La entrega final que pide ese correo vive en [[task-203]]. Quedó un borrador de respuesta en Gmail con los informes de octubre y de noviembre en PDF: Ricardo pidió enviar ambos porque ya le pagaron los dos, y él adjunta el complemento de pago de noviembre.
