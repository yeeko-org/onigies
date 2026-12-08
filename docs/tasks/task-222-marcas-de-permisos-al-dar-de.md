---
type: task
id: task-222
title: "Marcas de permisos al dar de alta y al editar personas usuarias: tres propuestas que Ricardo no ha decidido"
state: open
date: 2026-12-08
owner: ricardo
source: ["[[2026-12-08-sesion-deploy-de-la-dictaminacion-final]]"]
related: ["[[task-221]]", "[[task-218]]"]
---

# Marcas de permisos al dar de alta y al editar personas usuarias: tres propuestas que Ricardo no ha decidido

**Qué es esta tarea:** ninguna de las propuestas de abajo explica lo que vio Ricardo, que estaba en el admin del sistema viejo. Quedan solo como mejoras opcionales del sistema nuevo. Se le presentaron en P11 condicionadas al diagnóstico, y el diagnóstico las descartó como causa.

El 8 de diciembre ([[2026-12-08-sesion-deploy-de-la-dictaminacion-final]]) Ricardo pidió: «es raro que en el admin, cuando edito un usuario, no aparece esa marca de "es revisora" ni "es superusuario", ayúdame a reincluirlos». La causa resultó ser que miraba el admin del sistema viejo (`onigies.unam.mx/admin/auth/…`); en el nuevo (`apionigies.yeeko.org/admin/ies/user/`) las cuatro marcas están, y no se cambió código. Pero el ejecutor que lo investigó encontró cuatro situaciones del sistema nuevo donde las marcas no se ven o no se pueden cambiar, y el coordinador se las presentó en P11 con tres propuestas. Ricardo contestó con la captura del sistema viejo y no eligió ninguna.

| Pantalla | Situación | Qué pasa |
|---|---|---|
| Admin de Django | Formulario de alta («Añadir») | Solo muestra «Es revisora»; superusuario y staff aparecen hasta después de guardar, en la edición |
| Admin de Django | Edición de cualquier cuenta, como superusuario | Muestra las cuatro, pero en inglés: «Superuser status», «Staff status», «Es revisora», «Active» |
| Dashboard, «Personas staff y revisoras» | La fila propia | El API rechaza el cambio: «No puedes modificar tus propios datos desde este endpoint.» |
| Dashboard, «Personas staff y revisoras» | Personas de IES | No aparecen en la lista: solo trae cuentas sin institución |

Propuestas tal como se le presentaron, sin respuesta:

- **Alta en el admin:** agregar superusuario y staff al formulario de alta (`api/ies/admin.py`). Una línea.
- **La fila propia en el dashboard:** hoy está bloqueada para que nadie se quite a sí mismo el acceso. Dejarla así pero con las casillas deshabilitadas y el motivo a la vista, o permitir editar todo menos superusuario y activo.
- **Etiquetas en inglés del admin:** poner el admin en español.
- **Opcional, no presentada como propuesta:** la etiqueta de rol de las cuentas de administración. Desde `674431c` estas cuentas aparecen en la línea de tiempo con su nombre, pero bajo el rol «Revisora», porque el catálogo de roles no tiene una etiqueta «Administración». Así se ven, por ejemplo, los 100 comentarios de la reparación del 8 de diciembre firmados por Ricardo. A Ricardo se le dijo el 8 de diciembre como dato y no contestó.

Sin verificar por el coordinador más allá del reporte del ejecutor. Un detalle aparte que reportó tras el arreglo de `fullname`: una cuenta de staff sin nombre ni apellido muestra en la columna «Nombre» su usuario o correo, lo mismo que la columna de correo; no se tocó.

## Criterios de aceptación

- [ ] Ricardo decidió el formulario de alta del admin (agregar superusuario y staff, o dejarlo)
- [ ] Ricardo decidió la fila propia en «Personas staff y revisoras» (casillas deshabilitadas con motivo, edición parcial, o dejarla)
- [ ] Ricardo decidió si el admin pasa a español
- [ ] Ricardo decidió si las cuentas de administración llevan una etiqueta de rol propia en la línea de tiempo, o se quedan como «Revisora»
- [ ] Lo que eligió está aplicado, con su prueba donde aplique
