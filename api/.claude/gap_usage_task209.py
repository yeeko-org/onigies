"""Diagnóstico de solo lectura (task-209): ¿alguna transición manual de
un hijo la hizo un rol con la raíz en turno del otro rol?

Recorre los FlowEvent de los hijos (práctica, grupo de generales,
observable, grupo cp) con origen y destino en el grafo (manuales o
propagados), reconstruye el status de la raíz en ese instante con el
último evento de la raíz anterior al del hijo, y cuenta los casos en que
el rol de quien actuó no coincide con el rol del status de la raíz.

Desde la raíz del repo:
    api/venv/bin/python api/manage.py shell \
        < api/.claude/gap_usage_task209.py
"""
from collections import Counter

from django.contrib.contenttypes.models import ContentType

from answer.models import GroupResponse, ObservableResponse
from example.models import GoodPractice
from flow.models import FlowEvent, Status
from flow.permissions import resolve_flow_root
from survey.models import GeneralGroupResponse

DEFAULT_ROOT = {'bp': 'bp_draft', 'gen': 'gen_draft', 'cp': 'cp_pre_start'}
roles = dict(Status.objects.values_list('name', 'role'))
graph = {s.name: set(s.next_statuses.values_list('name', flat=True))
         for s in Status.objects.all()}

found = Counter()
examples = []
total = Counter()
for model in (GoodPractice, GeneralGroupResponse, ObservableResponse,
              GroupResponse):
    ct = ContentType.objects.get_for_model(model)
    events = (FlowEvent.objects.filter(content_type=ct)
              .exclude(to_status=None).exclude(from_status=None)
              .select_related('user', 'from_status')
              .order_by('created_at'))
    for ev in events:
        if ev.to_status_id not in graph.get(ev.from_status_id, set()):
            continue
        obj = model.objects.filter(pk=ev.object_id).first()
        if obj is None:
            continue
        actor = ('reviewer' if ev.user and ev.user.is_reviewer
                 else 'ies')
        # Solo cuenta lo que el rol del status propio permitía al actor:
        # las propagaciones llevan el usuario de quien disparó el cambio.
        if roles.get(ev.from_status_id) != actor:
            continue
        total[model.__name__] += 1
        root = resolve_flow_root(obj)
        root_ct = ContentType.objects.get_for_model(root)
        last = (FlowEvent.objects
                .filter(content_type=root_ct, object_id=root.pk,
                        created_at__lt=ev.created_at)
                .exclude(to_status=None)
                .order_by('-created_at').first())
        root_status = (last.to_status_id if last
                       else DEFAULT_ROOT[ev.from_status.group])
        if roles.get(root_status) != actor:
            found[(model.__name__, actor, ev.from_status_id,
                   ev.to_status_id, root_status)] += 1
            if len(examples) < 15:
                examples.append((model.__name__, ev.pk, ev.created_at,
                                 actor, ev.from_status_id, ev.to_status_id,
                                 root_status))

print('Transiciones de hijos revisadas por modelo:', dict(total))
print('Fuera del turno de la raíz:', sum(found.values()))
for key, count in found.most_common():
    print(count, key)
for row in examples:
    print('ej:', row)
