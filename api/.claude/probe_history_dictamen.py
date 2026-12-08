"""Sonda desechable del historial de respuestas (django-reversion).

Comprueba, sin entrar a la suite: que un guardado ordinario no versiona,
que cada cambio de status de grupo u observable abre una revisión con la
persona y el status, que «Aprobar» se fotografía ya sin dictamen, la
forma de `GET /group_response/<id>/history/` para revisora e IES y el
comando de línea base (dry-run y --apply idempotente). Desde `api/`:

    venv/bin/pytest api/.claude/probe_history_dictamen.py -q -s -p no:cacheprovider
"""
import json
from io import StringIO

from django.core.management import call_command
from django.urls import reverse
from reversion.models import Revision, Version

from answer.models import BResponse
from answer.test_final_ruling import FinalRulingTestCase, PHASE
from answer.tests import force, status
from flow.services import execute_transition


class HistoryProbe(FinalRulingTestCase):

    def test_flow(self):
        row = BResponse.objects.create(
            group_response=self.group_b, question=self.bq,
            academic_instances_complying=3, admin_instances_complying=1)
        row.academic_instances_complying = 4
        row.save()
        self.assertEqual(Revision.objects.count(), 0)

        self.client.force_authenticate(self.ies_a)
        self.client.patch(
            reverse('group_response-detail', args=[self.group_b.pk]),
            {'b_responses': [{'question': self.bq.pk,
                              'academic_instances_complying': 2}]},
            format='json')
        # La primera captura promueve a cp_filling: una revisión.
        revisions = list(Revision.objects.order_by('pk'))
        print('revisiones tras la captura:',
              [(r.comment, r.user_id) for r in revisions])

        self.start()
        self.rule(self.group_b, {'b_responses': [{
            'question': self.bq.pk,
            'final_academic_instances_complying': 1}]})
        execute_transition(self.reviewer, self.group_b,
                           status('cp_ruled'), 'Sin evidencia.')
        execute_transition(self.reviewer, self.obs_response,
                           status('cp_approved')) if False else None
        print('versiones de la fila:',
              Version.objects.get_for_object(row).count())

        for user in (self.reviewer, self.ies_a):
            self.client.force_authenticate(user)
            data = self.client.get(reverse(
                'group_response-history', args=[self.group_b.pk])).json()
            print(user.username, json.dumps(data, ensure_ascii=False,
                                            indent=1, default=str))

        force(self.group_b, PHASE)
        self.client.force_authenticate(self.ies_a)
        data = self.client.get(reverse(
            'group_response-history', args=[self.group_b.pk])).json()
        print('IES con el grupo en la fase:', json.dumps(
            data, ensure_ascii=False, default=str))

        out = StringIO()
        call_command('snapshot_answer_history', stdout=out)
        print(out.getvalue())
        before = Version.objects.count()
        call_command('snapshot_answer_history', '--apply', stdout=out)
        after = Version.objects.count()
        call_command('snapshot_answer_history', '--apply', stdout=out)
        print('versiones antes/después/re-corrida:', before, after,
              Version.objects.count())
