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

NOT_IES_TURN_MESSAGE = (
    'El eje no está en turno de tu institución; no puedes cambiar la '
    'respuesta inicial ahora.')
CLOSED_AXIS_MESSAGE = (
    'El eje ya está cerrado (aprobado o resuelto por dictamen): la '
    'respuesta inicial ya no se cambia. Si necesitas corregir un bloque '
    'de preguntas, solicita su reajuste desde el bloque.')


OBSERVABLE_REVIEWED_MESSAGE = (
    'No puedes indicar que no cuentas con la medida: el observable ya pasó '
    'por la revisión o la espera. Lo revisado se corrige bloque por '
    'bloque: mientras el eje esté en ajustes, retoma el bloque; con el eje '
    'cerrado, solicita su reajuste.')

PRELIMINARY_PENDING_MESSAGE = (
    'No puedes indicar que no cuentas con la medida mientras el '
    'observable espera su revisión preliminar. Primero cancela la '
    'solicitud modificando uno de sus bloques de preguntas.')


def review_active_message(count: int) -> str:
    """Por qué no se puede negar la medida con bloques ya revisados."""
    blocks = ('uno de sus bloques de preguntas ya pasó' if count == 1
              else f'{count} de sus bloques de preguntas ya pasaron')
    return (
        f'No puedes indicar que no cuentas con la medida: {blocks} por la '
        'revisión. Lo revisado se corrige bloque por bloque: mientras el '
        'eje esté en ajustes, retoma el bloque; con el eje cerrado, '
        'solicita su reajuste.')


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
    if axis_status.role != 'ies':
        return [NOT_IES_TURN_MESSAGE]
    # «Sin la medida» es definitivo una vez cerrado el eje: el cierre ya
    # contó ese cero.
    if axis_status.is_public:
        return [CLOSED_AXIS_MESSAGE]
    if answer == INIT_NO and observable_response.init_answer != INIT_NO:
        # Los grupos sin captura nacen en cp_approved: no son revisión.
        count = observable_response.statuses.filter(
            status__review_started=True,
            question_type__model_response__isnull=False).count()
        if count:
            return [review_active_message(count)]
        # El status del observable también lleva la revisión: un bloque
        # que pasó por ella y se volvió a marcar «Completado» ya no la
        # muestra, pero su observable sí (p. ej. «Preliminar aprobado»).
        own_status = observable_response.status
        if own_status.review_started:
            # Una solicitud que espera a la revisión y que se cancela al
            # guardar (su `on_save` sale de la revisión) no se corrige
            # bloque por bloque: basta con retirarla.
            on_save = own_status.on_save
            if on_save is not None and not on_save.review_started:
                return [PRELIMINARY_PENDING_MESSAGE]
            return [OBSERVABLE_REVIEWED_MESSAGE]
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
    - Cualquier otro cambio es un guardado de contenido del observable:
      `assign_auto_status` aplica el `on_save` del catálogo al observable
      y a sus ancestros (el primer «Sí» arranca la captura; un observable
      completado vuelve a «En llenado»).

    La misma respuesta otra vez no mueve nada.
    Devuelve los FlowEvent generados. Lanza `InitValueError`.
    """
    errors = init_value_errors(user, observable_response, answer)
    if errors:
        raise InitValueError(errors)

    previous = observable_response.init_answer
    if answer == previous:
        return []
    observable_response.init_answer = answer
    observable_response.save(update_fields=['init_answer'])
    events: list = []

    if answer == INIT_NO:
        events += assign_status_tree(
            user, observable_response, Status.objects.get(name=NOT_PRESENT))
        # El eje también recibe el guardado (p.ej. su primer «No»).
        event = assign_auto_status(user, observable_response.axis_value)
    else:
        if previous == INIT_NO:
            events += assign_status_tree(
                user, observable_response,
                Status.objects.get(name=FILLING))
            events += _approve_groups_without_capture(
                user, observable_response)
        event = assign_auto_status(user, observable_response)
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
