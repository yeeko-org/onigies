---
type: reference
id: estado-administrativo-y-de-pagos
title: Estado administrativo y de pagos de ONIGIES
state: current
date: 2026-11-23
related: ["[[2026-09-04-reunion-con-ruben]]", "[[2025-09-11-cotizacion-plataforma-v3]]", "[[2026-01-07-cotizacion-plataforma-v3]]", "[[2025-12-31-informe-de-actividades-octubre-diciembre-2025]]", "[[2026-09-25-estimacion-costos-onigies]]", "[[adr-0022]]", "[[task-180]]", "[[2026-11-23-informes-de-actividades-2026-para-la-cigu]]"]
---

# Estado administrativo y de pagos de ONIGIES

Mapa vivo de lo administrativo del ONIGIES: qué se cotizó, qué se pagó, qué está comprometido y qué falta. Cuando algo de esto cambie, **se corrige aquí**, no se escribe otro documento. Las fuentes de cada cifra van citadas; lo que no tiene fuente citada es cálculo del asistente y va marcado como tal.

## Las dos cotizaciones

Hay dos versiones del mismo documento, «Nueva metodología para el ONIGIES — Desarrollo de la versión 3 de la plataforma», hechas en momentos distintos. El texto anterior a la tabla es casi idéntico; lo que cambia es la tabla de costos y, en la segunda, una sección nueva.

| | [[2025-09-11-cotizacion-plataforma-v3]] | [[2026-01-07-cotizacion-plataforma-v3]] |
|---|---|---|
| Plataforma pública | 48,000 | 43,000 |
| Base de datos | 25,000 | 17,000 |
| Dashboard para registro y validación | 75,000 | — |
| Diseño e implementación de visualizaciones | 92,000 | 92,000 |
| Automatización de Informes de Resultados | — | 81,000 |
| **Subtotal** | **240,000** | **233,000** |
| IVA | 38,400 | 37,280 |
| **Total** | **278,400** *(calculado)* | **270,280** |

**Cómo distinguir una de otra.** En la de 2025 los conceptos que se pagarían ese año están **subrayados** y conservan su monto. En la de 2026 esos mismos conceptos **ya no tienen monto**: aparecen como `-----`. Son ocho renglones:

| Concepto | Monto en la de 2025 |
|---|---|
| Soporte para subir y mostrar buenas prácticas (dentro de Plataforma pública) | 5,000 |
| Diseño de nueva base de datos (dentro de Base de datos) | 8,000 |
| Dashboard: Poblaciones | 16,000 |
| Dashboard: Preguntas básicas de institucionalización | 5,000 |
| Dashboard: Preguntas transversalización | 14,000 |
| Dashboard: Preguntas complementarias | 8,000 |
| Dashboard: Flujo de validación de datos con estatus y comentarios | 25,000 |
| Dashboard: Soporte para subir y aprobar buenas prácticas | 7,000 |
| **Suma** | **88,000** |

**El módulo nuevo de 2026** es «Automatización de Informes de Resultados», 81,000, con su propia sección de texto: informes en PDF por institución bajo un esquema híbrido de automatización, IA y revisión humana, justificado por la escala —41 observables frente a los 14 indicadores de la primera metodología—. Desglose: diseño editorial y de visualizaciones 8,000; base para informes en PDF con visualizaciones 17,000; informes anuales por institución 26,000; informes multianuales 30,000.

El subtotal cuadra: 240,000 − 88,000 + 81,000 = 233,000. *(cálculo del asistente sobre las dos tablas)*

## Lo pagado en 2025

**Dos pagos, ambos por 43,103.45 más IVA**, justificados con el informe de actividades de octubre–diciembre de 2025 ([[2025-12-31-informe-de-actividades-octubre-diciembre-2025]]). Dato dictado por Ricardo el 11 de septiembre de 2026.

Suman **86,206.90** de subtotal; con IVA al 16 %, exactamente **100,000.00**. *(cálculo del asistente)*

**Discrepancia sin resolver, para que Ricardo la mire.** Los conceptos que la cotización de 2026 retira suman **88,000**, pero los dos pagos de 2025 suman **86,206.90** de subtotal: una diferencia de **1,793.10** antes de IVA. Es decir, la cotización de 2026 da por cubiertos 1,793.10 más de lo que efectivamente se pagó. No se resolvió aquí: puede ser un redondeo deliberado al cerrar el año, puede ser que los pagos no mapeen uno a uno contra los renglones retirados. Lo que sí encaja sospechosamente bien es que los dos pagos den 100,000 exactos con IVA, lo que sugiere que la cifra la fijó el presupuesto disponible y no la suma de conceptos.

**Una tercera cifra, de Rubén.** En la reunión del 23 de septiembre de 2026 dijo que lo pagado en 2025 fue **89,727** ([[2026-09-23-reunion-ruben]] `[00:56]`, recogido en [[task-154]]). No cuadra con ninguna de las otras dos. La base que usa la estimación de costos es la de Ricardo (86,206.90 de subtotal, 100,000 con IVA), por decisión suya del 25 de septiembre; la de Rubén queda como nota para el cuadre de octubre.

## Lo comprometido para 2026

**80,000 en dos pagos: 32,000 y luego 48,000** *(según Rubén, 4 de septiembre; Ricardo declaró otra cosa el 2026-11-23, ver al final de esta sección)*. **Son netos: 80,000 + IVA = 92,800** (aclarado por Ricardo el 2026-09-28; la tabla de conceptos 2026 que Rubén entregó suma exactamente eso, ver [[task-181]]). Rubén, [[2026-09-04-reunion-con-ruben]] `[03:48]`: «te van a dar primero 32 y luego 48». Es **lo que la CIGU puede pagarle este año**, con el compromiso de que el resto se pague entre lo que consigan en 2026 y 2027 *(dictado por Ricardo, 2026-09-11)*.

Cómo llegó ese dinero y qué significa, en palabras de Rubén en esa reunión:

- **Es la partida completa que quedaba, reasignada.** `[04:16]` «Me agarré todo lo que nos queda, que no estaba asignado al observatorio, pero me lo pasaron».
- **Es un abono, no un tercio.** `[04:16]` «estos 80 mil pesos no llegan ni a un tercio de lo que es la cotización, nada más es un abono». *(Comprobación del asistente: 80,000 sobre el total con IVA de 270,280 es el 29.6 %; sobre el subtotal de 233,000 es el 34.3 %. La frase es exacta contra el total.)*
- **Lo que falta.** `[03:54]` «todavía me faltan como más de 100 mil de lo que tú cotizaste».
- **Va como factura, no como honorarios**, por la partida de proveedor. `[02:22]` «Eso no sería honorarios, sería factura, y te pagarían en dos partes: una ya ahora […] y otra en octubre».
- **El origen del faltante.** `[04:45]` «no nos liberaron el recurso completo como lo pedí […] nunca nos dan dinero para nada. No aquí en la CIGU, sino presupuesto de la UNAM».
- **Dos vías que Rubén abrió para el resto.** Volvió a pedir para el año siguiente **el presupuesto completo más uno de mantenimiento**, `[04:45]`; y preguntó a Norma si podían disponer de los ~200,000 que ingresó un diplomado, con respuesta afirmativa pero con el dinero retenido por la Secretaría Administrativa de la UNAM, `[05:34]`.

**Lo que Ricardo declaró el 2026-11-23, que no cuadra con lo de arriba.** En la sesión de los informes ([[2026-11-23-informes-de-actividades-2026-para-la-cigu]]) dijo: «De los 80,000 entregué 2 facturas: las dos primeras de ~30. Así que pongamos en los informes lo equivalente y dejemos los últimos 20 fuera». Eso da tres cobros, de unos 30,000, unos 30,000 y 20,000, y no los dos de 32,000 y 48,000 que Rubén anunció el 4 de septiembre. Lo de Rubén se conserva arriba como lo dijo. Ricardo lo confirmó el mismo día, al cierre: «Da igual, son 30, 30 y 20 más o menos». Son cifras aproximadas a propósito: esta referencia no lleva contabilidad y no necesita los importes exactos. Las fechas de pago que da administración en su correo del 11 de noviembre: 29 de octubre y 6 de noviembre de 2026; el de diciembre seguía pendiente en ese correo, y Ricardo avisó el 3 de diciembre de 2026 que ya se lo pagaron.

## El cuadre de octubre

Compromiso de Rubén en la misma reunión, `[05:34]`: «un día en octubre, cuando te paguen el segundo pago, nos sentamos nada más para ver qué has hecho, qué se te ha pagado y cuánto falta». Vive como [[task-154]]. Al 2026-11-23 ningún nodo registra que esa reunión haya ocurrido.

## Los informes de actividades de 2026

Administración de la CIGU pide **un informe de actividades por cada pago**. Ricardo lo resumió así: «El correo pide un informe por pago, llevamos 2». El requisito del correo, que Ricardo citó literal el 2026-11-23:

> Es importante señalar que todos los informes (octubre, noviembre y diciembre de 2026) que presente Ricardo Sanginés, deberán coincidir con el concepto y cronograma contenido en la cotización aprobada el pasado 5 de octubre (anexa).

La cotización es [[2026-10-02-cotizacion-servicio-actualizacion-onigies-2026]]. Su record tiene fecha del 2 de octubre, el día en que se entregó; el «5 de octubre» del correo es la fecha de aprobación que da administración. Los tres informes siguen el cronograma mes por mes, sin montos:

- **Octubre**, oficio del 4 de noviembre de 2026: [[2026-10-31-informe-de-actividades-octubre-2026]].
- **Noviembre**, oficio del 30 de noviembre de 2026: [[2026-11-30-informe-de-actividades-noviembre-2026]].
- **Diciembre**, con fecha y periodo provisionales: [[2026-12-11-informe-de-actividades-diciembre-2026]].

La entrega y el ajuste de fechas están en [[task-201]].

**La convención de forma**, acordada en esa sesión ([[2026-11-23-informes-de-actividades-2026-para-la-cigu]]): un informe por mes, que lista solo las actividades que el cronograma de la cotización sombrea en ese mes, con su nombre literal, para que administración encuentre al cotejar los conceptos y meses cotizados. Las dos actividades que el cronograma extiende hasta diciembre (interactividad web y fichas intermedias; diseño de visualizaciones de población) van como «iniciadas» en noviembre y como concluidas en diciembre; por eso queda sin efecto la frase de Ricardo «dejemos los últimos 20 fuera», porque el renglón de visualizaciones de población, que en el cuadro de Rubén vale los últimos 20,000, aparece iniciado en noviembre. Se descartaron el reparto en dos informes de unos 30,000 (que el coordinador propuso y Ricardo aceptó primero, y que se apartaba del cronograma en tres actividades) y el estilo de 2025, que listaba el trabajo hecho sin los nombres de los conceptos ([[2025-12-31-informe-de-actividades-octubre-diciembre-2025]]). Ricardo los trata como trámite: «Es un trámite burocrático, así que da un poco igual, con que tengan la forma de lo que yo entregaba antes, todo en orden»; y al aceptar el reparto por mes: «Sí está bien, lo que sea para alinearme a lo que me piden». Dana ya había escrito que las actividades «deberán ser las mismas que hizo llegar Rubén Hernández a nuestra Titular» ([[mail-admin-cotizacion]]).

Lo que cada informe declara sigue los conceptos de la cotización, no lo construido en el repo: desde el 1 de octubre de 2026 no hay commits en los conceptos que los informes dan por realizados (la versión 1 accesible, la descarga en Excel, las vistas del sitio público, la interactividad, el cálculo del nivel de avance por observable). Es un dato del repo, no algo que Ricardo haya dicho; puede haber trabajo fuera de él. Lo construido se mide en [[task-179]] y [[task-180]].

## Costo real y criterios de cobro

La estimación de costos del 25 de septiembre de 2026 ([[2026-09-25-estimacion-costos-onigies]]) mide lo que el trabajo ha costado a las tarifas de Ricardo: unos **163,000** por lo hecho contra los **88,000** de los renglones pagados en 2025, más 2,600 de adelanto de la identidad gráfica de 2026. Los criterios con que eso se cobra están en [[adr-0022]]: lo que el cliente pidió y se excedió (~29,800) se cobra como extra; lo no planeado (~62,200: la base común del dashboard, infraestructura y deploys, reuniones y su procesamiento) se registra y se factura prorrateado entre los demás renglones cuando sea posible; las reuniones se cuentan ahí, como costo no planeado. Lo pendiente de 2026 se estima en 138,000–208,000 contra los 233,000 cotizados: un margen de 22,400 a 92,400, ya descontados los 2,600 de identidad gastados a cuenta. La conversación con Rubén se prepara en [[task-180]]. Cuando esto cambie, se corrige aquí y en el record.

## La restricción de alcance

Rubén la puso dos veces y condiciona todo lo que se programe de más. `[29:01]`: «¿Te acuerdas lo que habíamos dicho? Tratemos de que no trabajes más de lo que ya cotizaste».

Ricardo la acepta y la matiza: lo que se salió de cotización hasta ahora es el módulo de buenas prácticas, `[02:56]`: «Sobre todo con el módulo de buenas prácticas, que habíamos pensado en hacerlo muy chiquito y le fuimos aumentando más cositas y variaciones. Lo demás ha estado bien». Y sobre lo que queda por hacer, `[04:39]`: «todavía falta una parte potente de las BP y falta la página pública».

## El registro como proveedor de la UNAM

Requisito de pago: la partida asignada exige que Ricardo esté dado de alta como proveedor, con factura. El registro **quedó concluido** (Ricardo, 2026-09-28; [[task-155]] cerrada). Lo que la administración pide ahora es la cotización con concepto «Servicio de actualización de plataforma ONIGIES» y un cronograma octubre–diciembre de 2026: [[task-181]].

En la reunión del 4 de septiembre el trámite ya se había atorado una vez, `[00:24]`: «ya mandé mis documentos. No me han respondido todavía […] El primero de septiembre me dijeron: "Informamos que su registro quedará concluido una vez que se haya verificado su información"»; y `[01:37]`: «Ya pasamos el tiempo que ellos mismos ponen y no me ha llegado nada».

## El instrumento maquetado

`docs/records/assets/vf-2025-ONIGIES-maquetado.docx` es la versión maquetada y final del cuestionario que entregó el cliente. No es administrativo, pero vive en los mismos assets: es el formato que debe respetar la exportación a Word del dashboard ([[task-150]]) y la fuente que se cotejó en [[2026-09-07-cotejo-del-instrumento-maquetado]].
