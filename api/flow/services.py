"""
Motor de transiciones del flujo de validación.

API pública:
- get_available_transitions(user, obj) → QuerySet[Status]
- validate_transition(user, obj, target, comment) → list[str]
- execute_transition(user, obj, target, comment) → FlowEvent
- admin_target_names(group) → list[str]
- validate_admin_transition(user, obj, target, comment) → list[str]
- execute_admin_transition(user, obj, target, comment) → FlowEvent
- assign_auto_status(user, obj) → FlowEvent | None
- assign_status_tree(user, obj, status) → list[FlowEvent]
- record_status(user, obj, target, comment) → FlowEvent
"""
from django.contrib.contenttypes.models import ContentType
from django.db import transaction
from django.db.models import Q, QuerySet

from flow.entry_rules import entry_rule_errors
from flow.models import KIND_ADMIN, KIND_DOMAIN, KIND_FLOW, FlowEvent, Status
from flow.permissions import root_turn_errors
from flow.registry import get_children, get_parent, is_flow_participant
from flow.signals import status_recorded, transition_executed


def get_user_flow_role(user) -> str | None:
    """'reviewer' para personal de revisión; 'ies' para institución."""
    if not user or not user.is_authenticated:
        return None
    return 'reviewer' if user.is_reviewer else 'ies'


def _ct(obj) -> ContentType:
    return ContentType.objects.get_for_model(obj)


def _save_status(obj) -> None:
    """Persiste el nuevo status con un `save()` completo, a propósito.

    Con `update_fields=['status']` se descartaba en silencio todo lo que
    el `save()` del modelo derivara del status —así se perdía `sent_at`
    en los paquetes bp y gen—. El motor no puede saber qué campos toca
    cada hook, así que guarda la fila entera y cualquier hook futuro
    funciona sin registrar nada aquí. Es seguro: en `execute_transition`
    la fila viene releída bajo `select_for_update()` y la propagación
    corre dentro de esa misma transacción.
    """
    obj.save()


def record_status(user, obj, target: Status,
                  comment: str | None = None,
                  kind: str = KIND_FLOW) -> FlowEvent:
    """Única escritura de status con evento: crea el `FlowEvent` desde el
    status actual, guarda el objeto (`_save_status`) y emite
    `status_recorded`. No valida nada ni propaga: eso es de quien llama
    (el motor, la válvula de admin, las puertas de dominio), que dice
    también qué puerta escribe (`kind`). Lo que cuelga de cada cambio de
    status —hoy, el historial de respuestas— se engancha a la señal, no
    a cada puerta.
    """
    event = FlowEvent.objects.create(
        content_type=_ct(obj),
        object_id=obj.pk,
        from_status=obj.status,
        to_status=target,
        user=user,
        comment=comment or None,
        kind=kind,
    )
    obj.status = target
    _save_status(obj)
    status_recorded.send(
        sender=type(obj), user=user, obj=obj, event=event)
    return event


def _check_children_rule(obj, target: Status) -> str | None:
    """
    Verifica que todos los hijos de obj estén en uno de los
    valid_child_statuses de target. Devuelve mensaje de error o None.
    """
    valid_ids = set(target.valid_child_statuses.values_list('name', flat=True))
    if not valid_ids:
        return None
    children = get_children(obj)
    if children is None:
        return None
    bad = children.exclude(status_id__in=valid_ids).count()
    if bad:
        return (
            f"{bad} elemento(s) aún no están en el status "
            "requerido para este cambio."
        )
    return None


def validate_transition(
    user,
    obj,
    target: Status,
    comment: str | None = None,
) -> list[str]:
    """
    Valida una transición sin ejecutarla.
    Devuelve lista de mensajes de error (vacía = válida).

    Las reglas del núcleo valen para todo participante: grafo,
    aplicabilidad, rol del status propio, turno de la raíz
    (`root_turn_errors`), regla de hijos, `entry_rules` del destino y
    comentario obligatorio. Lo propio de cada sección va en el gancho
    `validate_flow_transition` del modelo.
    """
    errors: list[str] = []
    current: Status | None = obj.status

    if current is None:
        errors.append("El objeto no tiene status asignado.")
        return errors

    if not current.next_statuses.filter(name=target.name).exists():
        errors.append(
            f"La transición de '{current.public_name}' a "
            f"'{target.public_name}' no está permitida."
        )
        return errors

    ct = _ct(obj)
    if not target.applicable_models.filter(id=ct.id).exists():
        errors.append(
            f"'{target.public_name}' no aplica a este tipo de objeto."
        )

    required_role = current.role
    if required_role:
        user_role = get_user_flow_role(user)
        if user_role != required_role:
            role_label = {
                "reviewer": "las revisoras",
                "ies": "las instituciones",
            }.get(required_role, required_role)
            errors.append(
                f"Este cambio solo lo pueden ejecutar {role_label}."
            )

    errors.extend(root_turn_errors(user, obj))

    child_error = _check_children_rule(obj, target)
    if child_error:
        errors.append(child_error)

    errors.extend(entry_rule_errors(target, obj))

    if target.comment_type == "required" and not (comment and comment.strip()):
        errors.append(
            f"El status '{target.public_name}' requiere un comentario."
        )

    # Gancho de reglas propias del modelo (duck typing): el motor se
    # mantiene genérico; cada participante puede vetar la transición sin
    # que flow conozca su dominio (p.ej. periodo cerrado en el envío bp).
    hook = getattr(obj, 'validate_flow_transition', None)
    if callable(hook):
        errors.extend(hook(user, target))

    return errors


@transaction.atomic
def execute_transition(
    user,
    obj,
    target: Status,
    comment: str | None = None,
) -> FlowEvent:
    """
    Valida y ejecuta una transición. Guarda el FlowEvent y actualiza
    obj.status. Si target.propagates_up, propaga al padre.

    Lanza ValueError con lista de errores si la transición no es válida.
    """
    # TOCTOU: la vista leyó `obj` sin lock. Re-obtenemos la fila con
    # select_for_update() dentro de la transacción para serializar
    # transiciones concurrentes (usamos type(obj) por el modelo dinámico
    # del GenericForeignKey).
    locked = type(obj).objects.select_for_update().get(pk=obj.pk)

    errors = validate_transition(user, locked, target, comment)
    if errors:
        raise ValueError(errors)
    return _apply_transition(user, obj, locked, target, comment)


def _apply_transition(user, obj, locked, target: Status,
                      comment: str | None,
                      kind: str = KIND_FLOW) -> FlowEvent:
    """Efectos de una transición ya validada, compartidos por la normal y
    la válvula de admin: evento, status, propagación y señal."""
    from_status = locked.status
    event = record_status(user, locked, target, comment, kind)

    if target.propagates_up:
        parent = get_parent(locked)
        if parent is not None:
            _propagate_up(user, parent, target)
    if target.propagates_down:
        _propagate_down(user, locked, target)

    # La instancia de la vista debe reflejar el nuevo status (se
    # reserializa tras el retorno).
    obj.status = locked.status

    # Notificaciones (flow.notifications): solo la transición manual, no
    # la propagación. El receptor programa el envío con on_commit.
    transition_executed.send(
        sender=type(locked), user=user, obj=locked,
        from_status=from_status, target=target, comment=comment,
    )
    return event


def admin_target_names(group: str) -> list[str]:
    """Destinos de la válvula de admin en un grupo: lo que la
    revisión establece —destinos de las transiciones que salen de un
    status de rol reviewer— más los propios status de rol reviewer, que
    sirven para deshacer y devolverle el turno a la revisión. Se deriva
    del grafo sembrado; ningún nombre va escrito aquí. Orden del
    catálogo (`group`, `order`).

    Quedan fuera los status a los que no llega ninguna arista (p.ej. la
    fase de dictaminación final): solo se entra a ellos por una acción de
    dominio, que hace más que cambiar un status, y la válvula no la
    sustituye. Y los que `propagates_up`: los pone la IES con su propia
    acción y suben hasta la raíz, que la válvula nunca mueve; por ella
    llegarían como una petición que la IES no hizo.
    """
    reviewer = Status.objects.filter(group=group, role='reviewer')
    return list(
        Status.objects
        .filter(group=group, previous_statuses__isnull=False,
                propagates_up=False)
        .filter(Q(role='reviewer') | Q(previous_statuses__in=reviewer))
        .distinct()
        .order_by('order', 'name')
        .values_list('name', flat=True)
    )


def is_admin_event(event: FlowEvent) -> bool:
    """True si el evento es un cambio administrativo: lo
    escribió la válvula de admin o la reversión de una acción de dominio
    hecha por administración. Espejo de `flowStore.isAdminEvent`."""
    return event.kind == KIND_ADMIN


def validate_admin_transition(
    user,
    obj,
    target: Status,
    comment: str | None = None,
) -> list[str]:
    """Valida la válvula de admin sin ejecutarla.

    Salta el rol del status propio y `next_statuses` —terminales
    incluidos— y rechaza los destinos legales, que van por el menú;
    conserva la regla de hijos, las `entry_rules` de toda puerta
    (`flow.entry_rules.EVERY_DOOR_RULES`), el comentario obligatorio y
    el gancho del modelo. El permiso `is_admin` lo resuelve la vista. No
    pasa por `root_turn_errors` ni por el resto de las `entry_rules`: la
    válvula exige ella misma la raíz en rol reviewer, y existe justo para
    mover lo que el flujo normal no deja.
    """
    from flow.permissions import resolve_flow_root

    current: Status | None = obj.status
    if current is None:
        return ["El objeto no tiene status asignado."]

    root = resolve_flow_root(obj)
    if root is obj:
        return ["El cambio administrativo solo aplica a elementos dentro "
                "de un envío, nunca al envío mismo."]
    root_status = getattr(root, 'status', None)
    if root_status is None or root_status.role != 'reviewer':
        return ["El cambio administrativo solo es posible mientras el "
                "envío esté del lado de la revisión."]

    if (target.group != current.group
            or target.name not in admin_target_names(current.group)):
        return [f"'{target.public_name}' no es un destino válido para un "
                "cambio administrativo."]
    if target.name == current.name:
        return [f"El objeto ya está en '{target.public_name}'."]
    # Un destino legal va por el menú, que además exige el rol y las
    # `entry_rules` que la válvula salta.
    if current.next_statuses.filter(name=target.name).exists():
        return [f"'{target.public_name}' es una transición normal; usa el "
                "menú de estatus."]

    errors: list[str] = []
    if not target.applicable_models.filter(id=_ct(obj).id).exists():
        errors.append(
            f"'{target.public_name}' no aplica a este tipo de objeto.")

    child_error = _check_children_rule(obj, target)
    if child_error:
        errors.append(child_error)

    errors.extend(entry_rule_errors(target, obj, every_door_only=True))

    if not (comment and comment.strip()):
        errors.append("El cambio administrativo requiere un comentario.")

    hook = getattr(obj, 'validate_flow_transition', None)
    if callable(hook):
        errors.extend(hook(user, target))
    return errors


@transaction.atomic
def execute_admin_transition(
    user,
    obj,
    target: Status,
    comment: str | None = None,
) -> FlowEvent:
    """Válvula de admin: valida con
    `validate_admin_transition` y aplica los mismos efectos que
    `execute_transition`. Lanza ValueError con la lista de errores."""
    locked = type(obj).objects.select_for_update().get(pk=obj.pk)
    errors = validate_admin_transition(user, locked, target, comment)
    if errors:
        raise ValueError(errors)
    return _apply_transition(
        user, obj, locked, target, comment, KIND_ADMIN)


def _propagate_up(user, obj, status: Status) -> None:
    """
    Propaga status al padre sin pasar por validación manual.
    La propagación es automática: no requiere comentario ni rol.
    Se detiene si status no aplica al tipo del objeto, o si el objeto
    ya tiene ese status (evita bucles en auto-loops del seed).
    """
    ct = _ct(obj)
    if not status.applicable_models.filter(id=ct.id).exists():
        return
    if obj.status_id == status.name:
        return

    record_status(user, obj, status)

    if status.propagates_up:
        parent = get_parent(obj)
        if parent is not None:
            _propagate_up(user, parent, status)


def _propagate_down(user, parent, status: Status) -> None:
    """
    Propaga status a todos los descendientes de parent (recursivo) sin
    validación. Salta hijos donde status no aplica o que ya lo tienen
    (mismo criterio que _propagate_up). La jerarquía bp es de 2 niveles;
    ningún status cp/gen usa propagates_down, así que no recursar en un
    hijo ya en el status no deja nietos sin propagar en la práctica.
    """
    children = get_children(parent)
    if children is None:
        return
    for child in children:
        ct = _ct(child)
        if not status.applicable_models.filter(id=ct.id).exists():
            continue
        if child.status_id == status.name:
            continue
        record_status(user, child, status)
        _propagate_down(user, child, status)


def get_available_transitions(user, obj) -> QuerySet:
    """
    Status a los que el usuario puede mover obj desde su status actual.
    Filtra por rol del usuario y aplicabilidad al tipo del objeto.
    """
    current: Status | None = obj.status
    if current is None or current.role is None:
        return Status.objects.none()
    if get_user_flow_role(user) != current.role:
        return Status.objects.none()
    ct = _ct(obj)
    return current.next_statuses.filter(applicable_models=ct)


def assign_auto_status(user, obj) -> FlowEvent | None:
    """
    Aplica el cambio de status que trae guardar contenido: `obj` y cada
    ancestro cuyo status declare `on_save` pasan a ese status (p.ej. el
    primer guardado lleva «Por iniciar» a «En llenado» y «Requiere
    ajustes» a «En ajustes»; un «Completado» que se modifica vuelve a
    «En llenado»). Así un objeto marcado nunca difiere de lo que se
    comprobó al marcarlo, y la captura arranca su ronda sola.

    El catálogo decide todo: aquí no hay nombres de status, y un status
    sin `on_save` no se mueve. Los ancestros se recorren aunque el objeto
    no cambie: el contenido de un hijo también es el de su padre. No
    sigue `propagates_up`: un hijo que vuelve a «En llenado» no debe
    llevarse al eje en ajustes de vuelta a la primera ronda.

    La llama la vista o el servicio de captura con la persona usuaria de
    la IES que guarda. Devuelve el FlowEvent de `obj`, o None si su
    status no cambió.
    """
    if not is_flow_participant(obj):
        return None
    event = _apply_on_save(user, obj)
    parent = get_parent(obj)
    while parent is not None:
        _apply_on_save(user, parent)
        parent = get_parent(parent)
    return event


def _apply_on_save(user, obj) -> FlowEvent | None:
    target = obj.status.on_save
    if target is None:
        return None
    if not target.applicable_models.filter(id=_ct(obj).id).exists():
        return None
    return record_status(user, obj, target, kind=KIND_DOMAIN)


@transaction.atomic
def assign_status_tree(user, obj, status: Status,
                       comment: str | None = None) -> list[FlowEvent]:
    """
    Fija `status` en `obj` y en TODOS sus descendientes, sin validar
    rol, `next_statuses` ni regla de hijos, registrando un FlowEvent por
    cada objeto que cambia. No propaga hacia arriba ni emite
    `transition_executed`.

    Es la puerta del dominio, no del menú de transiciones: la usa
    `answer.services` cuando la respuesta a la pregunta inicial de un
    observable decide por sí sola el destino de sus grupos
    (`cp_not_present` y la vuelta a `cp_filling`). A diferencia de
    `_propagate_down`, recursa siempre —un hijo que ya tiene el status
    puede tener nietos que no—.
    """
    locked = type(obj).objects.select_for_update().get(pk=obj.pk)
    events: list[FlowEvent] = []
    _force_status(user, locked, status, comment, events)
    obj.status = locked.status
    return events


def _force_status(user, obj, status: Status, comment, events: list) -> None:
    ct = _ct(obj)
    if (status.applicable_models.filter(id=ct.id).exists()
            and obj.status_id != status.name):
        events.append(
            record_status(user, obj, status, comment, KIND_DOMAIN))
    children = get_children(obj)
    if children is None:
        return
    for child in children.select_related('status'):
        _force_status(user, child, status, None, events)
