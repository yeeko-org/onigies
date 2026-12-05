"""
`entry_rules` del flujo `cp` (registro: `flow.entry_rules.RULES`).

Cada regla es `(obj) -> list[str]` con los faltantes en español; lista
vacía = cumple. El motor no sabe de qué status viene el objeto, así que
las reglas leen el status actual del objeto (todavía el de origen) y el
del eje. Una regla que no aplica al modelo del objeto devuelve `[]`: el
mismo status destino se comparte entre eje, observable y grupo.

Gemelas en `nuxt/app/composables/flowRules.js`, con los mismos nombres.
"""
from answer.rulings import NO_RULING_MESSAGE, group_has_ruling, ruling_errors

APPROVED = 'cp_approved'
RULED = 'cp_ruled'
# El eje cerrado: solo desde aquí la IES pide reajuste.
CLOSED_AXIS_STATUSES = frozenset({APPROVED, RULED})
# El eje abierto del lado de la IES: aquí retoma un grupo aprobado sin
# pedir autorización.
OPEN_AXIS_STATUSES = frozenset({'cp_need_changes', 'cp_in_adjustment'})

READJUST_GROUP_ONLY = (
    'El reajuste se solicita sobre cada bloque de preguntas; el '
    'observable y el eje lo reciben solos.')
READJUST_AXIS_OPEN = (
    'Solo se solicita reajuste con el eje cerrado (aprobado o resuelto '
    'por dictamen). Si el eje está en ajustes, retoma el bloque '
    'directamente; si está en revisión, espera a que te lo devuelvan.')
REOPEN_GROUP_ONLY = (
    'Solo un bloque de preguntas aprobado se retoma directamente; el '
    'observable y el eje siguen a sus bloques.')
REOPEN_AXIS_CLOSED = (
    'Un bloque aprobado se retoma directamente solo mientras el eje esté '
    'en ajustes; con el eje cerrado, solicita un reajuste.')
NO_RULED_CHILD = (
    'Para resolver por dictamen hace falta al menos un elemento resuelto '
    'por dictamen; si todo se aprobó, usa «Aprobar».')


def _is_group(obj) -> bool:
    from answer.models import GroupResponse
    return isinstance(obj, GroupResponse)


def _axis_status(group) -> str | None:
    return group.observable_response.axis_value.status_id


def readjust_closed_axis(obj) -> list[str]:
    """`cp_voluntary_readjust`: solo a mano sobre un grupo, y solo con el
    eje cerrado. La propagación hacia el observable y el eje no pasa por
    aquí (el motor no evalúa reglas al propagar)."""
    if not _is_group(obj):
        return [READJUST_GROUP_ONLY]
    if _axis_status(obj) not in CLOSED_AXIS_STATUSES:
        return [READJUST_AXIS_OPEN]
    return []


def reopen_approved_group(obj) -> list[str]:
    """`cp_in_adjustment` desde `cp_approved`: la IES retoma un grupo
    aprobado sin autorización mientras el eje está abierto de su lado.
    Desde cualquier otro origen la regla no aplica."""
    if obj.status_id != APPROVED:
        return []
    if not _is_group(obj):
        return [REOPEN_GROUP_ONLY]
    if _axis_status(obj) not in OPEN_AXIS_STATUSES:
        return [REOPEN_AXIS_CLOSED]
    return []


def group_ruling_ready(obj) -> list[str]:
    """`cp_ruled` en un grupo: al menos un dictamen distinto a lo
    declarado y valores finales dentro de los topes de la captura."""
    if not _is_group(obj):
        return []
    if not group_has_ruling(obj):
        return [NO_RULING_MESSAGE]
    return ruling_errors(obj)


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
