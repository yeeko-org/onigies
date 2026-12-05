---
type: task
id: task-211
title: "Etapa 2 de la dictaminación final: dictamen en instancias, sectorial, planes de estudio y pregunta especial"
state: closed
date: 2026-12-04
owner: ai
parent: "[[task-204]]"
depends-on: ["[[task-210]]"]
source: ["[[2026-12-04-sesion-diseno-dictaminacion-final]]", "[[2026-12-03-acta-revision-rapida-ruben]]"]
related: ["[[adr-0034]]", "[[adr-0025]]", "[[task-160]]"]
---

# Etapa 2 de la dictaminación final: dictamen en instancias, sectorial, planes de estudio y pregunta especial

Extiende a los otros cuatro tipos de pregunta el dictamen que la etapa 1 deja funcionando en institucionalización. Rubén, reunión del 3 de diciembre (`[15:38]`–`[19:12]`): las revisoras piden poder poner el número correcto cuando la IES no corrige; Ricardo lo contempló «realmente en todos lados», sin medios puntos aquí. La distribución de población queda fuera. Decisión de guardado: [[adr-0034]], campos en la misma fila.

Ricardo, P11 (3 de diciembre): «hay 5 tipos de pregunta donde aplica y casi cada una tiene una lógica distinta de cómo se muestra». Propuesta del coordinador, sin respuesta de Ricardo, como punto de partida:

- **Instancias:** otro conteo académico o administrativo, no mayor a lo declarado en información base.
- **Sectorial:** quitar o agregar sectores de la lista ofrecida.
- **Planes:** otro conteo por nivel, no mayor a los planes declarados.
- **Especial:** otro total o «dirigidos por mujeres», con cumplen ≤ total.

Espera de Rubén ([[task-165]]): si en lo numérico la revisora puede subir o solo bajar; si en sectorial puede quedar una medida sin ningún sector acreditado; si se dictamina también «Cubierto por la planeación general».

## Criterios de aceptación

- [x] Los cuatro tipos tienen sus campos de dictamen en la misma fila y entran a la función única de valor otorgado
- [x] Los límites de cada tipo están validados en el servidor, con lo que Rubén conteste sobre subir o solo bajar — Rubén ya había contestado: sube o baja, y una medida sectorial puede quedar sin sectores (Ricardo, P7); los topes son los de la captura y bloquean «Dictaminar», no el guardado
- [x] La revisora dictamina cada tipo en la tarjeta con la fase abierta, y la IES ve el dictamen al resolverse el grupo — la etiqueta es «Dictamen» ([[adr-0038]]); el dictamen de «Cubierto por la planeación general» no se alcanzó a ver en navegador ([[task-218]], punto 8)

## Cierre (2026-12-05)

Implementada junto con [[task-210]] como un solo trabajo, en la sesión [[2026-12-04-sesion-implementacion-dictaminacion-final]]. Ricardo, P7: «No entiendo por qué dices que no está decidido lo de la "Etapa 2", Rubén ya respondió: sí se puede "subir", no solo bajar; una medida sectorial **sí** puede quedar sin ningún sector acreditado». «Cubierto por la planeación general» también se dictamina (P18, «De acuerdo»). Diseño vigente: [[adr-0038]].
