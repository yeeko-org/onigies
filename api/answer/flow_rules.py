"""
`entry_rules` del flujo `cp` (registro: `flow.entry_rules.RULES`).

Cada regla es `(obj) -> list[str]` con los faltantes en español; lista
vacía = cumple. El motor no sabe de qué status viene el objeto, así que
las reglas leen el status actual del objeto (todavía el de origen) y el
del eje. Una regla que no aplica al modelo del objeto devuelve `[]`: el
mismo status destino se comparte entre eje, observable y grupo.

El estado del eje se lee de las banderas del catálogo, no de nombres:
cerrado = `is_public` (aprobado o resuelto por dictamen); abierto del
lado de la IES en una ronda de ajustes = rol `ies`, no público y ya
pasado por la revisión (`review_started`).

Gemelas en `nuxt/app/composables/flowRules.js`, con los mismos nombres y
textos.
"""
from answer.group_validation import listed
from answer.rulings import (
    NO_RULING_MESSAGE, RULED, group_has_ruling, ruled_candidates,
    ruling_errors, ruling_in_force)

APPROVED = 'cp_approved'
POSTPONED = 'cp_postponed'

READJUST_GROUP_ONLY = (
    'El reajuste se solicita sobre cada bloque de preguntas; el '
    'observable y el eje lo reciben solos.')
READJUST_AXIS_OPEN = (
    'Solo se solicita reajuste con el eje cerrado (aprobado o resuelto '
    'por dictamen). Si el eje está en ajustes, un bloque aprobado se '
    'retoma directamente; si está del lado de la revisión, espera a que '
    'lo resuelva.')
REOPEN_GROUP_ONLY = (
    'Solo un bloque de preguntas aprobado se retoma directamente; el '
    'observable y el eje siguen a sus bloques.')
REOPEN_AXIS_CLOSED = (
    'Un bloque aprobado se retoma directamente solo mientras el eje esté '
    'en ajustes; con el eje cerrado, solicita un reajuste.')
NO_RULED_CHILD = (
    'Para resolver por dictamen hace falta al menos un elemento resuelto '
    'por dictamen; si todo se aprobó, usa «Aprobar».')
NO_POSTPONED_GROUP = (
    'Para pedir revisión preliminar hace falta al menos un bloque de '
    'preguntas en «Pospuesta»; si ya completaste todos, marca el '
    'observable como completado.')
AXIS_HAS_RULED = (
    'Este eje tiene respuestas con un dictamen vigente: no se devuelve a '
    'la institución mientras lo conserven. Mantén el cierre, aprueba lo '
    'declarado en esos bloques (se descarta su dictamen) o inicia de '
    'nuevo la dictaminación final para corregirlo.')


def _is_group(obj) -> bool:
    from answer.models import GroupResponse
    return isinstance(obj, GroupResponse)


def _axis(obj):
    """El eje (raíz) de un eje, observable o grupo."""
    from flow.permissions import resolve_flow_root
    return resolve_flow_root(obj)


def axis_is_closed(axis_status) -> bool:
    """Eje cerrado: aprobado o resuelto por dictamen."""
    return axis_status is not None and axis_status.is_public


def axis_in_adjustment(axis_status) -> bool:
    """Eje abierto del lado de la IES en una ronda de ajustes."""
    return (axis_status is not None and axis_status.role == 'ies'
            and not axis_status.is_public and axis_status.review_started)


def readjust_closed_axis(obj) -> list[str]:
    """`cp_voluntary_readjust`: solo a mano sobre un grupo, y solo con el
    eje cerrado. La propagación hacia el observable y el eje no pasa por
    aquí (el motor no evalúa reglas al propagar)."""
    if not _is_group(obj):
        return [READJUST_GROUP_ONLY]
    if not axis_is_closed(_axis(obj).status):
        return [READJUST_AXIS_OPEN]
    return []


def reopen_approved_group(obj) -> list[str]:
    """`cp_in_adjustment` desde `cp_approved`: la IES retoma un grupo
    aprobado sin autorización mientras el eje está en ajustes de su
    lado. Desde cualquier otro origen la regla no aplica."""
    if obj.status_id != APPROVED:
        return []
    if not _is_group(obj):
        return [REOPEN_GROUP_ONLY]
    if not axis_in_adjustment(_axis(obj).status):
        return [REOPEN_AXIS_CLOSED]
    return []


def nothing_ruled_in_axis(obj) -> list[str]:
    """`cp_need_changes`: nada vuelve a la IES mientras algún grupo del
    eje conserve un dictamen vigente (`ruling_in_force`), en eje,
    observable y grupo. No se lee el status: el reajuste del único bloque
    resuelto lo saca de «Resuelto por dictamen» con su dictamen intacto.
    La IES no borra dictámenes, así que solo la revisión levanta el
    candado, aprobando lo declarado; sin dictamen vigente el eje se
    devuelve como cualquier otro. Los candidatos son los grupos que
    alguna vez llegaron a «Resuelto por dictamen»."""
    if any(ruling_in_force(group)
           for group in ruled_candidates(_axis(obj))):
        return [AXIS_HAS_RULED]
    return []


def has_postponed_group(obj) -> list[str]:
    """`cp_partial` (solo del observable): la revisión preliminar es de
    un observable con algo pospuesto; con todo completado se marca
    «Completado». Cuentan solo los bloques con captura. Fuera del
    observable no aplica: el motor ya rechaza el status por modelo y
    sigue evaluando reglas, así que aquí no se lee nada del objeto."""
    from answer.models import ObservableResponse

    if not isinstance(obj, ObservableResponse):
        return []
    postponed = obj.statuses.filter(
        status_id=POSTPONED,
        question_type__model_response__isnull=False)
    return [] if postponed.exists() else [NO_POSTPONED_GROUP]


def group_ruling_ready(obj) -> list[str]:
    """`cp_ruled` en un grupo: al menos un dictamen distinto a lo
    declarado, y cada pregunta con valor otorgado (declarado o
    dictaminado) dentro de los topes de la captura (`ruling_errors`)."""
    if not _is_group(obj):
        return []
    if not group_has_ruling(obj):
        return [NO_RULING_MESSAGE]
    return listed(ruling_errors(obj))


def has_ruled_child(obj) -> list[str]:
    """`cp_ruled` en observable y eje: al menos un hijo resuelto por
    dictamen (la regla de hijos ya exige que los demás estén cerrados)."""
    from flow.registry import get_children

    if _is_group(obj):
        return []
    children = get_children(obj)
    if children is None or not children.filter(status_id=RULED).exists():
        return [NO_RULED_CHILD]
    return []
