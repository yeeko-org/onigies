"""
Control de pertenencia institucional para el motor de flujo.

Los seis modelos participantes cuelgan siempre de una institución a
través de la raíz de su jerarquía (GoodPracticePackage, AxisValue o
GeneralPackage), y las tres raíces tienen un FK `survey` cuyo
`institution` es la dueña. Subimos por el registry hasta la raíz y de
ahí resolvemos la institución.

Regla: las personas revisoras (is_reviewer) pueden actuar sobre
cualquier objeto; las personas de una IES solo sobre objetos de su
propia institución.
"""
from rest_framework.permissions import BasePermission

from flow.registry import get_parent, resolve_flow_owner


def resolve_flow_root(obj):
    """Raíz de la jerarquía del objeto (el paquete o el AxisValue)."""
    root = obj
    parent = get_parent(root)
    while parent is not None:
        root = parent
        parent = get_parent(root)
    return root


def resolve_flow_institution(obj):
    """Institución dueña de un objeto del flujo, o None si no se resuelve."""
    survey = getattr(resolve_flow_root(obj), 'survey', None)
    if survey is None:
        return None
    return getattr(survey, 'institution', None)


def user_can_act_on_flow_object(user, obj) -> bool:
    """True si la persona usuaria puede actuar sobre el objeto del flujo."""
    if not user or not user.is_authenticated:
        return False
    if user.is_reviewer:
        return True
    institution = resolve_flow_institution(obj)
    if institution is None:
        return False
    return user.institution_id == institution.pk


def user_can_edit_flow_content(user, obj) -> bool:
    """True si la persona usuaria puede editar HOY el contenido del objeto.

    Espejo servidor de `flowStore.canEditContent`: el status propio debe
    ser `content_editable` y el turno lo manda la RAÍZ de la jerarquía
    (una vez enviado el paquete, ningún descendiente es editable aunque
    su propio status siga siendo de la IES).
    """
    if not user_can_act_on_flow_object(user, obj):
        return False
    own_status = getattr(obj, 'status', None)
    if own_status is None or not own_status.content_editable:
        return False
    if not user_holds_root_turn(user, obj):
        return False
    return not content_lock_errors(user, resolve_flow_root(obj))


def user_can_edit_rulings(user, obj) -> bool:
    """True si la persona revisora puede escribir HOY el valor final
    (dictamen) del contenido del objeto: gemela de
    `user_can_edit_flow_content` para la revisión. El status propio debe
    ser `ruling_editable` y la raíz estar en su turno; la compuerta de
    respuesta no la alcanza, como al resto de la revisión.
    """
    if not user or not user.is_authenticated or not user.is_reviewer:
        return False
    own_status = getattr(obj, 'status', None)
    if own_status is None or not own_status.ruling_editable:
        return False
    return user_holds_root_turn(user, obj)


def user_can_write_content(user, obj) -> bool:
    """La única respuesta a «¿puede esta persona escribir hoy en este
    objeto?»: la IES, su contenido (`user_can_edit_flow_content`); la
    revisión, el dictamen (`user_can_edit_rulings`)."""
    if user and user.is_authenticated and user.is_reviewer:
        return user_can_edit_rulings(user, obj)
    return user_can_edit_flow_content(user, obj)


def user_holds_root_turn(user, obj) -> bool:
    """True si la RAÍZ del objeto está del lado de la persona usuaria
    (rol del status de la raíz == su rol de flujo).

    Es el turno que gobierna lo que se escribe sobre todo el árbol:
    contenido, comentarios del timeline (alta, edición y borrado) y el
    campo privado de los criterios bp. Una raíz terminal (`role=None`)
    no es de nadie.
    """
    from flow.services import get_user_flow_role

    root_status = getattr(resolve_flow_root(obj), 'status', None)
    if root_status is None or root_status.role is None:
        return False
    return root_status.role == get_user_flow_role(user)


def round_started_at(root, role):
    """Momento en que la raíz entró por última vez al lado `role`: el
    evento más reciente de la raíz cuyo destino es de ese rol y cuyo
    origen no lo era. Los movimientos dentro del mismo lado (la
    propagación de `cp_filling` al eje, `cp_sent` → `cp_in_review`) no
    abren ronda: si contaran, un comentario se congelaría en pleno
    turno. None si la raíz nunca ha cambiado de lado (primera ronda).
    """
    from django.contrib.contenttypes.models import ContentType
    from flow.models import FlowEvent

    return (FlowEvent.objects
            .filter(content_type=ContentType.objects.get_for_model(root),
                    object_id=root.pk, to_status__role=role)
            .exclude(from_status__role=role)
            .order_by('-created_at')
            .values_list('created_at', flat=True)
            .first())


def content_lock_errors(user, root) -> list[str]:
    """Razones por las que la raíz tiene el contenido cerrado hoy, más
    allá del turno: gancho `content_lock_errors(user)` del modelo raíz
    (duck typing, como `validate_flow_transition`). Así el eje del
    cuestionario aplica su compuerta de respuesta a todo lo que cuelga
    de él —captura, respuesta inicial, adjuntos— sin que `flow` conozca
    la regla. Lista vacía = sin candado.
    """
    hook = getattr(root, 'content_lock_errors', None)
    if not callable(hook):
        return []
    return hook(user)


ROOT_NOT_SENT_MESSAGE = (
    'La institución aún no ha enviado esto a revisión; la revisión podrá '
    'actuar sobre esta respuesta cuando lo envíe.')
ROOT_IN_REVIEW_MESSAGE = (
    'Esto está en turno de la revisión; podrás actuar sobre esta '
    'respuesta cuando la revisión te lo devuelva.')
ROOT_CLOSED_MESSAGE = 'El envío ya está cerrado; no admite más cambios.'


def root_turn_errors(user, obj) -> list[str]:
    """Por qué la persona usuaria no puede transicionar hoy un
    descendiente: la RAÍZ gobierna el turno de todo el árbol, en los dos
    sentidos (adr-0032).

    El rol del status propio dice quién mueve cada objeto, pero un hijo
    convive con la raíz en el turno del otro lado: un grupo completado
    tiene rol reviewer antes de que la IES envíe el eje, y uno devuelto
    con ajustes tiene rol ies mientras el eje sigue en revisión. Esta
    regla es la restricción adicional que cierra esas dos ventanas; la
    aplica el motor (`validate_transition`) a todo participante, sin
    ganchos por sección. Es la misma regla de turno que
    `user_holds_root_turn` usa para el contenido y los comentarios, así
    que una raíz terminal tampoco deja mover a sus hijos.

    El mensaje lo nombra la raíz (duck typing, con respaldo genérico):
    `root_not_sent_message` cuando la raíz espera a la IES,
    `root_in_review_message` cuando espera a la revisión. Lista vacía
    para las raíces y con la raíz en el turno de quien actúa.
    """
    from flow.services import get_user_flow_role

    root = resolve_flow_root(obj)
    if root is obj:
        return []
    root_role = getattr(getattr(root, 'status', None), 'role', None)
    if root_role is not None and root_role == get_user_flow_role(user):
        return []
    if root_role == 'ies':
        return [getattr(root, 'root_not_sent_message', ROOT_NOT_SENT_MESSAGE)]
    if root_role == 'reviewer':
        return [getattr(
            root, 'root_in_review_message', ROOT_IN_REVIEW_MESSAGE)]
    return [ROOT_CLOSED_MESSAGE]


class IsFlowInstitutionOwnerOrReviewer(BasePermission):
    """Pertenencia institucional a nivel de objeto para los ViewSets de
    modelos participantes del flujo (p.ej. GoodPracticePackage).

    Las lecturas por lista se restringen en `get_queryset()` del ViewSet;
    aquí se cubre el acceso por objeto (retrieve y acciones detail). Un
    satélite (p.ej. FeatureGoodPractice) no tiene `flow_parent`: se
    resuelve antes por su `flow_delegate`, o la IES no llegaría a la raíz.
    """

    def has_object_permission(self, request, view, obj) -> bool:
        return user_can_act_on_flow_object(
            request.user, resolve_flow_owner(obj))