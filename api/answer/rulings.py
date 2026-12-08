"""
Dictamen de la revisora sobre las respuestas tipadas (adr-0034).

El dictamen vive en la misma fila que lo declarado, un campo `final_*`
por campo declarado (`TypedResponse.RULINGS`). Vacío = se acepta lo
declarado. Reglas de este módulo, las únicas:

- Un dictamen igual a lo declarado se normaliza a vacío cuando lo
  guarda la revisión, y no cuenta como dictamen aunque siga guardado
  (`has_ruling`); uno explícito sobre una pregunta sin respuesta
  cuenta como distinto.
- El valor otorgado es el dictaminado y, si no hay, el declarado
  (`granted_values`); sin ninguno de los dos, una pregunta A vale cero.
- Nada que guarde la IES borra un dictamen, aunque cambie lo declarado.
- Dictamen vigente (`ruling_in_force`): el grupo tiene dictamen distinto
  a lo declarado y quedó resuelto por dictamen en una fase que ninguna
  reversión deshizo, sin una aprobación posterior. Decide lo que la IES
  ve (`rulings_visible`) y el candado que impide devolverle el eje
  (`flow_rules.nothing_ruled_in_axis`).
- Un grupo aprobado no conserva dictámenes (`GroupResponse.save`).
- En sectorial, el dictamen de sectores es una lista que puede quedar
  vacía: `final_sectors_ruled` separa «dictaminado sin sectores» de «se
  acepta»; con «Cubierto por la planeación general» otorgado, los
  sectores no cuentan.
"""
from decimal import Decimal


# Campo M2M declarado → (campo M2M del dictamen, bandera de dictaminado).
M2M_RULINGS = {'sectors': ('final_sectors', 'final_sectors_ruled')}
ZERO = Decimal('0')

# Lo que se lee en un dictamen vacío (historial).
LABEL_ACCEPTED = 'Se acepta'

# «Resuelto por dictamen»: lo que formaliza un dictamen.
RULED = 'cp_ruled'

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


def has_ruling(row) -> bool:
    """La fila guarda algún dictamen distinto a lo declarado. Uno igual
    no cuenta: no cambia nada de lo que se publica (lo declarado puede
    llegar a coincidir con él después, porque la IES no borra
    dictámenes)."""
    for field in row.RULINGS:
        ruling = ruling_value(row, field)
        if ruling is not None and ruling != declared_value(row, field):
            return True
    return False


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


def granted_values(row, as_ids: bool = False) -> dict:
    """Valor otorgado por campo declarado: el dictamen si existe, si no
    lo declarado. Las FK se devuelven como instancia (la `AOption`), o
    como id con `as_ids` (sin consultar la opción), y los M2M como
    conjunto de ids. Con «Cubierto por la planeación general» otorgado,
    los sectores no cuentan (conjunto vacío)."""
    granted = {}
    for field, final in row.RULINGS.items():
        ruling = ruling_value(row, field)
        if as_ids or field in M2M_RULINGS:
            granted[field] = (declared_value(row, field) if ruling is None
                              else ruling)
        elif ruling is None:
            granted[field] = getattr(row, field)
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


def _phase_marks(axis) -> list[tuple]:
    """Inicios y reversiones de la dictaminación final del eje, en orden:
    `((created_at, pk), es_reversión)`. El inicio es el único evento de
    dominio del eje hacia un status `ruling_editable`; la reversión, el
    único cambio administrativo del eje que sale de uno (la válvula de
    admin nunca mueve la raíz).

    Se guarda en la instancia del eje: en la lectura del eje todos los
    grupos comparten la misma instancia por el prefetch, y así la
    consulta corre una vez por eje y no una por grupo resuelto."""
    from django.contrib.contenttypes.models import ContentType
    from django.db.models import Q

    from flow.models import KIND_ADMIN, KIND_DOMAIN, FlowEvent

    cached = getattr(axis, '_ruling_phase_marks', None)
    if cached is not None:
        return cached
    events = (FlowEvent.objects
              .filter(content_type=ContentType.objects.get_for_model(axis),
                      object_id=axis.pk)
              .filter(Q(kind=KIND_DOMAIN, to_status__ruling_editable=True)
                      | Q(kind=KIND_ADMIN,
                          from_status__ruling_editable=True))
              .values_list('created_at', 'pk', 'kind'))
    marks = sorted(((created_at, pk), kind == KIND_ADMIN)
                   for created_at, pk, kind in events)
    axis._ruling_phase_marks = marks
    return marks


def _arrival_undone(arrival, marks: list[tuple]) -> bool:
    """Una llegada a «Resuelto por dictamen» la deshizo una reversión si
    lo primero que le sigue en el eje es una reversión, no un inicio: esa
    reversión deshizo la fase en la que el grupo se resolvió."""
    key = (arrival.created_at, arrival.pk)
    return next((is_revert for mark, is_revert in marks if mark > key),
                False)


def _clearing_statuses(axis) -> set[str]:
    """Status que borran el dictamen al entrar (`clears_rulings`);
    guardados en la instancia del eje, como las marcas de la fase."""
    from flow.models import Status

    cached = getattr(axis, '_clearing_statuses', None)
    if cached is None:
        cached = set(Status.objects.filter(clears_rulings=True)
                     .values_list('name', flat=True))
        axis._clearing_statuses = cached
    return cached


def _event_key(event) -> tuple:
    return (event.created_at, event.pk)


def ruling_formalized(group, until=None) -> bool:
    """El grupo llegó a «Resuelto por dictamen», ninguna reversión
    posterior de la fase deshizo esa llegada y nada lo aprobó después
    (una llegada a un status `clears_rulings` borró ese dictamen: lo que
    haya hoy lo escribió una fase posterior que no se formalizó). Con
    `until` (un `FlowEvent`), lo mismo tal como estaba justo antes de ese
    evento. Lee `flow_events` del prefetch cuando lo hay (la lectura del
    eje); el eje se consulta solo si hubo alguna llegada."""
    events = list(group.flow_events.all())
    if until is not None:
        events = [event for event in events
                  if _event_key(event) < _event_key(until)]
    arrivals = [event for event in events if event.to_status_id == RULED]
    if not arrivals:
        return False
    axis = group.observable_response.axis_value
    clearing = _clearing_statuses(axis)
    last_clear = max((_event_key(event) for event in events
                      if event.to_status_id in clearing), default=None)
    marks = _phase_marks(axis)
    if until is not None:
        marks = [mark for mark in marks if mark[0] < _event_key(until)]
    return any(not _arrival_undone(event, marks) for event in arrivals
               if last_clear is None or _event_key(event) > last_clear)


def ruled_candidates(axis) -> list:
    """Los grupos del eje que alguna vez llegaron a «Resuelto por
    dictamen», los únicos que pueden tener un dictamen formalizado, con
    sus eventos prefetcheados. Comparten una instancia propia del eje:
    las marcas de la fase se leen una vez y no se quedan en el objeto de
    quien llama, que puede seguir vivo tras otro inicio o reversión."""
    from answer.models import GroupResponse

    groups = list(GroupResponse.objects
                  .filter(observable_response__axis_value=axis,
                          flow_events__to_status_id=RULED)
                  .distinct()
                  .select_related('observable_response')
                  .prefetch_related('flow_events'))
    shared = type(axis).objects.get(pk=axis.pk)
    for group in groups:
        group.observable_response.axis_value = shared
    return groups


def ruling_in_force(group) -> bool:
    """Dictamen vigente: el grupo guarda algún dictamen distinto a lo
    declarado (`group_has_ruling`) y ese dictamen se formalizó
    (`ruling_formalized`)."""
    return ruling_formalized(group) and group_has_ruling(group)


def rulings_visible(user, group) -> bool:
    """La revisión ve siempre el dictamen. La IES lo ve fuera de la fase
    de dictaminación (status sin `ruling_editable`) y solo si es un
    dictamen vigente (`ruling_in_force`): lo que la revisión escribió o
    resolvió en una fase revertida, o antes de aprobar el grupo, nunca se
    formalizó."""
    if user is not None and getattr(user, 'is_reviewer', False):
        return True
    if group.status.ruling_editable:
        return False
    return ruling_in_force(group)


def ruling_errors(group, gen: dict | None = None) -> list[str]:
    """Lo que frena «Dictaminar» en un grupo con dictamen: la compuerta
    de completado sobre los valores otorgados (`group_completion` con
    `granted`): cada pregunta con valor, declarado o dictaminado, y
    dentro de los topes de la captura. La revisión completa lo que falte
    dictaminándolo."""
    from answer.group_validation import group_completion

    return group_completion(group, gen, granted=True).errors
