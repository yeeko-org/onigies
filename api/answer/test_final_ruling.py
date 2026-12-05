"""
Dictaminación final del cuestionario principal (task-210, task-211;
adr-0031, adr-0033, adr-0034): los dos status nuevos y su grafo, la
acción de dominio y su reversión, los ganchos, el dictamen por tipo y
quién lo escribe y lo ve, «Parcialmente», la pregunta inicial con
CHOICES, el reajuste solo con el eje cerrado (regresiones de task-209)
y el historial sin versiones falsas por el orden de los sectores.
"""
import re
from decimal import Decimal
from unittest.mock import patch

from django.db import IntegrityError, transaction
from django.urls import reverse
from django.utils.module_loading import import_string
from reversion.models import Version

from answer.flow_rules import (
    NO_RULED_CHILD, READJUST_AXIS_OPEN, READJUST_GROUP_ONLY,
    REOPEN_AXIS_CLOSED)
from answer.history import take_snapshot
from answer.models import (
    AResponse, BResponse, ObservableResponse, PlanResponse, ReachResponse,
    SpecialResponse)
from answer.rulings import (
    NO_RULING_MESSAGE, granted_score, granted_values, ruling_errors)
from answer.services import set_init_value
from answer.tests import CpCatalogTestCase, force, status
from flow.entry_rules import RULES
from flow.models import FlowEvent, Status
from flow.services import execute_transition, validate_transition
from ies.models import User
from indicator.models import Sector
from question.models import AOption

PHASE = 'cp_final_ruling'
RULED = 'cp_ruled'


class FinalRulingTestCase(CpCatalogTestCase):
    """Base: los tres observables con «Sí», una cuenta de administración
    y la opción «Parcialmente» que siembra la migración."""

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.partial = AOption.objects.get(value=Decimal('0.5'))
        cls.admin = User.objects.create_user(
            'admin', password='x', is_staff=True)
        cls.ies_a.email = 'a1@ies.mx'
        cls.ies_a.save(update_fields=['email'])

    def setUp(self):
        super().setUp()
        ObservableResponse.objects.filter(survey=self.survey_a).update(
            init_answer='yes')
        self.obs_response.refresh_from_db()
        self.plan_response = ObservableResponse.objects.get(
            survey=self.survey_a, observable=self.obs_plan)
        self.special_response = ObservableResponse.objects.get(
            survey=self.survey_a, observable=self.obs_special)

    def action_url(self, name: str) -> str:
        return reverse(f'axis_value-{name}', args=[self.axis_value.pk])

    def group_url(self, group) -> str:
        return reverse('group_response-detail', args=[group.pk])

    def set_tree(self, observable, name: str) -> None:
        force(observable, name)
        observable.statuses.update(status_id=name)

    def start(self, user=None, comment='Ya no hay más rondas.'):
        self.client.force_authenticate(user or self.reviewer)
        return self.client.post(
            self.action_url('start-final-ruling'), {'comment': comment},
            format='json')

    def refresh(self, *objs) -> None:
        for obj in objs:
            obj.refresh_from_db()

    def phase_group_b(self, declared: int = 3) -> BResponse:
        """El grupo B del observable estándar en la fase, con lo
        declarado por la IES."""
        force(self.axis_value, PHASE)
        force(self.obs_response, PHASE)
        force(self.group_b, PHASE)
        return BResponse.objects.create(
            group_response=self.group_b, question=self.bq,
            academic_instances_complying=declared,
            admin_instances_complying=1)

    def rule(self, group, payload: dict):
        self.client.force_authenticate(self.reviewer)
        return self.client.patch(self.group_url(group), payload,
                                 format='json')


class StatusCatalogTests(FinalRulingTestCase):
    """Los dos status nuevos, sus aristas y reglas de hijos; los
    nombres de `entry_rules` tienen implementación; el vocabulario de la
    revisión preliminar."""

    def names(self, qs) -> set:
        return set(qs.values_list('name', flat=True))

    def test_new_statuses_and_graph(self):
        phase, ruled = status(PHASE), status(RULED)
        self.assertEqual(phase.role, 'reviewer')
        self.assertTrue(phase.ruling_editable)
        self.assertEqual((phase.color, phase.icon), ('blue', 'rate_review'))
        self.assertEqual(self.names(phase.previous_statuses), set())
        self.assertEqual(self.names(phase.next_statuses),
                         {'cp_approved', RULED})
        self.assertEqual(ruled.role, 'ies')
        self.assertTrue(ruled.is_public)
        self.assertEqual(ruled.comment_type, 'required')
        self.assertTrue(ruled.comment_protected)
        self.assertEqual(ruled.icon, 'verified')
        self.assertNotIn('red', ruled.color)
        self.assertEqual(self.names(ruled.next_statuses),
                         {'cp_voluntary_readjust'})
        self.assertEqual(
            self.names(status('cp_voluntary_readjust').next_statuses),
            {'cp_need_changes', 'cp_approved', RULED})
        for row in (phase, ruled):
            self.assertEqual(
                set(row.applicable_models.values_list('model', flat=True)),
                {'axisvalue', 'observableresponse', 'groupresponse'})

    def test_child_rules(self):
        self.assertEqual(
            self.names(status(RULED).valid_child_statuses),
            {'cp_approved', RULED, 'cp_not_present'})
        self.assertEqual(
            self.names(status('cp_approved').valid_child_statuses),
            {'cp_approved', 'cp_not_present'})
        # Fuera del cierre por dictamen ninguna regla admite un hijo
        # resuelto por dictamen: un eje así ya no vuelve a la IES.
        holders = Status.objects.filter(
            group='cp', valid_child_statuses__name=RULED)
        self.assertEqual(self.names(holders), {RULED})

    def test_every_seeded_entry_rule_is_implemented(self):
        for row in Status.objects.exclude(entry_rules=[]):
            for name in row.entry_rules:
                self.assertIn(name, RULES, row.name)
                self.assertTrue(callable(import_string(RULES[name])))

    def test_preliminary_review_vocabulary(self):
        banned = re.compile(r'parcial|avance|\bparte\b', re.IGNORECASE)
        for name in ('cp_partial', 'cp_partial_approved'):
            row = status(name)
            for field in ('public_name', 'action_name', 'description',
                          'hint', 'hint_wait', 'comment_prompt'):
                text = getattr(row, field) or ''
                self.assertIsNone(banned.search(text), (name, field, text))
        self.assertEqual(status('cp_partial').public_name,
                         'En revisión preliminar')
        self.assertEqual(status('cp_partial_approved').action_name,
                         'Aprobar respuestas preliminares')


class StartFinalRulingTests(FinalRulingTestCase):
    """«Iniciar dictaminación final»: desde cualquier status del eje,
    mueve solo lo no resuelto, un evento por objeto movido, motivo y
    correo a la IES."""

    def arrange(self) -> None:
        force(self.axis_value, 'cp_need_changes')
        force(self.obs_response, 'cp_need_changes')
        force(self.group_a, 'cp_approved')
        force(self.group_b, 'cp_need_changes')
        force(self.group_reach, 'cp_pre_start')
        self.set_tree(self.plan_response, 'cp_not_present')
        self.set_tree(self.special_response, 'cp_approved')

    def phase_events(self, obj) -> int:
        return FlowEvent.objects.filter(
            object_id=obj.pk, to_status_id=PHASE,
            content_type__model=type(obj).__name__.lower()).count()

    def test_moves_only_unresolved_with_one_event_each(self):
        self.arrange()
        response = self.start()
        self.assertEqual(response.status_code, 200, response.content)
        self.assertEqual(response.json()['status'], PHASE)
        self.refresh(self.axis_value, self.obs_response, self.group_a,
                     self.group_b, self.group_reach, self.plan_response,
                     self.special_response)
        for moved in (self.axis_value, self.obs_response, self.group_b,
                      self.group_reach):
            self.assertEqual(moved.status_id, PHASE)
            self.assertEqual(self.phase_events(moved), 1)
        self.assertEqual(self.group_a.status_id, 'cp_approved')
        self.assertEqual(self.plan_response.status_id, 'cp_not_present')
        self.assertEqual(self.special_response.status_id, 'cp_approved')
        self.assertEqual(set(self.special_response.statuses.values_list(
            'status_id', flat=True)), {'cp_approved'})
        event = FlowEvent.objects.get(
            content_type__model='axisvalue', object_id=self.axis_value.pk,
            to_status_id=PHASE)
        self.assertEqual(event.from_status_id, 'cp_need_changes')
        # El motivo va en el evento, marcado como acción de dominio: no se
        # lee como cambio administrativo.
        self.assertEqual(event.comment, 'Ya no hay más rondas.')
        self.assertEqual(event.kind, 'domain')

    def test_from_any_axis_status(self):
        for name in ('cp_pre_start', 'cp_filling', 'cp_sent', 'cp_in_review',
                     'cp_resent', 'cp_in_adjustment', 'cp_approved', RULED,
                     'cp_voluntary_readjust'):
            force(self.axis_value, name)
            response = self.start()
            self.assertEqual(response.status_code, 200, name)
            self.axis_value.refresh_from_db()
            self.assertEqual(self.axis_value.status_id, PHASE)

    def test_refusals(self):
        self.assertEqual(self.start(user=self.ies_a).status_code, 403)
        self.assertEqual(self.start(comment='  ').status_code, 400)
        self.assertEqual(self.start().status_code, 200)
        response = self.start()
        self.assertEqual(response.status_code, 400)
        self.assertIn('ya está', response.json()['detail'])

    def test_reason_is_corrected_never_deleted(self):
        """Point 9: el motivo del inicio se corrige, no se borra; tampoco
        cuando la fase empieza con el eje del lado de la IES (el evento
        abre la ronda de la revisión)."""
        force(self.axis_value, 'cp_filling')
        self.assertEqual(self.start().status_code, 200)
        event = FlowEvent.objects.get(
            content_type__model='axisvalue', object_id=self.axis_value.pk,
            to_status_id=PHASE)
        url = reverse('flow-event-detail', args=[
            'survey', 'axisvalue', self.axis_value.pk, event.pk])
        self.assertEqual(self.client.delete(url).status_code, 403)
        response = self.client.patch(
            url, {'comment': 'Cierre del periodo.'}, format='json')
        self.assertEqual(response.status_code, 200, response.content)
        event.refresh_from_db()
        self.assertEqual(event.comment, 'Cierre del periodo.')

    @patch('flow.notifications.send_simple_email')
    def test_email_to_ies_with_reason(self, send):
        with self.captureOnCommitCallbacks(execute=True):
            self.start(comment='Cierre del periodo.')
        self.assertEqual(send.call_count, 1)
        email, subject, html = send.call_args.args[:3]
        self.assertEqual(email, 'a1@ies.mx')
        self.assertIn('En dictaminación final', subject)
        self.assertIn('Cierre del periodo.', html)


class RevertFinalRulingTests(FinalRulingTestCase):
    """«Revertir dictaminación final»: solo administración, regresa
    cada objeto movido a su status anterior (también lo ya resuelto en
    la fase) y conserva el dictamen oculto."""

    def revert(self, user=None, comment='Se inició por error.'):
        self.client.force_authenticate(user or self.admin)
        return self.client.post(
            self.action_url('revert-final-ruling'), {'comment': comment},
            format='json')

    def test_only_admin_and_only_in_phase(self):
        self.start()
        self.assertEqual(self.revert(user=self.reviewer).status_code, 403)
        force(self.axis_value, 'cp_approved')
        self.assertEqual(self.revert().status_code, 400)

    @patch('flow.notifications.send_simple_email')
    def test_returns_each_object_and_keeps_rulings(self, send):
        force(self.axis_value, 'cp_need_changes')
        force(self.obs_response, 'cp_need_changes')
        force(self.group_a, 'cp_approved')
        force(self.group_b, 'cp_need_changes')
        force(self.group_reach, 'cp_pre_start')
        row = BResponse.objects.create(
            group_response=self.group_b, question=self.bq,
            academic_instances_complying=3)
        self.start()
        self.rule(self.group_b, {'b_responses': [{
            'question': self.bq.pk,
            'final_academic_instances_complying': 1}]})
        # Resuelto dentro de la fase: también regresa.
        execute_transition(self.reviewer, self.group_reach,
                           status('cp_approved'))
        with self.captureOnCommitCallbacks(execute=True):
            response = self.revert()
        self.assertEqual(response.status_code, 200, response.content)
        self.refresh(self.axis_value, self.obs_response, self.group_a,
                     self.group_b, self.group_reach, row)
        self.assertEqual(self.axis_value.status_id, 'cp_need_changes')
        self.assertEqual(self.obs_response.status_id, 'cp_need_changes')
        self.assertEqual(self.group_b.status_id, 'cp_need_changes')
        self.assertEqual(self.group_reach.status_id, 'cp_pre_start')
        self.assertEqual(self.group_a.status_id, 'cp_approved')
        self.assertEqual(row.final_academic_instances_complying, 1)
        # El turno volvió a la IES: correo. El dictamen guardado nunca se
        # formalizó (el grupo no llegó a «Resuelto por dictamen»): la IES
        # no lo ve, ni en el grupo ni en su historial; la revisión, sí.
        self.assertEqual(send.call_count, 1)
        self.client.force_authenticate(self.ies_a)
        data = self.client.get(self.group_url(self.group_b)).json()
        self.assertNotIn(
            'final_academic_instances_complying', data['b_responses'][0])
        self.assertIsNone(data['ruling'])
        label = str(BResponse._meta.get_field(
            'final_academic_instances_complying').verbose_name)
        history_url = self.group_url(self.group_b) + 'history/'
        self.assertNotIn(label, str(self.client.get(history_url).json()))
        self.client.force_authenticate(self.reviewer)
        data = self.client.get(self.group_url(self.group_b)).json()
        self.assertTrue(data['ruling']['has_rulings'])
        self.assertIn(label, str(self.client.get(history_url).json()))


class RulingHooksTests(FinalRulingTestCase):
    """«Dictaminar» exige un dictamen distinto; observable y eje, un hijo
    resuelto por dictamen; «Aprobar» borra los dictámenes en cualquier
    llegada; el comentario de «Resuelto por dictamen» es obligatorio y
    no se borra."""

    def test_ruled_group_needs_a_different_ruling(self):
        self.phase_group_b(declared=3)
        target = status(RULED)
        self.assertEqual(validate_transition(
            self.reviewer, self.group_b, target, 'Dictamen.'),
            [NO_RULING_MESSAGE])
        self.rule(self.group_b, {'b_responses': [{
            'question': self.bq.pk, 'final_academic_instances_complying': 3}]})
        row = self.group_b.b_responses.get()
        self.assertIsNone(row.final_academic_instances_complying)
        self.assertEqual(validate_transition(
            self.reviewer, self.group_b, target, 'Dictamen.'),
            [NO_RULING_MESSAGE])
        self.rule(self.group_b, {'b_responses': [{
            'question': self.bq.pk, 'final_academic_instances_complying': 2}]})
        self.assertEqual(validate_transition(
            self.reviewer, self.group_b, target, 'Dictamen.'), [])

    def test_explicit_ruling_on_unanswered_question_counts(self):
        force(self.axis_value, PHASE)
        force(self.group_a, PHASE)
        response = self.rule(self.group_a, {'a_responses': [{
            'question': self.aq1.pk, 'final_option': self.no.pk}]})
        self.assertEqual(response.status_code, 200, response.content)
        row = self.group_a.a_responses.get()
        self.assertIsNone(row.selected_option)
        self.assertEqual(row.final_option, self.no)
        self.assertTrue(response.json()['ruling']['has_rulings'])
        self.assertEqual(validate_transition(
            self.reviewer, self.group_a, status(RULED), 'Dictamen.'), [])

    def test_parent_needs_a_ruled_child(self):
        force(self.axis_value, PHASE)
        force(self.obs_response, PHASE)
        self.obs_response.statuses.update(status_id='cp_approved')
        self.assertEqual(validate_transition(
            self.reviewer, self.obs_response, status(RULED), 'Dictamen.'),
            [NO_RULED_CHILD])
        force(self.group_b, RULED)
        self.obs_response.refresh_from_db()
        self.assertEqual(validate_transition(
            self.reviewer, self.obs_response, status(RULED), 'Dictamen.'),
            [])
        # Un hijo resuelto por dictamen impide «Aprobado» en el padre.
        self.assertTrue(validate_transition(
            self.reviewer, self.obs_response, status('cp_approved')))

    def test_approve_deletes_rulings_from_phase_and_readjust(self):
        row = self.phase_group_b(declared=3)
        self.rule(self.group_b, {'b_responses': [{
            'question': self.bq.pk, 'final_academic_instances_complying': 1}]})
        execute_transition(self.reviewer, self.group_b, status('cp_approved'))
        row.refresh_from_db()
        self.assertIsNone(row.final_academic_instances_complying)
        # También al llegar desde «Reajuste solicitado».
        BResponse.objects.filter(pk=row.pk).update(
            final_academic_instances_complying=1)
        force(self.axis_value, 'cp_voluntary_readjust')
        force(self.group_b, 'cp_voluntary_readjust')
        execute_transition(self.reviewer, self.group_b, status('cp_approved'))
        row.refresh_from_db()
        self.assertIsNone(row.final_academic_instances_complying)

    def test_ruled_comment_required_and_protected(self):
        self.phase_group_b(declared=3)
        self.rule(self.group_b, {'b_responses': [{
            'question': self.bq.pk, 'final_academic_instances_complying': 1}]})
        url = self.transitions_url(self.group_b)
        response = self.client.post(url, {'target_status': RULED})
        self.assertEqual(response.status_code, 400)
        response = self.client.post(
            url, {'target_status': RULED, 'comment': 'Sin evidencia.'})
        self.assertEqual(response.status_code, 201, response.content)
        event = response.json()['id']
        detail = reverse('flow-event-detail', args=[
            'answer', 'groupresponse', self.group_b.pk, event])
        self.assertEqual(self.client.delete(detail).status_code, 403)
        self.assertEqual(self.client.patch(
            detail, {'comment': 'Sin evidencia suficiente.'}).status_code, 200)


class RulingWritesTests(FinalRulingTestCase):
    """Quién escribe y quién ve el dictamen; su borrado cuando la IES
    cambia lo declarado; el dictamen y el valor otorgado por tipo; los
    topes; la unicidad por grupo y pregunta."""

    def test_reviewer_writes_rulings_only_in_phase(self):
        BResponse.objects.create(
            group_response=self.group_b, question=self.bq,
            academic_instances_complying=3)
        force(self.axis_value, 'cp_in_review')
        force(self.group_b, 'cp_completed')
        payload = {'b_responses': [{
            'question': self.bq.pk, 'final_academic_instances_complying': 1,
            'academic_instances_complying': 9}]}
        response = self.rule(self.group_b, payload)
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.json()['code'], 'not_editable')
        force(self.axis_value, PHASE)
        force(self.group_b, PHASE)
        response = self.rule(self.group_b, payload)
        self.assertEqual(response.status_code, 200, response.content)
        row = response.json()['b_responses'][0]
        # Lo declarado por la revisora se descarta en silencio.
        self.assertEqual(row['academic_instances_complying'], 3)
        self.assertEqual(row['final_academic_instances_complying'], 1)
        self.assertEqual(response.json()['status'], PHASE)

    def test_ies_never_writes_and_sees_only_when_resolved(self):
        row = self.phase_group_b(declared=3)
        self.rule(self.group_b, {'b_responses': [{
            'question': self.bq.pk, 'final_academic_instances_complying': 1}]})
        self.client.force_authenticate(self.ies_a)
        axis_url = reverse('axis_value-detail', args=[self.axis_value.pk])

        def ies_group() -> dict:
            data = self.client.get(axis_url).json()
            return next(g for o in data['observable_responses']
                        for g in o['group_responses']
                        if g['id'] == self.group_b.pk)
        group = ies_group()
        self.assertNotIn('final_academic_instances_complying',
                         group['b_responses'][0])
        self.assertIsNone(group['ruling'])
        # Por el motor: lo que la IES ve depende del evento de llegada.
        execute_transition(self.reviewer, self.group_b, status(RULED),
                           'Valor final.')
        group = ies_group()
        self.assertEqual(
            group['b_responses'][0]['final_academic_instances_complying'], 1)
        self.assertTrue(group['ruling']['has_rulings'])
        # Y no lo escribe: su campo de dictamen se descarta.
        force(self.axis_value, 'cp_in_adjustment')
        force(self.group_b, 'cp_in_adjustment')
        response = self.client.patch(self.group_url(self.group_b), {
            'b_responses': [{'question': self.bq.pk,
                             'academic_instances_complying': 3,
                             'final_academic_instances_complying': 3}]},
            format='json')
        self.assertEqual(response.status_code, 200, response.content)
        row.refresh_from_db()
        self.assertEqual(row.final_academic_instances_complying, 1)

    def test_ies_change_of_declared_value_clears_the_ruling(self):
        row = BResponse.objects.create(
            group_response=self.group_b, question=self.bq,
            academic_instances_complying=3,
            final_academic_instances_complying=1)
        force(self.axis_value, 'cp_in_adjustment')
        force(self.group_b, 'cp_in_adjustment')
        self.client.force_authenticate(self.ies_a)
        same = {'b_responses': [{'question': self.bq.pk,
                                 'academic_instances_complying': 3}]}
        self.client.patch(self.group_url(self.group_b), same, format='json')
        row.refresh_from_db()
        self.assertEqual(row.final_academic_instances_complying, 1)
        same['b_responses'][0]['academic_instances_complying'] = 2
        self.client.patch(self.group_url(self.group_b), same, format='json')
        row.refresh_from_db()
        self.assertEqual(row.academic_instances_complying, 2)
        self.assertIsNone(row.final_academic_instances_complying)

    def test_rulings_and_granted_value_per_type(self):
        a_row = AResponse.objects.create(
            group_response=self.group_a, question=self.aq1,
            selected_option=self.yes, final_option=self.partial)
        self.assertEqual(granted_score(a_row), Decimal('0.5'))
        a_row.final_option = None
        self.assertEqual(granted_score(a_row), Decimal('1'))
        a_row.selected_option = None
        self.assertEqual(granted_score(a_row), Decimal('0'))

        b_row = BResponse(academic_instances_complying=3,
                          admin_instances_complying=2,
                          final_admin_instances_complying=0)
        self.assertEqual(granted_values(b_row), {
            'academic_instances_complying': 3,
            'admin_instances_complying': 0})
        plan = PlanResponse(media_plans=4, final_media_plans=5,
                            superior_plans=1)
        self.assertEqual(granted_values(plan)['media_plans'], 5)
        self.assertEqual(granted_values(plan)['superior_plans'], 1)
        special = SpecialResponse(total=10, complying=4, final_complying=2)
        self.assertEqual(granted_values(special),
                         {'total': 10, 'complying': 2})

        reach = ReachResponse.objects.create(
            group_response=self.group_reach, question=self.rq)
        reach.sectors.add(self.main_sector, self.extra_sector)
        self.assertEqual(granted_values(reach)['sectors'],
                         {self.main_sector.pk, self.extra_sector.pk})
        reach.final_sectors_ruled = True
        self.assertEqual(granted_values(reach)['sectors'], set())
        reach.final_sectors.add(self.main_sector)
        self.assertEqual(granted_values(reach)['sectors'],
                         {self.main_sector.pk})
        reach.final_not_focalized = True
        self.assertEqual(granted_values(reach)['sectors'], set())

    def test_reach_ruling_through_the_api(self):
        force(self.axis_value, PHASE)
        force(self.group_reach, PHASE)
        reach = ReachResponse.objects.create(
            group_response=self.group_reach, question=self.rq)
        reach.sectors.add(self.main_sector)
        response = self.rule(self.group_reach, {'reach_responses': [{
            'question': self.rq.pk, 'final_sectors': []}]})
        self.assertEqual(response.status_code, 200, response.content)
        reach.refresh_from_db()
        self.assertTrue(reach.final_sectors_ruled)
        self.assertEqual(granted_values(reach)['sectors'], set())
        # La misma lista que lo declarado equivale a aceptar.
        self.rule(self.group_reach, {'reach_responses': [{
            'question': self.rq.pk, 'final_sectors': [self.main_sector.pk]}]})
        reach.refresh_from_db()
        self.assertFalse(reach.final_sectors_ruled)
        self.rule(self.group_reach, {'reach_responses': [{
            'question': self.rq.pk, 'final_not_focalized': True}]})
        reach.refresh_from_db()
        self.assertTrue(reach.final_not_focalized)

    def test_caps_on_final_values(self):
        self.gen_answer(self.gq_academic, 3)
        self.phase_group_b(declared=3)
        response = self.rule(self.group_b, {'b_responses': [{
            'question': self.bq.pk, 'final_academic_instances_complying': 5}]})
        self.assertEqual(len(response.json()['ruling']['errors']), 1)
        errors = validate_transition(
            self.reviewer, self.group_b, status(RULED), 'Dictamen.')
        self.assertEqual(len(errors), 1)
        self.assertIn('rebasa', errors[0])

        special_group = self.special_response.statuses.get(
            question_type_id='special')
        SpecialResponse.objects.create(
            group_response=special_group, question=self.sq, total=5,
            complying=3, final_total=2)
        self.assertIn('rebasan el total', ruling_errors(special_group)[0])

        plan_group = self.plan_response.statuses.get(question_type_id='plans')
        self.gen_answer(self.gq_superior, 4)
        PlanResponse.objects.create(
            group_response=plan_group, question=self.pq, superior_plans=2,
            final_superior_plans=6)
        self.assertEqual(len(ruling_errors(plan_group)), 1)

    def test_one_row_per_group_and_question(self):
        AResponse.objects.create(
            group_response=self.group_a, question=self.aq1,
            selected_option=self.yes)
        with self.assertRaises(IntegrityError), transaction.atomic():
            AResponse.objects.create(
                group_response=self.group_a, question=self.aq1,
                selected_option=self.no)


class PartialAndInitAnswerTests(FinalRulingTestCase):
    """«Parcialmente» en la escala A y en la pregunta inicial."""

    def test_scale_has_partial_in_the_middle(self):
        self.assertEqual(self.partial.text, 'Parcialmente')
        self.client.force_authenticate(self.ies_a)
        data = self.client.get(
            reverse('axis_value-detail', args=[self.axis_value.pk])).json()
        self.assertEqual([o['text'] for o in data['a_options']],
                         ['Sí', 'Parcialmente', 'No'])
        response = self.client.patch(
            reverse('group_response-detail', args=[self.group_a.pk]),
            {'a_responses': [{'question': self.aq1.pk,
                              'selected_option': self.partial.pk}]},
            format='json')
        self.assertEqual(response.status_code, 200, response.content)

    def test_option_catalog_edits_text_only(self):
        self.client.force_authenticate(self.reviewer)
        url = f'/api/catalogs/a_option/{self.partial.pk}/'
        response = self.client.patch(
            url, {'text': 'En parte', 'value': '0.8'}, format='json')
        self.assertEqual(response.status_code, 200, response.content)
        self.partial.refresh_from_db()
        self.assertEqual(self.partial.value, Decimal('0.5'))
        self.assertEqual(self.client.delete(url).status_code, 405)
        self.assertEqual(self.client.post(
            '/api/catalogs/a_option/', {'text': 'Otra', 'value': 2},
            format='json').status_code, 405)

    def test_partial_follows_the_yes_branch(self):
        ObservableResponse.objects.filter(pk=self.obs_response.pk).update(
            init_answer=None)
        self.obs_response.refresh_from_db()
        set_init_value(self.ies_a, self.obs_response, 'partial')
        self.obs_response.refresh_from_db()
        self.assertEqual(self.obs_response.status_id, 'cp_filling')
        set_init_value(self.ies_a, self.obs_response, 'no')
        set_init_value(self.ies_a, self.obs_response, 'partial')
        self.obs_response.refresh_from_db()
        self.assertEqual(self.obs_response.status_id, 'cp_filling')
        self.assertEqual(set(self.obs_response.statuses.values_list(
            'status_id', flat=True)), {'cp_filling'})

    def test_api_takes_init_answer_and_the_legacy_boolean(self):
        url = reverse('observable_response-detail',
                      args=[self.obs_response.pk])
        self.client.force_authenticate(self.ies_a)
        data = self.client.patch(
            url, {'init_answer': 'partial'}, format='json').json()
        self.assertEqual((data['init_answer'], data['value']),
                         ('partial', True))
        data = self.client.patch(url, {'value': False}, format='json').json()
        self.assertEqual((data['init_answer'], data['value']), ('no', False))
        response = self.client.patch(
            url, {'init_answer': 'quizá'}, format='json')
        self.assertEqual(response.status_code, 400)


class StuckAxisRegressionTests(FinalRulingTestCase):
    """Los dos atascos que el motor dejaba al cerrar el hueco de la raíz:
    ningún eje se atora."""

    def test_no_readjust_mid_round_the_ies_reopens_directly(self):
        """Antes: con el eje en ajustes, la IES pedía reajuste de un grupo
        aprobado, `cp_voluntary_readjust` subía al eje y su única salida
        exigía hijos que nadie podía mover. Ahora el reajuste a media
        ronda se rechaza y la IES retoma el grupo aprobado directo."""
        force(self.axis_value, 'cp_need_changes')
        self.set_tree(self.obs_response, 'cp_need_changes')
        self.set_tree(self.plan_response, 'cp_approved')
        self.set_tree(self.special_response, 'cp_approved')
        execute_transition(self.ies_a, self.group_a,
                           status('cp_in_adjustment'))
        self.axis_value.refresh_from_db()
        self.assertEqual(self.axis_value.status_id, 'cp_in_adjustment')

        approved = self.plan_response.statuses.get(question_type_id='plans')
        self.assertEqual(validate_transition(
            self.ies_a, approved, status('cp_voluntary_readjust'),
            'Corregir.'), [READJUST_AXIS_OPEN])
        self.assertEqual(validate_transition(
            self.ies_a, approved, status('cp_in_adjustment')), [])
        execute_transition(self.ies_a, approved, status('cp_in_adjustment'))
        self.refresh(self.axis_value, self.plan_response)
        self.assertEqual(self.plan_response.status_id, 'cp_in_adjustment')
        self.assertEqual(self.axis_value.status.role, 'ies')

    def test_readjust_only_on_a_group_with_the_axis_closed(self):
        force(self.axis_value, 'cp_approved')
        self.set_tree(self.plan_response, 'cp_approved')
        target = status('cp_voluntary_readjust')
        self.assertEqual(validate_transition(
            self.ies_a, self.plan_response, target, 'Corregir.'),
            [READJUST_GROUP_ONLY])
        group = self.plan_response.statuses.get(question_type_id='plans')
        self.assertEqual(validate_transition(
            self.ies_a, group, status('cp_in_adjustment')),
            [REOPEN_AXIS_CLOSED])
        execute_transition(self.ies_a, group, target, 'Corregir.')
        self.refresh(self.plan_response, self.axis_value)
        self.assertEqual(self.plan_response.status_id, 'cp_voluntary_readjust')
        self.assertEqual(self.axis_value.status_id, 'cp_voluntary_readjust')

    def test_preliminary_approval_no_longer_blocks_the_axis(self):
        """Antes: un observable en `cp_partial_approved` con el eje en
        revisión no era hijo válido de ninguna salida del eje."""
        force(self.axis_value, 'cp_in_review')
        self.set_tree(self.obs_response, 'cp_partial')
        self.set_tree(self.plan_response, 'cp_completed')
        self.set_tree(self.special_response, 'cp_completed')
        self.obs_response.statuses.update(status_id='cp_approved')
        execute_transition(self.reviewer, self.obs_response,
                           status('cp_partial_approved'))
        for row in (self.plan_response, self.special_response):
            row.statuses.update(status_id='cp_approved')
            execute_transition(self.reviewer, row, status('cp_approved'))
        self.axis_value.refresh_from_db()
        self.assertEqual(validate_transition(
            self.reviewer, self.axis_value, status('cp_need_changes'),
            'Atiende.'), [])


class HistoryTests(FinalRulingTestCase):
    """django-reversion: el orden del M2M `sectors` no fabrica
    versiones."""

    def test_sectors_order_does_not_create_false_versions(self):
        first = Sector.objects.create(name='Uno', order=2)
        second = Sector.objects.create(name='Dos', order=1)
        reach = ReachResponse.objects.create(
            group_response=self.group_reach, question=self.rq)
        reach.sectors.add(first, second)
        take_snapshot([reach], self.ies_a, 'cp_filling')
        # El cliente reordena el catálogo de sectores: el mismo conjunto
        # sale ahora en otro orden de la consulta (`Sector.Meta.ordering`).
        Sector.objects.filter(pk=first.pk).update(order=0)
        reach = ReachResponse.objects.get(pk=reach.pk)
        take_snapshot([reach], self.ies_a, 'cp_completed')
        versions = Version.objects.get_for_object(reach)
        self.assertEqual(versions.count(), 1)
        reach.sectors.remove(first)
        take_snapshot([reach], self.ies_a, 'cp_completed')
        self.assertEqual(versions.count(), 2)
