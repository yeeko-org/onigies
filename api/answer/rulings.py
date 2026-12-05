"""
Dictamen de la revisora sobre las respuestas tipadas (adr-0034).

El dictamen vive en la misma fila que lo declarado, un campo `final_*`
por campo declarado (`TypedResponse.RULINGS`). Vacío = se acepta lo
declarado. Reglas de este módulo, las únicas:

- Un dictamen igual a lo declarado se normaliza a vacío al guardarse;
  uno explícito sobre una pregunta sin respuesta cuenta como distinto.
- El valor otorgado es el dictaminado y, si no hay, el declarado
  (`granted_values`); sin ninguno de los dos, una pregunta A vale cero.
- Si la IES guarda un valor declarado distinto, el dictamen de esa fila
  se borra; si solo cambia la evidencia, se conserva.
- Un grupo aprobado no conserva dictámenes (`GroupResponse.save`).
- En sectorial, el dictamen de sectores es una lista que puede quedar
  vacía: `final_sectors_ruled` separa «dictaminado sin sectores» de «se
  acepta»; con «Cubierto por la planeación general» otorgado, los
  sectores no cuentan.
"""
from decimal import Decimal

from django.db.models import Q

from answer.group_validation import (
    B_DENOMINATORS, PLAN_LEVELS, short_text, survey_gen_values)

# Campo M2M declarado → (campo M2M del dictamen, bandera de dictaminado).
M2M_RULINGS = {'sectors': ('final_sectors', 'final_sectors_ruled')}
ZERO = Decimal('0')

# Lo que se lee en un dictamen vacío (historial).
LABEL_ACCEPTED = 'Se acepta'

NO_RULING_MESSAGE = (
    'Para resolver por dictamen hace falta al menos un valor final '
    'distinto a lo declarado; si todo está bien, usa «Aprobar».')


def ruling_field_names(model) -> set[str]:
    """Campos del dictamen de un modelo tipado, bandera incluida."""
    names = set(model.RULINGS.values())
    for declared, (_, flag) in M2M_RULINGS.items():
        if declared in model.RULINGS:
            names.add(flag)
    return names


def _attname(row, field: str) -> str:
    return row._meta.get_field(field).attname


def declared_value(row, field: str):
    """Lo declarado: el id para una FK, el conjunto de ids para un M2M."""
    if field in M2M_RULINGS:
        return {item.pk for item in getattr(row, field).all()}
    return getattr(row, _attname(row, field))


def ruling_value(row, field: str):
    """El dictamen del campo declarado `field`; None = se acepta."""
    final = row.RULINGS[field]
    if field in M2M_RULINGS:
        flag = M2M_RULINGS[field][1]
        if not getattr(row, flag):
            return None
        return {item.pk for item in getattr(row, final).all()}
    return getattr(row, _attname(row, final))


def row_rulings(row) -> dict:
    """{campo declarado: dictamen} solo de los campos dictaminados."""
    values = {field: ruling_value(row, field) for field in row.RULINGS}
    return {k: v for k, v in values.items() if v is not None}


def has_ruling(row) -> bool:
    return bool(row_rulings(row))


def clear_row_rulings(row) -> bool:
    """Vacía el dictamen de la fila; True si había algo que borrar."""
    had = has_ruling(row)
    if not had:
        return False
    for field, final in row.RULINGS.items():
        if field in M2M_RULINGS:
            setattr(row, M2M_RULINGS[field][1], False)
            getattr(row, final).clear()
        else:
            setattr(row, _attname(row, final), None)
    row.save()
    return True


def normalize_rulings(row) -> None:
    """Un dictamen igual a lo declarado equivale a aceptar: se vacía."""
    changed = False
    for field, final in row.RULINGS.items():
        ruling = ruling_value(row, field)
        if ruling is None or ruling != declared_value(row, field):
            continue
        changed = True
        if field in M2M_RULINGS:
            setattr(row, M2M_RULINGS[field][1], False)
            getattr(row, final).clear()
        else:
            setattr(row, _attname(row, final), None)
    if changed:
        row.save()


def granted_values(row) -> dict:
    """Valor otorgado por campo declarado: el dictamen si existe, si no
    lo declarado. Las FK se devuelven como instancia (la `AOption`) y los
    M2M como conjunto de ids. Con «Cubierto por la planeación general»
    otorgado, los sectores no cuentan (conjunto vacío)."""
    granted = {}
    for field, final in row.RULINGS.items():
        ruling = ruling_value(row, field)
        if ruling is None:
            granted[field] = (declared_value(row, field)
                              if field in M2M_RULINGS
                              else getattr(row, field))
        elif field in M2M_RULINGS:
            granted[field] = ruling
        else:
            granted[field] = getattr(row, final)
    if granted.get('not_focalized'):
        granted['sectors'] = set()
    return granted


def granted_score(a_response) -> Decimal:
    """Puntaje otorgado de una respuesta A: el valor de la opción
    dictaminada o declarada; sin ninguna, cero (adr-0034)."""
    option = granted_values(a_response)['selected_option']
    return option.value if option is not None else ZERO


def group_rows(group) -> list:
    """Filas tipadas del grupo (las del prefetch si las hay)."""
    from answer.models import TYPED_RESPONSE_MODELS

    entry = TYPED_RESPONSE_MODELS.get(group.question_type_id)
    if entry is None:
        return []
    return list(getattr(group, entry[0]).all())


def group_has_ruling(group) -> bool:
    return any(has_ruling(row) for row in group_rows(group))


def clear_group_rulings(group) -> None:
    """Borra los dictámenes de todo el grupo («Aprobar», adr-0031). Por
    consulta y no por fila: no dispara `save()` de las filas."""
    from answer.models import ReachResponse, TYPED_RESPONSE_MODELS

    entry = TYPED_RESPONSE_MODELS.get(group.question_type_id)
    if entry is None:
        return
    model = entry[1]
    rows = model.objects.filter(group_response=group)
    scalar = {
        _final_attname(model, field): None
        for field in model.RULINGS if field not in M2M_RULINGS}
    if model is ReachResponse:
        scalar['final_sectors_ruled'] = False
        ReachResponse.final_sectors.through.objects.filter(
            reachresponse__group_response=group).delete()
    rows.update(**scalar)


def _final_attname(model, field: str) -> str:
    return model._meta.get_field(model.RULINGS[field]).attname


def axis_has_rulings(axis_value) -> bool:
    """True si algún grupo del eje guarda un dictamen (un valor final
    distinto a lo declarado), esté o no resuelto por dictamen."""
    from answer.models import TYPED_RESPONSE_MODELS

    lookup = 'group_response__observable_response__axis_value'
    for _, model in TYPED_RESPONSE_MODELS.values():
        ruled = Q()
        for field in model.RULINGS:
            if field in M2M_RULINGS:
                ruled |= Q(**{M2M_RULINGS[field][1]: True})
            else:
                ruled |= Q(**{f'{_final_attname(model, field)}__isnull':
                              False})
        if model.objects.filter(ruled, **{lookup: axis_value}).exists():
            return True
    return False


def rulings_visible(user, group) -> bool:
    """La revisión ve siempre el dictamen; la IES, siempre que el grupo
    esté fuera de la fase de dictaminación (status sin
    `ruling_editable`): resuelto por dictamen, en un reajuste o tras una
    reversión. Durante la fase el dictamen sigue en construcción y le
    queda oculto."""
    if user is not None and getattr(user, 'is_reviewer', False):
        return True
    return not group.status.ruling_editable


def ruling_errors(group, gen: dict | None = None) -> list[str]:
    """Topes del valor otorgado, los mismos de la captura de la IES:
    conteos de instancias y de planes no mayores a lo declarado en
    información base (sin dato ahí, no se contrasta) y, en la pregunta
    especial, cumplen ≤ total. Se revisan los valores otorgados de todo
    el grupo, porque el resultado del dictamen es el valor final."""
    type_name = group.question_type_id
    rows = group_rows(group)
    if type_name not in ('b_questions', 'plans', 'special') or not rows:
        return []
    errors: list[str] = []
    if type_name == 'special':
        for row in rows:
            granted = granted_values(row)
            total, complying = granted['total'], granted['complying']
            if (total is not None and complying is not None
                    and complying > total):
                text = short_text(row.question.text)
                errors.append(
                    f'Valor final: los que cumplen ({complying}) rebasan '
                    f'el total ({total}) en: {text}')
        return errors
    if gen is None:
        gen = survey_gen_values(group.observable_response.survey)
    caps = B_DENOMINATORS if type_name == 'b_questions' else PLAN_LEVELS
    for row in rows:
        granted = granted_values(row)
        for field, (gen_name, label) in caps.items():
            declared = gen.get(gen_name)
            value = granted.get(field)
            if (value is None or declared is None or declared[0] is None
                    or declared[1]):
                continue
            if value > declared[0]:
                errors.append(
                    f'Valor final de {label} ({value}) rebasa lo '
                    f'declarado en información base ({declared[0]}).')
    return errors
