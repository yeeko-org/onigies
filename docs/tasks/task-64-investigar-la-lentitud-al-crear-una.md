---
type: task
id: task-64
title: "Crear invitaciones desde el dashboard: la lentitud y los correos ya registrados"
state: open
date: 2026-08-06
owner: ai
parent: "[[task-3]]"
source: ["[[2026-08-06-temas-reunion-fer]]"]
---

# Crear invitaciones desde el dashboard: la lentitud y los correos ya registrados

Dos problemas del mismo flujo —crear una invitación desde el dashboard—, que tocan el mismo serializer y la misma vista (`api/api/views/auth/serializers.py`, `api/api/views/auth/invitation_views.py`) y se hacen en la misma sesión. El segundo viene de [[task-182]] desde el 2026-11-27. El skill `invitations` que citaba esta task ya no existe: la guía de API para el frontend era `.claude/commands/invitations.md`, retirada el 2026-11-26. <!-- nopath -->

## La lentitud al crear una invitación

§3 de la reunión con Fernanda, `[03:43]`–`[10:04]`. Crear una invitación nueva desde el dashboard tarda «un montón». Sospecha de Ricardo en la llamada: el envío del correo.

Hipótesis a verificar antes de tocar nada: el envío es síncrono dentro del request. El punto de entrada está en `api/email_send/service.py` (procedimiento en el skill `send-mail`). Primero medir dónde se va el tiempo (SMTP, render de plantilla, o la creación misma); recién entonces decidir si se mueve a segundo plano o basta con dar retroalimentación en la interfaz mientras ocurre.

## Una invitación para un correo ya registrado (viene de [[task-182]])

Dato de Ricardo (2026-09-28): «no debería poder agregar una invitación de un correo ya registrado». Hoy el dashboard acepta crear una invitación cuya dirección ya pertenece a un usuario existente. El registro ya rechaza correos duplicados (`validate_email` del mismo archivo de serializers, «Ya existe una persona usuaria registrada con este correo»); el hueco está en `InvitationTokenCreateSerializer.validate`, que solo exige correo o institución.

## Criterios de aceptación

- [ ] Está identificado dónde se va el tiempo al crear una invitación
- [ ] La creación responde rápido o la interfaz indica claramente que está en curso
- [x] Pregunta a Ricardo: además de los correos ya registrados, ¿se rechaza también un correo con una invitación pendiente? Opciones: solo registrados, o registrados y pendientes (en ese caso, el mensaje sugiere reenviar la existente) (viene de [[task-182]]) — Ricardo, 2026-11-27: registrados y pendientes
- [x] El serializer de invitaciones rechaza lo decidido, con un mensaje en español que se ve en el formulario del dashboard, y un test que lo cubre (viene de [[task-182]]) — 2026-11-27: el rechazo está hecho en `InvitationTokenCreateSerializer.validate` (correo de una persona registrada, o con una invitación sin usar; el mensaje pide reenviar la existente copiando su enlace, porque la lista no tiene botón de reenvío) y sale en el snackbar de error del diálogo; falta el test, propuesto y no escrito. No visto en navegador. — 2026-11-27, más tarde: Ricardo delegó la elección de tests y se escribió `InvitationEmailUniquenessTests` (`api/ies/tests.py`): correo registrado → 400 en `email`, con invitación sin usar → 400, con invitación ya usada → 201; muerde (con el guardia neutralizado fallan los dos 400)
