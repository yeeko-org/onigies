---
type: record
id: 2026-11-23-informes-de-actividades-2026-para-la-cigu
title: Informes de actividades de 2026 para la administración de la CIGU
date: 2026-11-23
session: a4ecb7ab-bc8e-4684-9cb3-8232177e9986
related: ["[[estado-administrativo-y-de-pagos]]", "[[2026-10-02-cotizacion-servicio-actualizacion-onigies-2026]]", "[[2026-10-31-informe-de-actividades-octubre-2026]]", "[[2026-11-30-informe-de-actividades-noviembre-2026]]", "[[2026-12-11-informe-de-actividades-diciembre-2026]]", "[[task-201]]", "[[task-154]]"]
---

# Informes de actividades de 2026 para la administración de la CIGU

Sesión administrativa del 2026-11-23, sin código. Bitácora `a4ecb7ab-bc8e-4684-9cb3-8232177e9986`.

## Qué se pidió

Ricardo abrió así: «Me llegó un correo donde me piden informes para presentar, me ayudas a recordar lo que acordé con Rubén, qué parte íbamos a decir que haríamos? Que un SAG sonnet busque en la carpeta [de Drive] formatos de informes anteiores (hay dos tipos, como poveedor y como "honorarios", el que tenemos que buscar es el de proveedor)».

Del correo, Ricardo dijo primero: «El correo pide un informe por pago, llevamos 2». Más tarde citó el requisito literal: «Es importante señalar que todos los informes (octubre, noviembre y diciembre de 2026) que presente Ricardo Sanginés, deberán coincidir con el concepto y cronograma contenido en la cotización aprobada el pasado 5 de octubre (anexa)». Anexó una imagen del cronograma, que no quedó en el repo; coincide celda por celda con el anexo de [[2026-10-02-cotizacion-servicio-actualizacion-onigies-2026]].

## Lo que se encontró

- **Lo acordado con Rubén** es el cuadro de conceptos de 2026 de la reunión del 23 de septiembre ([[2026-09-23-reunion-ruben]]), que la cotización [[2026-10-02-cotizacion-servicio-actualizacion-onigies-2026]] repite como cronograma del 1 de octubre al 31 de diciembre. En el grafo no había ningún acuerdo sobre los informes de 2026: ni cuántos, ni de qué periodo, ni con qué redacción.
- **El molde.** La carpeta de Drive es el archivo histórico de las versiones 1 y 2 (2019–2022), de cuando Ricardo facturaba como Yeeko al CIEG. Ahí se localizó «Informe final (con carátula).docx», del 21 de febrero de 2020: un oficio de entrega dirigido a Rubén y, detrás, el informe en viñetas por bloque, de unas 2,000 palabras. **En esa carpeta no había ningún formato de honorarios** ni informes periódicos. Ricardo confirmó que el de 2020 era el que buscaba: «P2. Sí ese».
- **Lo construido no coincide con lo declarado.** Desde el 1 de octubre los commits del repo son todos del dashboard; ninguno toca sitio público, exportación a Excel, cálculo de indicadores, visualizaciones ni compatibilidad con la versión 1. La identidad gráfica sí existe, en `design-system/`. El explorador advirtió que podía haber trabajo fuera del repo. El coordinador se lo planteó a Ricardo antes de su primera respuesta y, con los primeros borradores, le enumeró las viñetas que daban por terminado algo que no existe en el repo. Ricardo, que ya conocía el hallazgo, lo trató como trámite: «Es un trámite burocrático, así que da un poco igual, con que tengan la forma de lo que yo entregaba antes, todo en orden». El coordinador le ofreció cambiar alguna viñeta a «se avanzó en…»; esa oferta no tuvo respuesta.

## Lo que decidió Ricardo

- **Cuántos y con qué dinero.** «De los 80,000 entregué 2 facturas: las dos primeras de ~30. Así que pongamos en los informes lo equivalente y dejemos los últimos 20 fuera. En los informes no es necesario poner cantidades de dinero, te lo comento solo para que me ayudes a distribuir». Ningún informe lleva montos. La diferencia con lo que estaba escrito sobre los pagos quedó en [[estado-administrativo-y-de-pagos]].
- **La forma.** El molde de 2020: «P2. Sí ese». Que lo firme como persona física fue propuesta del coordinador, sin objeción de Ricardo. Periodos: «Correcto, del 1 al 30-31 de cada mes». Redacción: «sigue las reglas de @"richie-voz (agent)"».
- **El reparto por mes según el cronograma** (la convención quedó en [[estado-administrativo-y-de-pagos]]). Ricardo aceptó primero («Sí dale») el reparto en dos informes que propuso el coordinador. Después preguntó si coincidía con el cronograma; el coordinador respondió que no y propuso un reparto por mes, en tres informes. Ricardo: «P1. Sí está bien, lo que sea para alinearme a lo que me piden». Así, las dos actividades que cruzan a diciembre (interactividad web y fichas intermedias, y diseño de visualizaciones de población) van como «iniciadas» en noviembre y concluyen en diciembre.
- **La versión corta.** «Algo más, el informe debe ser más corto que la cotización, es creo innecesariamente largo ahora». La medida fue propuesta del coordinador, sin objeción de Ricardo: el tamaño del informe de 2025, con el oficio en su página y media página de informe, con una o dos viñetas por actividad.
- **Las fechas de los oficios.** Ricardo preguntó: «antes de decidir, crees que si ponemos la fecha de hoy me cuelguen? En todo caso 4 de noviembre y 30 de noviembre. PEro dime qué es mejor». El coordinador recomendó esas mismas fechas y las aplicó en el mismo turno. El de diciembre: «De una vez hagamos el informe de diciembre, cambio la fecha después». El periodo va del 1 al 31, por la regla de Ricardo («del 1 al 30-31 de cada mes»); la fecha del oficio es provisional (31 de diciembre). Un primer borrador lo había fechado el 11 con periodo del 1 al 11; Ricardo no había visto el texto del de diciembre cuando arrancó el cierre.
- **El tratamiento de Rubén.** «Es "no binarie", es "estimade" (guardar eso en el HP local porfa)», y después: «Mejor "Estimade maestre Rubén..."». Quedó en la línea «Client» del `CLAUDE.md` del proyecto.
- **El cierre.** «El cierre solo con critic y no sé si falte el doc-closer antes, tú decide». El coordinador decidió: primero el doc-closer y después el crítico. El congruence-auditor no corrió.

## Lo hecho

- Tres records con su .docx: [[2026-10-31-informe-de-actividades-octubre-2026]], [[2026-11-30-informe-de-actividades-noviembre-2026]] y [[2026-12-11-informe-de-actividades-diciembre-2026]]. Se generan con `docs/scripts/informes/build-informe.js` (versionado desde el 2026-11-26; antes vivía en un scratch sin rastrear).
- La convención de Rubén en el `CLAUDE.md` del proyecto.
- El proceso: el opening-explorer leyó el grafo y un subagente revisó Drive en paralelo. Como pidió Ricardo, el de Drive fue un `general-purpose` en Sonnet. Un executor redactó los dos primeros borradores, la versión larga con el reparto descartado. richie-voz revisó esos borradores largos y sus 12 observaciones se aplicaron. Esos borradores se reemplazaron después por la versión corta, que el coordinador redactó él mismo junto con el informe de diciembre. Los tres textos finales pasaron por una segunda revisión de richie-voz al cierre.

## Lo que queda abierto

- Entregar los tres informes y ajustar la fecha del de diciembre: [[task-201]].
- El resto de 2026 como un tercer pago de 20,000 es lectura del coordinador («Tomo lo tuyo, tres pagos de ~30, ~30 y 20; si es así, lo corrijo»). Ricardo no la confirmó. Va al cuadre de [[task-154]].
- Lo declarado en los informes contra lo construido pesa en la estimación de costos ([[task-179]]) y en la negociación con Rubén ([[task-180]]).
- La fecha de aprobación de la cotización: administración dice «aprobada el pasado 5 de octubre», pero el record de la cotización tiene fecha del 2 de octubre, que es cuando se entregó la versión corregida.

## Feedback de la sesión

En un proyecto con cliente no se abre feedback local, así que los once se depositaron en el global, con `scope: global` (los cuatro últimos, tras el crítico):

- `fb-1697`: el reparto recomendado se apartaba del cronograma que administración exigía.
- `fb-1698`: el brief dimensionó el trámite en una o dos páginas por informe.
- `fb-1699`: se supuso el género y el título de Rubén.
- `fb-1700`: se quitó el título del saludo sin preguntar.
- `fb-1701`: la pregunta sobre la dirección de la versión 1 no se entendió.
- `fb-1702`: las fechas de los oficios se recomendaron y se aplicaron en el mismo turno, cuando Ricardo había dicho «antes de decidir».
- `fb-1703`: el coordinador rehízo y redactó los informes él mismo, sin delegar.
- `fb-1704`: `session_logs.py` aborta con el tipo de registro `data-flow-records`.
- `fb-1705`: el informe de diciembre se redactó y el cierre arrancó sin que Ricardo viera su texto ni su periodo.
- `fb-1706`: la instrucción de seguir a richie-voz se aplicó solo a borradores que después se descartaron.
- `fb-1707`: los «tres pagos» se le anunciaron a Ricardo como corrección, se pasaron como hecho al doc-closer y quedaron como no confirmados.

## Después del crítico

- **El repo es público.** `yeeko-org/onigies` es público en GitHub y el cierre deja escrito que los informes declaran conceptos sin commits en el repo. Ricardo: «Lo ideal es que separemos un repo de docs del resto del repo, tal como lo hemos hecho en el resto de proyectos, pero hagamos una tarea para ello, ahora no importa». Queda como está; la separación es [[task-202]].
- **Los pagos.** Ricardo: «Da igual, son 30, 30 y 20 más o menos. FB: no llevas contabilidad, no necesitamos que tengas datos exactos». La referencia lo recoge así y el feedback es `fb-1708`, en el global.
- **El informe de diciembre.** Ricardo leyó el texto y lo aceptó.
- **El correo.** Ricardo pidió preparar el borrador de respuesta. El hilo «Solicitud documentación Ricardo Sanginés» reclama hoy solo el informe de octubre (vencía el 5 de noviembre) y el complemento de pago de noviembre; fija las entregas de noviembre y diciembre para el 4 de diciembre y el 5 de enero, y pide una entrega final al concluir el compromiso el 11 de diciembre ([[task-203]]). El borrador quedó en Gmail con los informes de octubre y de noviembre en PDF: Ricardo pidió enviar ambos porque ya le pagaron los dos, y él adjunta el complemento de pago de noviembre.
