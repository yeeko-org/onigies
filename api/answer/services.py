"""
Reglas de dominio de la captura del cuestionario principal (`cp`).

La pregunta inicial de cada observable («¿cuenta con la medida?») decide
sola el destino de sus grupos: un «No» vale cero, es terminal y no se
revisa (`cp_not_present`); volver a «Sí» o a «Parcialmente» reabre la
captura (`cp_filling`). «Parcialmente» sigue en todo la rama del «Sí»
(adr-0033): la pregunta inicial no puntúa, solo abre las preguntas.
Ninguno de esos movimientos es una transición del menú: los ejecuta
este módulo a través de `flow.services.assign_status_tree`.
"""
from django.db import transaction

from answer.models import INIT_NO
from flow.models import Status
from flow.permissions import user_can_act_on_flow_object
from flow.services import (
    assign_auto_status, assign_status_tree, get_user_flow_role)
from survey.cp_gate import capture_lock_errors

NOT_PRESENT = 'cp_not_present'
FILLING = 'cp_filling'

# Un grupo en cualquiera de estos status ya pasó por la revisión o la
# está esperando: negar la medida borraría ese trabajo de una vez.
REVIEW_ACTIVE_STATUSES = frozenset({
    'cp_need_changes', 'cp_in_adjustment', 'cp_adjusted', 'cp_approved',
    'cp_partial', 'cp_partial_approved', 'cp_final_ruling', 'cp_ruled',
})

REVIEW_ACTIVE_MESSAGE = (
    'No puedes indicar que no cuentas con la medida: {count} de sus '
    'bloques ya están en revisión o revisados. Si necesitas cambiar la '
    'respuesta, solicita un reajuste del eje.')
NOT_IES_TURN_MESSAGE = (
    'El eje no está en turno de tu institución; no puedes cambiar la '
    'respuesta inicial ahora.')


class InitValueError(ValueError):
    """La respuesta inicial no se puede cambiar; `args[0]` es la lista
    de razones (mismo contrato que el motor)."""


def init_value_errors(user, observable_response,
                      answer: str | None) -> list[str]:
    """Por qué la persona usuaria no puede fijar `answer` hoy."""
    if not user_can_act_on_flow_object(user, observable_response):
        return ['No tienes acceso a este observable.']
    if get_user_flow_role(user) != 'ies':
        return ['Solo la institución responde la pregunta inicial.']
    errors = capture_lock_errors(user, observable_response.survey)
    if errors:
        return errors
    axis_status = observable_response.axis_value.status
    if axis_status is None or axis_status.role != 'ies':
        return [NOT_IES_TURN_MESSAGE]
    if answer == INIT_NO and observable_response.init_answer != INIT_NO:
        # Los grupos sin captura nacen en cp_approved: no son revisión.
        count = observable_response.statuses.filter(
            status_id__in=REVIEW_ACTIVE_STATUSES,
            question_type__model_response__isnull=False).count()
        if count:
            return [REVIEW_ACTIVE_MESSAGE.format(count=count)]
    return []


@transaction.atomic
def set_init_value(user, observable_response,
                   answer: str | None) -> list:
    """Guarda la respuesta a la pregunta inicial (`init_answer`) y mueve
    el árbol.

    - «No»: observable y todos sus grupos a `cp_not_present`; las
      respuestas tipadas capturadas se conservan por si la IES se
      arrepiente.
    - Salir del «No» (a «Sí», «Parcialmente» o nulo): de vuelta a
      `cp_filling`, salvo los grupos sin captura, que regresan a
      `cp_approved`.
    - «Sí» o «Parcialmente» por primera vez: el observable arranca la
      captura (`assign_auto_status`, que sube al eje).

    El eje solo se promueve desde su reposo (`cp_pre_start`): un eje en
    corrección no cambia de status por esta vía.
    Devuelve los FlowEvent generados. Lanza `InitValueError`.
    """
    errors = init_value_errors(user, observable_response, answer)
    if errors:
        raise InitValueError(errors)

    previous = observable_response.init_answer
    observable_response.init_answer = answer
    observable_response.save(update_fields=['init_answer'])
    events: list = []

    if answer == INIT_NO:
        if previous != INIT_NO:
            events += assign_status_tree(
                user, observable_response,
                Status.objects.get(name=NOT_PRESENT))
    elif previous == INIT_NO:
        events += assign_status_tree(
            user, observable_response, Status.objects.get(name=FILLING))
        events += _approve_groups_without_capture(user, observable_response)
    elif answer is not None:
        event = assign_auto_status(user, observable_response)
        if event is not None:
            events.append(event)

    event = assign_auto_status(user, observable_response.axis_value)
    if event is not None:
        events.append(event)
    return events


def _approve_groups_without_capture(user, observable_response) -> list:
    """Devuelve a `cp_approved` los grupos cuyo tipo no tiene contenido
    capturable (hoy `population`, cuyo dato vive en información base)
    cuando el observable sale del «No», que los había llevado a
    `cp_not_present` con el resto del árbol.

    Nacen aprobados (`answer.models.provision_cp_responses`): no reciben
    PATCH ni revisión, y un grupo en `cp_filling` frenaría al observable
    en la regla de hijos. El criterio es del catálogo
    (`QuestionType.model_response` nulo), no el nombre del tipo.
    """
    from answer.models import CP_WITHOUT_CAPTURE_STATUS

    approved = Status.objects.get(name=CP_WITHOUT_CAPTURE_STATUS)
    events = []
    groups = observable_response.statuses.filter(
        question_type__model_response__isnull=True,
    ).exclude(status_id=CP_WITHOUT_CAPTURE_STATUS)
    for group in groups.select_related('status'):
        events += assign_status_tree(user, group, approved)
    return events
