"""Run 3 (HEAD 2a01453): real-engine reproductions of what the run-3
model and differential found. Labels are mine:
  X1 «regla bp fuera de su nivel»: a transition request towards a status
     of the other bp level runs that status's entry rule on the wrong
     model (practice_complete on the package, has_active_practice on a
     practice) and the request dies with AttributeError (HTTP 500)
     instead of the 400 «no aplica a este tipo de objeto». FIXED in
     33d29cc (each bp rule returns [] off its level): test_x1 now
     asserts the 400.
  HPA «preliminar todo aprobado»: an observable in cp_partial whose
     blocks are all approved cannot be approved by the reviewer; the axis
     has to go back to the IES and come again. CLOSED in run 4 (decision
     of 2026-12-07: edge cp_partial -> cp_approved, and the request needs
     a postponed block): test_hpa_round_trip now asserts the direct close.
  F3 «revisado que se olvida»: the «No» door passes over a block the
     review already decided. ACCEPTED in run 4 (decision of 2026-12-07:
     with the axis open and in the IES's turn «No» always passes):
     test_f3 now asserts «No» over a block still approved.
Each test asserts the behaviour found, so it FAILS once it changes.
Run from the repo root:
TOX_PARALLEL_ENV=seedaudit3r_repro3 api/venv/bin/pytest -c api/pytest.ini \
  api/.claude/seed-audit/test_repro3.py -q -p no:cacheprovider -s
"""
from datetime import timedelta

from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase

from answer.models import ObservableResponse
from answer.services import set_init_value
from example.models import GoodPractice, GoodPracticePackage
from flow.models import Status
from flow.seed import seed_flow
from flow.services import execute_transition, validate_transition
from ies.models import Institution, Period, User
from indicator.models import Axis, Component, Observable
from question.initial_data import InitQuestionTypes
from question.models import AOption, AQuestion, ObservableQuestionType
from survey.models import AxisValue


def S(name):
    return Status.objects.get(name=name)


class BpWrongLevelTests(APITestCase):

    @classmethod
    def setUpTestData(cls):
        seed_flow()
        cls.period = Period.objects.create(year=2025)
        cls.inst = Institution.objects.create(name='IES', acronym='IES')
        cls.survey = cls.inst.surveys.get(period=cls.period)
        cls.package = cls.survey.packages.first()
        cls.ies = User.objects.create_user('ies', password='x',
                                           institution=cls.inst)

    def post(self, model_name, pk, target):
        self.client.force_authenticate(self.ies)
        self.client.raise_request_exception = False
        url = reverse('flow-transitions', args=['example', model_name, pk])
        return self.client.post(url, {'target_status': target}).status_code

    def test_x1_bp_rule_on_the_wrong_level(self):
        practice = GoodPractice.objects.create(package=self.package,
                                               name='P')
        print('\n--- X1 transition requests towards the other bp level')
        codes = {}
        for model_name, obj, target in (
                ('goodpracticepackage', self.package, 'bp_completed'),
                ('goodpractice', practice, 'bp_sent'),
                ('goodpracticepackage', self.package, 'bp_finished')):
            obj.refresh_from_db()
            codes[(model_name, target)] = self.post(model_name, obj.pk,
                                                    target)
            print(f'    POST {model_name}:{obj.status_id} -> {target}: '
                  f'HTTP {codes[(model_name, target)]}')
        self.assertEqual(codes[('goodpracticepackage', 'bp_completed')],
                         400)
        self.assertEqual(codes[('goodpractice', 'bp_sent')], 400)


class PreliminaryAllApprovedTests(APITestCase):

    @classmethod
    def setUpTestData(cls):
        seed_flow()
        InitQuestionTypes()
        cls.yes = AOption.objects.create(text='Sí', value=1)
        cls.no = AOption.objects.create(text='No', value=0)
        axis = Axis.objects.create(name='Eje 1', color='blue', order=1)
        comp = Component.objects.create(name='C1', axis=axis)
        cls.ob1 = Observable.objects.create(
            component=comp, number='1.1', order=1, name='O1',
            init_question='¿?')
        cls.ob2 = Observable.objects.create(
            component=comp, number='1.2', order=2, name='O2',
            init_question='¿?')
        cls.aq2 = AQuestion.objects.create(observable=cls.ob2, text='q',
                                           order=1)
        ObservableQuestionType.objects.create(
            observable=cls.ob1, question_type_id='a_questions')
        ObservableQuestionType.objects.create(
            observable=cls.ob2, question_type_id='a_questions')
        cls.period = Period.objects.create(
            year=2026, cp_open_at=timezone.now() - timedelta(days=1))
        cls.inst = Institution.objects.create(name='IES', acronym='IES')
        cls.survey = cls.inst.surveys.get(period=cls.period)
        type(cls.survey.general_package).objects.filter(
            pk=cls.survey.general_package.pk).update(status_id='gen_finished')
        cls.ies = User.objects.create_user('ies', password='x',
                                           institution=cls.inst)
        cls.rev = User.objects.create_user('rev', password='x',
                                           reviewer=True)

    def go(self, user, obj, target, comment='motivo'):
        obj.refresh_from_db()
        execute_transition(user, obj, S(target), comment)
        obj.refresh_from_db()

    def test_hpa_round_trip(self):
        """Run 4: a request without a postponed block is refused; with
        the postponed block completed after the request, the reviewer
        approves the observable directly and the axis closes without a
        round trip through the IES."""
        A = AxisValue.objects.get(survey=self.survey)
        O1 = ObservableResponse.objects.get(axis_value=A,
                                            observable=self.ob1)
        O2 = ObservableResponse.objects.get(axis_value=A,
                                            observable=self.ob2)
        G2 = O2.statuses.get()
        set_init_value(self.ies, O1, 'no')
        set_init_value(self.ies, O2, 'yes')
        self.client.force_authenticate(self.ies)
        self.client.patch(reverse('group_response-detail', args=[G2.pk]),
                          {'a_responses': [{'question': self.aq2.pk,
                                            'selected_option': self.yes.pk}]},
                          format='json')
        self.go(self.ies, G2, 'cp_completed')
        O2.refresh_from_db()
        refused = validate_transition(self.ies, O2, S('cp_partial'), 'x')
        print(f'\n--- HPA run 4: request with no postponed block: '
              f'{refused or "ALLOWED"}')
        self.assertTrue(refused)
        # The block goes back to capture by a save, then is postponed.
        self.client.patch(reverse('group_response-detail', args=[G2.pk]),
                          {'a_responses': [{'question': self.aq2.pk,
                                            'selected_option': self.no.pk}]},
                          format='json')
        self.go(self.ies, G2, 'cp_postponed')
        self.go(self.ies, O2, 'cp_partial', 'Revisen esto.')
        self.go(self.ies, G2, 'cp_completed')
        self.go(self.ies, A, 'cp_sent')
        self.go(self.rev, A, 'cp_in_review')
        self.go(self.rev, G2, 'cp_approved')
        O2.refresh_from_db()
        errs = validate_transition(self.rev, O2, S('cp_approved'), 'x')
        print(f'    rev O2:{O2.status_id} -> cp_approved: '
              f'{errs or "ALLOWED"}')
        self.assertEqual(errs, [])
        self.go(self.rev, O2, 'cp_approved')
        self.go(self.rev, A, 'cp_approved')
        print(f'    closed directly: A={A.status_id} O2={O2.status_id} '
              f'G2={G2.status_id}')
        self.assertEqual(A.status_id, 'cp_approved')

    def test_f3_approved_block_negated(self):
        """F3, run 4: with the axis back in the IES's turn, «No» passes
        over a block the reviewer approved and nobody reopened (run 3
        refused this shape; only a block reopened and postponed passed)."""
        A = AxisValue.objects.get(survey=self.survey)
        O1 = ObservableResponse.objects.get(axis_value=A,
                                            observable=self.ob1)
        O2 = ObservableResponse.objects.get(axis_value=A,
                                            observable=self.ob2)
        G2 = O2.statuses.get()
        set_init_value(self.ies, O1, 'no')
        set_init_value(self.ies, O2, 'yes')
        self.client.force_authenticate(self.ies)
        self.client.patch(reverse('group_response-detail', args=[G2.pk]),
                          {'a_responses': [{'question': self.aq2.pk,
                                            'selected_option': self.yes.pk}]},
                          format='json')
        self.go(self.ies, G2, 'cp_completed')
        self.go(self.ies, O2, 'cp_completed')
        self.go(self.ies, A, 'cp_sent')
        self.go(self.rev, A, 'cp_in_review')
        self.go(self.rev, G2, 'cp_approved')
        self.go(self.rev, O2, 'cp_need_changes', 'Revisa el observable.')
        self.go(self.rev, A, 'cp_need_changes', 'Revisa el observable.')
        A.refresh_from_db()
        before = f'A={A.status_id} O2={O2.status_id} G2={G2.status_id}'
        set_init_value(self.ies, O2, 'no')
        for obj in (A, O2, G2):
            obj.refresh_from_db()
        print(f'\n--- F3 run 4: before «No»: {before}; after: '
              f'A={A.status_id} O2={O2.status_id} G2={G2.status_id}')
        self.assertEqual(G2.status_id, 'cp_not_present')
