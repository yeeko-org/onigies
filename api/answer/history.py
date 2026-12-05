"""
Historial de las respuestas del cuestionario principal (django-reversion).

Qué se guarda: las cinco respuestas tipadas y la respuesta inicial del
observable (`ObservableResponse.init_answer`). Cuándo: solo después de
cada cambio de status de un `GroupResponse` o de un `ObservableResponse`
—manual, propagado, por la válvula de admin o por una puerta de
dominio—, nunca en un guardado ordinario. El gancho es la señal
`flow.signals.status_recorded`, que emite `flow.services.record_status`
ya guardado el objeto: la foto queda DESPUÉS de los efectos de la
transición (p.ej. «Aprobar» ya borró los dictámenes).

Cada foto es una revisión con las filas del objeto, `user` = quien actuó
y `comment` = el status destino (su `name`). Con `ignore_duplicates`
una fila sin cambios no agrega versión, y una revisión sin versiones no
se guarda.
"""
import reversion
from reversion.models import Version

from answer.rulings import LABEL_ACCEPTED, M2M_RULINGS, ruling_field_names

HISTORY_FORMAT = 'json_sorted_m2m'
# Campos de identidad de la fila: no son cambios.
IDENTITY_FIELDS = frozenset({'id', 'group_response', 'question'})


def register_models() -> None:
    """Registra los modelos versionados (lo llama `AnswerConfig.ready`)."""
    from answer.models import ObservableResponse, TYPED_RESPONSE_MODELS

    options = {'format': HISTORY_FORMAT, 'ignore_duplicates': True}
    for _, model in TYPED_RESPONSE_MODELS.values():
        if not reversion.is_registered(model):
            reversion.register(model, **options)
    if not reversion.is_registered(ObservableResponse):
        reversion.register(
            ObservableResponse, fields=('init_answer',), **options)


def take_snapshot(rows: list, user, comment: str) -> None:
    """Una revisión con `rows`; las filas idénticas a su última versión
    no se guardan (`ignore_duplicates`)."""
    if not rows:
        return
    with reversion.create_revision(manage_manually=True):
        reversion.set_user(user)
        reversion.set_comment(comment)
        for row in rows:
            reversion.add_to_revision(row)


def snapshot_rows(obj) -> list:
    """Filas que se fotografían al cambiar el status de `obj`; vacío si
    el modelo no tiene historial. Se releen de la base: un prefetch
    anterior a la transición podría traer M2M viejos."""
    from answer.models import (
        GroupResponse, ObservableResponse, TYPED_RESPONSE_MODELS)

    if isinstance(obj, ObservableResponse):
        return [obj]
    if isinstance(obj, GroupResponse):
        entry = TYPED_RESPONSE_MODELS.get(obj.question_type_id)
        if entry is None:
            return []
        return list(entry[1].objects.filter(group_response=obj))
    return []


def on_status_recorded(sender, user, obj, event, **kwargs) -> None:
    """Receptor de `status_recorded`: la foto tras el cambio de status."""
    take_snapshot(snapshot_rows(obj), user, event.to_status_id or '')


def connect() -> None:
    from flow.signals import status_recorded

    register_models()
    status_recorded.connect(
        on_status_recorded, dispatch_uid='answer_history_snapshot')


# ---------------------------------------------------------------------------
# Lectura: la lista lista para el frontend
# ---------------------------------------------------------------------------

def _display(field, value, names: dict):
    """Valor legible: texto de la FK, nombres del M2M, Sí/No."""
    if value is None:
        return None
    if field.many_to_many:
        labels = [names['sectors'].get(pk, str(pk)) for pk in value]
        return ', '.join(sorted(labels)) if labels else '(ninguno)'
    if field.is_relation:
        return names['options'].get(value, str(value))
    if isinstance(value, bool):
        return 'Sí' if value else 'No'
    return value


def _row_values(model, field_dict: dict, names: dict) -> dict:
    """{nombre de campo: valor legible} de una versión. Un dictamen
    vacío se lee «Se acepta»; la bandera de sectores no viaja sola."""
    finals = ruling_field_names(model)
    flag_of = dict(M2M_RULINGS.values())
    flags = set(flag_of.values())
    values = {}
    for field in model._meta.concrete_fields + model._meta.many_to_many:
        if field.name in IDENTITY_FIELDS or field.name in flags:
            continue
        raw = field_dict.get(field.attname)
        if field.name in flag_of and not field_dict.get(flag_of[field.name]):
            raw = None
        shown = _display(field, raw, names)
        if shown is None and field.name in finals:
            shown = LABEL_ACCEPTED
        values[field.name] = (field.verbose_name, shown)
    return values


def _names() -> dict:
    from indicator.models import Sector
    from question.models import AOption

    return {
        'options': dict(AOption.objects.values_list('pk', 'text')),
        'sectors': dict(Sector.objects.values_list('pk', 'name')),
    }


def group_history(group, include_rulings: bool) -> list[dict]:
    """Historial de un grupo, del más antiguo al más reciente: por
    revisión, fecha, persona, status y los cambios
    `{question, label, before, after}` contra la versión anterior de
    cada fila. `include_rulings=False` quita los campos de dictamen
    (la IES no los ve hasta que su grupo se resuelve)."""
    from answer.models import TYPED_RESPONSE_MODELS
    from flow.models import Status

    entry = TYPED_RESPONSE_MODELS.get(group.question_type_id)
    if entry is None:
        return []
    model = entry[1]
    rows = {str(row.pk): row for row in model.objects.filter(
        group_response=group).select_related('question')}
    versions = (Version.objects.get_for_model(model)
                .filter(object_id__in=list(rows))
                .select_related('revision__user')
                .order_by('revision__date_created', 'pk'))
    names = _names()
    finals = ruling_field_names(model)
    statuses = dict(Status.objects.values_list('name', 'public_name'))
    previous: dict[str, dict] = {}
    revisions: dict[int, dict] = {}
    for version in versions:
        values = _row_values(model, version.field_dict, names)
        before = previous.get(version.object_id, {})
        previous[version.object_id] = values
        question = rows[version.object_id].question.text
        changes = []
        for name, (label, after) in values.items():
            if not include_rulings and name in finals:
                continue
            old = before.get(name, (label, None))[1]
            if old == after or (not before and after in (None,
                                                          LABEL_ACCEPTED)):
                continue
            changes.append({'question': question, 'label': str(label),
                            'before': old, 'after': after})
        if not changes:
            continue
        revision = version.revision
        item = revisions.setdefault(revision.pk, {
            'id': revision.pk,
            'date': revision.date_created,
            'user': revision.user_id,
            'user_name': ((revision.user.get_full_name()
                           or revision.user.username)
                          if revision.user else None),
            'status': revision.comment or None,
            'status_name': statuses.get(revision.comment),
            'changes': [],
        })
        item['changes'].extend(changes)
    return list(revisions.values())

