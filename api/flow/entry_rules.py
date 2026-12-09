"""
Registro gemelo de las `entry_rules` del catálogo de status.

`Status.entry_rules` nombra las reglas que un objeto debe cumplir para
ENTRAR a ese status. El navegador las evalúa con su propio registro
(`nuxt/app/composables/flowRules.js`) para pre-bloquear el menú; este
registro, con los mismos nombres, hace que el motor las exija también en
el POST. Si se agrega una regla, se agrega en los dos lados.

Cada regla es una ruta importable a una función `(obj) -> list[str]` con
los faltantes en español (lista vacía = cumple). Viven en el dominio de
su sección, no en `flow`: el motor solo las busca por nombre.
"""
import logging

from django.utils.module_loading import import_string

logger = logging.getLogger(__name__)

RULES: dict[str, str] = {
    'practice_complete':
        'example.good_practice_validation.missing_fields',
    'features_rated':
        'example.good_practice_validation.unrated_feature_errors',
    'has_active_practice':
        'example.good_practice_validation.active_practice_errors',
    'readjust_closed_axis': 'answer.flow_rules.readjust_closed_axis',
    'reopen_approved_group': 'answer.flow_rules.reopen_approved_group',
    'nothing_ruled_in_axis': 'answer.flow_rules.nothing_ruled_in_axis',
    'group_ruling_ready': 'answer.flow_rules.group_ruling_ready',
    'has_ruled_child': 'answer.flow_rules.has_ruled_child',
    'has_postponed_group': 'answer.flow_rules.has_postponed_group',
}


# Las reglas que la válvula de admin también exige. Salta las demás porque
# existe para mover lo que el flujo normal no deja; estas no ordenan el
# flujo, dicen qué es el destino: sin ellas el objeto llegaría a un cierre
# por dictamen que no tiene dictamen, o tiene uno incompleto o fuera de
# los topes. Cualquier puerta que entre al status las cumple.
EVERY_DOOR_RULES: frozenset[str] = frozenset({
    'group_ruling_ready',
    'has_ruled_child',
})


def entry_rule_errors(target, obj, every_door_only: bool = False
                      ) -> list[str]:
    """Faltantes de `obj` para entrar a `target`, de todas las reglas que
    el status destino nombra (con `every_door_only`, solo las de
    `EVERY_DOOR_RULES`). Un nombre sin implementación se registra y
    no bloquea, como en el navegador: el catálogo puede ir un paso
    adelante del código sin cerrar el flujo entero."""
    errors: list[str] = []
    for name in target.entry_rules or []:
        if every_door_only and name not in EVERY_DOOR_RULES:
            continue
        path = RULES.get(name)
        if path is None:
            logger.warning("entry_rules: regla desconocida %r en %s",
                           name, target.name)
            continue
        errors.extend(import_string(path)(obj))
    return errors
