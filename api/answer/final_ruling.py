"""
Dictaminación final del cuestionario principal (adr-0031): la acción de
dominio que la inicia y la reversión de administración.

Ninguna de las dos es una transición del menú: la fase no tiene aristas
de entrada y su inicio mueve también a los hijos no resueltos, cosa que
una transición no hace. Las dos escriben con `flow.services.
record_status` (evento por objeto movido, historial incluido) y no
pasan por rol, grafo ni regla de hijos.

- Inicio: cualquier revisora, desde cualquier status del eje (salvo la
  fase misma), con motivo obligatorio. Mueve a `cp_final_ruling` el eje
  y cada observable y grupo que no esté resuelto (público o terminal en
  el catálogo: aprobado, resuelto por dictamen o sin la medida). El
  motivo va en el evento del eje, marcado como acción de dominio
  (`FlowEvent.kind`), y la fase lo protege (`comment_protected`): se
  corrige, no se borra. Correo a la IES.
- Reversión: solo administración, mientras el eje siga en la fase, con
  motivo. Lee los eventos que dejó el último inicio y devuelve cada
  objeto movido a su status anterior, también los ya resueltos dentro
  de la fase. Los dictámenes se conservan; la IES solo los ve en los
  grupos que lleguen a «Resuelto por dictamen». Cada evento queda como cambio administrativo. Si el turno del
  eje vuelve a la IES, le llega el correo de siempre.
"""
from django.contrib.contenttypes.models import ContentType
from django.db import transaction

from answer.models import GroupResponse, ObservableResponse
from flow.models import KIND_ADMIN, KIND_DOMAIN, FlowEvent, Status
from flow.services import record_status
from flow.signals import transition_executed

PHASE = 'cp_final_ruling'


def is_resolved(status: Status) -> bool:
    """Lo que el inicio no toca: público (aprobado o resuelto por
    dictamen) o terminal (sin la medida)."""
    return status.is_public or status.role is None


class FinalRulingError(ValueError):
    """La acción no procede; `args[0]` es la lista de razones (mismo
    contrato que el motor)."""


def start_errors(user, axis_value, comment: str | None) -> list[str]:
    if not getattr(user, 'is_reviewer', False):
        return ['Solo la revisión inicia la dictaminación final.']
    if axis_value.status_id == PHASE:
        return ['El eje ya está en dictaminación final.']
    if not (comment and comment.strip()):
        return ['Indica el motivo para iniciar la dictaminación final.']
    return []


def _tree(axis_value) -> list:
    """Observables y grupos del eje, en orden, con su status."""
    rows = []
    observables = (ObservableResponse.objects
                   .filter(axis_value=axis_value)
                   .select_related('status')
                   .order_by('observable__order'))
    for observable in observables:
        rows.append(observable)
        rows.extend(observable.statuses.select_related('status')
                    .order_by('question_type__order'))
    return rows


@transaction.atomic
def start_final_ruling(user, axis_value, comment: str) -> list[FlowEvent]:
    """Inicia la fase en el eje. Devuelve los eventos de status creados
    (el del eje primero). Lanza `FinalRulingError`."""
    from flow.notifications import schedule_ies_notification

    # Sin `select_related`: el FOR UPDATE también bloquearía la fila del
    # status, que comparten todos los ejes.
    locked = type(axis_value).objects.select_for_update().get(
        pk=axis_value.pk)
    errors = start_errors(user, locked, comment)
    if errors:
        raise FinalRulingError(errors)
    phase = Status.objects.get(name=PHASE)
    events = [record_status(
        user, locked, phase, comment.strip(), KIND_DOMAIN)]
    for obj in _tree(locked):
        if not is_resolved(obj.status):
            events.append(record_status(
                user, obj, phase, kind=KIND_DOMAIN))
    axis_value.status = locked.status
    schedule_ies_notification(user, locked, phase, comment.strip())
    return events


def _start_event(axis_value) -> FlowEvent | None:
    return (FlowEvent.objects
            .filter(content_type=ContentType.objects.get_for_model(
                axis_value), object_id=axis_value.pk, to_status_id=PHASE)
            .order_by('-created_at', '-pk').first())


def revert_errors(user, axis_value, comment: str | None) -> list[str]:
    if not getattr(user, 'is_admin', False):
        return ['Solo una cuenta de administración revierte la '
                'dictaminación final.']
    if axis_value.status_id != PHASE:
        return ['Solo se revierte mientras el eje siga en dictaminación '
                'final.']
    if _start_event(axis_value) is None:
        return ['No se encontró el inicio de la dictaminación final de '
                'este eje.']
    if not (comment and comment.strip()):
        return ['Indica el motivo para revertir la dictaminación final.']
    return []


def _moved_children(axis_value, since) -> list[tuple]:
    """(objeto, status anterior) de cada hijo que el inicio movió: sus
    eventos hacia la fase posteriores al evento de inicio del eje. Solo
    la acción de dominio lleva a la fase (no hay aristas hacia ella)."""
    moved = []
    for model, ids in (
            (ObservableResponse, ObservableResponse.objects.filter(
                axis_value=axis_value).values_list('pk', flat=True)),
            (GroupResponse, GroupResponse.objects.filter(
                observable_response__axis_value=axis_value
            ).values_list('pk', flat=True))):
        events = (FlowEvent.objects
                  .filter(content_type=ContentType.objects.get_for_model(
                      model), object_id__in=list(ids), to_status_id=PHASE,
                          created_at__gte=since)
                  .select_related('from_status')
                  .order_by('created_at', 'pk'))
        previous = {event.object_id: event.from_status for event in events}
        for obj in model.objects.filter(pk__in=previous).select_related(
                'status'):
            moved.append((obj, previous[obj.pk]))
    return moved


@transaction.atomic
def revert_final_ruling(user, axis_value, comment: str) -> list[FlowEvent]:
    """Deshace el último inicio de la fase en el eje. Devuelve los
    eventos creados. Lanza `FinalRulingError`."""
    # Sin `select_related`, como en el inicio.
    locked = type(axis_value).objects.select_for_update().get(
        pk=axis_value.pk)
    errors = revert_errors(user, locked, comment)
    if errors:
        raise FinalRulingError(errors)
    comment = comment.strip()
    start = _start_event(locked)
    events = []
    for obj, previous in _moved_children(locked, start.created_at):
        if previous is not None and obj.status_id != previous.name:
            events.append(record_status(
                user, obj, previous, comment, KIND_ADMIN))
    from_status = locked.status
    target = start.from_status
    events.insert(0, record_status(
        user, locked, target, comment, KIND_ADMIN))
    axis_value.status = locked.status
    # Mismo aviso que una transición manual: correo si el turno del eje
    # vuelve a la IES (`flow.notifications._should_notify`).
    transition_executed.send(
        sender=type(locked), user=user, obj=locked,
        from_status=from_status, target=target, comment=comment)
    return events
