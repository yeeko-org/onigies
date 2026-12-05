"""Reproductions with the REAL engine (test database) of the four trap
classes found by the model. Each test drives the public services along
the shortest realistic path and prints what every actor gets when trying
the exits. Run from the repo root:
TOX_PARALLEL_ENV=seedaudit api/venv/bin/pytest -c api/pytest.ini \
  /tmp/seed-audit/test_repro.py -q -p no:cacheprovider -s
"""
import sys
from datetime import timedelta

from django.utils import timezone
from rest_framework.test import APITestCase

sys.path.insert(0, '/tmp/seed-audit')
from answer.final_ruling import start_final_ruling  # noqa: E402
from answer.models import (AResponse, GroupResponse,  # noqa: E402
                           ObservableResponse, SpecialResponse)
from answer.services import InitValueError, set_init_value  # noqa: E402
from flow.models import Status  # noqa: E402
from flow.permissions import user_can_edit_flow_content  # noqa: E402
from flow.seed import seed_flow  # noqa: E402
from flow.services import (assign_auto_status, execute_transition,  # noqa
                           validate_admin_transition, validate_transition)
from ies.models import Institution, Period, User  # noqa: E402
from indicator.models import Axis, Component, Observable  # noqa: E402
from question.initial_data import InitQuestionTypes  # noqa: E402
from question.models import (AOption, AQuestion,  # noqa: E402
                             ObservableQuestionType, SpecialQuestion)
from survey.models import AxisValue  # noqa: E402


def S(name):
    return Status.objects.get(name=name)


class ReproTests(APITestCase):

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
        cls.aq1 = AQuestion.objects.create(observable=cls.ob1, text='q',
                                           order=1)
        cls.aq2 = AQuestion.objects.create(observable=cls.ob2, text='q',
                                           order=1)
        cls.sq = SpecialQuestion.objects.create(observable=cls.ob1,
                                                text='Proyectos')
        for o, types in ((cls.ob1, ('a_questions', 'special', 'population')),
                         (cls.ob2, ('a_questions',))):
            for t in types:
                ObservableQuestionType.objects.create(
                    observable=o, question_type_id=t)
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
        cls.admin = User.objects.create_user('adm', password='x',
                                             is_staff=True)

    def setUp(self):
        self.A = AxisValue.objects.get(survey=self.survey)
        self.O1 = ObservableResponse.objects.get(axis_value=self.A,
                                                 observable=self.ob1)
        self.O2 = ObservableResponse.objects.get(axis_value=self.A,
                                                 observable=self.ob2)
        self.Ga = self.O1.statuses.get(question_type_id='a_questions')
        self.Gs = self.O1.statuses.get(question_type_id='special')
        self.Gp = self.O1.statuses.get(question_type_id='population')
        self.G2 = self.O2.statuses.get(question_type_id='a_questions')

    # ---- helpers -------------------------------------------------------
    def fresh(self):
        for name in ('A', 'O1', 'O2', 'Ga', 'Gs', 'Gp', 'G2'):
            getattr(self, name).refresh_from_db()

    def go(self, user, obj, target, comment='motivo'):
        obj.refresh_from_db()
        execute_transition(user, obj, S(target), comment)
        self.fresh()

    def fill_a(self, group, question):
        AResponse.objects.update_or_create(
            group_response=group, question=question,
            defaults={'selected_option': self.yes})
        assign_auto_status(self.ies, GroupResponse.objects.get(pk=group.pk))
        self.fresh()

    def fill_special(self, complete=True):
        if complete:
            SpecialResponse.objects.update_or_create(
                group_response=self.Gs, question=self.sq,
                defaults={'total': 5, 'complying': 3})
        assign_auto_status(self.ies,
                           GroupResponse.objects.get(pk=self.Gs.pk))
        self.fresh()

    def tree(self):
        self.fresh()
        return (f'A={self.A.status_id} O1={self.O1.status_id} '
                f'Ga={self.Ga.status_id} Gs={self.Gs.status_id} '
                f'Gp={self.Gp.status_id} O2={self.O2.status_id} '
                f'G2={self.G2.status_id}')

    def probe(self, title, tries):
        print(f'\n--- {title}\n    {self.tree()}')
        for who, obj, target in tries:
            user = {'ies': self.ies, 'rev': self.rev}[who]
            obj.refresh_from_db()
            errs = validate_transition(user, obj, S(target), 'motivo')
            name = type(obj).__name__
            print(f'    {who:3s} {name}:{obj.status_id} -> {target}: '
                  f'{errs or "ALLOWED"}')
        for obj in (self.O1, self.Ga, self.Gs):
            obj.refresh_from_db()
            for t in ('cp_need_changes', 'cp_approved'):
                errs = validate_admin_transition(self.admin, obj, S(t),
                                                 'motivo')
                print(f'    admin valve {type(obj).__name__}:'
                      f'{obj.status_id} -> {t}: {errs or "ALLOWED"}')

    def closed_axis(self):
        """O1 answered «Sí», both groups completed and approved; O2 «No»;
        axis approved."""
        set_init_value(self.ies, self.O1, 'yes')
        set_init_value(self.ies, self.O2, 'no')
        self.fill_a(self.Ga, self.aq1)
        self.fill_special()
        self.go(self.ies, self.Ga, 'cp_completed')
        self.go(self.ies, self.Gs, 'cp_completed')
        self.go(self.ies, self.O1, 'cp_completed')
        self.go(self.ies, self.A, 'cp_sent')
        self.go(self.rev, self.A, 'cp_in_review')
        self.go(self.rev, self.Ga, 'cp_approved')
        self.go(self.rev, self.Gs, 'cp_approved')
        self.go(self.rev, self.O1, 'cp_approved')
        self.go(self.rev, self.A, 'cp_approved')

    # ---- F1: readjust strand ---------------------------------------------
    def test_f1_readjust_strand(self):
        self.closed_axis()
        self.go(self.ies, self.Ga, 'cp_voluntary_readjust', 'Corregir.')
        self.go(self.rev, self.A, 'cp_need_changes', 'Atiende.')
        self.go(self.ies, self.A, 'cp_in_adjustment')
        self.probe('F1 after the reviewer lowered the axis first', [
            ('ies', self.A, 'cp_resent'),
            ('ies', self.O1, 'cp_need_changes'),
            ('rev', self.O1, 'cp_need_changes'),
            ('rev', self.Ga, 'cp_need_changes'),
            ('ies', self.Gs, 'cp_in_adjustment'),
        ])
        try:
            set_init_value(self.ies, self.O1, 'no')
            print('    ies O1 init=no: ALLOWED', self.tree())
        except InitValueError as exc:
            print('    ies O1 init=no:', exc.args[0])
        self.assertEqual(self.A.status_id, 'cp_in_adjustment')

    # ---- F2: adjusted + postponed inside one observable ------------------
    def test_f2_adjusted_plus_postponed(self):
        set_init_value(self.ies, self.O1, 'yes')
        set_init_value(self.ies, self.O2, 'no')
        self.fill_a(self.Ga, self.aq1)
        self.fill_special(complete=False)            # saved, incomplete
        self.go(self.ies, self.Gs, 'cp_postponed')
        self.go(self.ies, self.Ga, 'cp_completed')
        self.go(self.ies, self.O1, 'cp_postponed')
        self.go(self.ies, self.A, 'cp_sent')
        self.go(self.rev, self.A, 'cp_in_review')
        self.go(self.rev, self.Ga, 'cp_need_changes', 'Corrige.')
        self.go(self.rev, self.A, 'cp_need_changes', 'Corrige.')
        self.go(self.ies, self.Ga, 'cp_in_adjustment')
        self.go(self.ies, self.Ga, 'cp_adjusted')
        self.probe('F2 one group adjusted, the other postponed and '
                   'incomplete', [
                       ('ies', self.O1, 'cp_adjusted'),
                       ('ies', self.O1, 'cp_postponed'),
                       ('ies', self.Gs, 'cp_completed'),
                       ('ies', self.A, 'cp_resent'),
                   ])
        print('    ies can edit the postponed group content:',
              user_can_edit_flow_content(self.ies, self.Gs))
        try:
            set_init_value(self.ies, self.O1, 'no')
            print('    ies O1 init=no: ALLOWED')
        except InitValueError as exc:
            print('    ies O1 init=no:', exc.args[0])
        self.assertEqual(self.O1.status_id, 'cp_in_adjustment')

    # ---- F4: a returned round after a ruled close ------------------------
    def test_f4_ruled_sibling(self):
        set_init_value(self.ies, self.O1, 'yes')
        set_init_value(self.ies, self.O2, 'no')
        self.fill_a(self.Ga, self.aq1)
        self.fill_special()
        self.go(self.ies, self.Ga, 'cp_completed')
        self.go(self.ies, self.Gs, 'cp_completed')
        self.go(self.ies, self.O1, 'cp_completed')
        self.go(self.ies, self.A, 'cp_sent')
        start_final_ruling(self.rev, self.A, 'Cerramos.')
        self.fresh()
        AResponse.objects.filter(group_response=self.Ga).update(
            final_option=self.no)                     # the reviewer's ruling
        self.go(self.rev, self.Ga, 'cp_ruled', 'Valor final: No.')
        self.go(self.rev, self.Gs, 'cp_approved')
        self.go(self.rev, self.O1, 'cp_ruled', 'Dictamen.')
        self.go(self.rev, self.A, 'cp_ruled', 'Dictamen.')
        self.go(self.ies, self.Gs, 'cp_voluntary_readjust', 'Corregir.')
        self.go(self.rev, self.Gs, 'cp_need_changes', 'Corrige.')
        self.go(self.rev, self.O1, 'cp_need_changes', 'Corrige.')
        self.go(self.rev, self.A, 'cp_need_changes', 'Corrige.')
        self.go(self.ies, self.Gs, 'cp_in_adjustment')
        self.go(self.ies, self.Gs, 'cp_adjusted')
        self.go(self.ies, self.O1, 'cp_adjusted')
        self.go(self.ies, self.A, 'cp_resent')
        self.go(self.rev, self.A, 'cp_in_review')
        self.go(self.rev, self.Gs, 'cp_approved')
        self.probe('F4 the returned round cannot close', [
            ('rev', self.O1, 'cp_approved'),
            ('rev', self.O1, 'cp_ruled'),
            ('rev', self.A, 'cp_approved'),
            ('rev', self.A, 'cp_ruled'),
            ('ies', self.Ga, 'cp_voluntary_readjust'),
            ('ies', self.Ga, 'cp_in_adjustment'),
        ])
        self.assertEqual(self.Ga.status_id, 'cp_ruled')

    # ---- F5: «No» -> «Sí» under a closed axis ------------------------------
    def test_f5_init_change_on_closed_axis(self):
        self.closed_axis()
        set_init_value(self.ies, self.O2, 'yes')
        self.fresh()
        print(f'\n--- F5 after «Sí» on O2 with the axis approved:\n    '
              f'{self.tree()}')
        self.go(self.ies, self.Ga, 'cp_voluntary_readjust', 'Corregir.')
        self.probe('F5 then a readjust elsewhere', [
            ('rev', self.A, 'cp_need_changes'),
            ('rev', self.A, 'cp_approved'),
            ('ies', self.O2, 'cp_completed'),
            ('ies', self.G2, 'cp_completed'),
        ])
        self.assertEqual(self.O2.status_id, 'cp_filling')
