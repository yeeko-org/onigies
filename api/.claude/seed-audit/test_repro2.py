"""Run 2: reproductions with the REAL engine (test database, real PATCH
endpoints where the IES saves) of the dead ends the run-2 model found at
HEAD 7329bcc. Each test drives the shortest realistic path, then prints
what every actor gets on every exit, and asserts the dead end (so a test
FAILS once the dead end is fixed). Labels are mine:
  N1 «preliminar sobre captura»: a completed group edited after its
     observable asked for a preliminary review.
  N2 «dictamen suelto»: a ruling kept by «Revertir dictaminación final»
     blocks every return (axis_without_rulings).
Run from the repo root:
TOX_PARALLEL_ENV=seedaudit3_repro2 api/venv/bin/pytest -c api/pytest.ini \
  api/.claude/seed-audit/test_repro2.py -q -p no:cacheprovider -s
"""
from datetime import timedelta

from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase

from answer.final_ruling import revert_final_ruling, start_final_ruling
from answer.models import AResponse, GroupResponse, ObservableResponse
from answer.services import set_init_value
from flow.models import Status
from flow.permissions import user_can_edit_flow_content
from flow.seed import seed_flow
from flow.services import (execute_transition, validate_admin_transition,
                           validate_transition)
from ies.models import Institution, Period, User
from indicator.models import Axis, Component, Observable
from question.initial_data import InitQuestionTypes
from question.models import (AOption, AQuestion, ObservableQuestionType,
                             SpecialQuestion)
from survey.models import AxisValue


def S(name):
    return Status.objects.get(name=name)


class Repro2Tests(APITestCase):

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

    def patch_a(self, group, question, option):
        """The IES saves an A-question group through the real endpoint."""
        self.client.force_authenticate(self.ies)
        url = reverse('group_response-detail', args=[group.pk])
        response = self.client.patch(url, {'a_responses': [
            {'question': question.pk, 'selected_option': option.pk}]},
            format='json')
        self.client.force_authenticate(None)
        self.fresh()
        return response.status_code

    def tree(self):
        self.fresh()
        return (f'A={self.A.status_id} O1={self.O1.status_id} '
                f'Ga={self.Ga.status_id} Gs={self.Gs.status_id} '
                f'Gp={self.Gp.status_id} O2={self.O2.status_id} '
                f'G2={self.G2.status_id}')

    def probe(self, title, tries, valve=()):
        """Every try must be rejected; returns the list of the allowed."""
        print(f'\n--- {title}\n    {self.tree()}')
        allowed = []
        for who, obj, target in tries:
            user = {'ies': self.ies, 'rev': self.rev}[who]
            obj.refresh_from_db()
            errs = validate_transition(user, obj, S(target), 'motivo')
            name = type(obj).__name__
            print(f'    {who:3s} {name}:{obj.status_id} -> {target}: '
                  f'{errs or "ALLOWED"}')
            if not errs:
                allowed.append((who, name, target))
        for obj in (self.A, self.O1, self.O2, self.Ga, self.Gs, self.G2):
            obj.refresh_from_db()
            print(f'    ies can edit {type(obj).__name__}:'
                  f'{obj.status_id}: '
                  f'{user_can_edit_flow_content(self.ies, obj)}')
        for obj, target in valve:
            obj.refresh_from_db()
            errs = validate_admin_transition(self.admin, obj, S(target),
                                             'motivo')
            print(f'    admin valve {type(obj).__name__}:{obj.status_id}'
                  f' -> {target}: {errs or "ALLOWED"}')
        return allowed

    def every_menu_move(self):
        """All menu transitions offered by the catalog to anybody now."""
        tries = []
        for obj in (self.A, self.O1, self.O2, self.Ga, self.Gs, self.Gp,
                    self.G2):
            obj.refresh_from_db()
            for target in obj.status.next_statuses.values_list(
                    'name', flat=True):
                for who in ('ies', 'rev'):
                    tries.append((who, obj, target))
        return tries

    def escape_by_final_ruling(self):
        start_final_ruling(self.rev, self.A, 'Cerramos.')
        self.fresh()
        print(f'    after a new start_final_ruling: {self.tree()}')
        self.assertEqual(self.A.status_id, 'cp_final_ruling')

    # ---- N1 ------------------------------------------------------------
    def test_n1_preliminary_over_capture(self):
        set_init_value(self.ies, self.O2, 'yes')
        self.assertEqual(self.patch_a(self.G2, self.aq2, self.yes), 200)
        self.go(self.ies, self.G2, 'cp_completed')
        self.go(self.ies, self.O2, 'cp_partial', 'Revisen lo listo.')
        # the IES corrects the completed block: on_save sends it back to
        # capture, the observable keeps «En revisión preliminar»
        self.assertEqual(self.patch_a(self.G2, self.aq2, self.no), 200)
        self.assertEqual((self.O2.status_id, self.G2.status_id),
                         ('cp_partial', 'cp_filling'))
        set_init_value(self.ies, self.O1, 'no')
        self.go(self.ies, self.A, 'cp_sent')
        self.go(self.rev, self.A, 'cp_in_review')
        allowed = self.probe('N1 the reviewer has nothing to move',
                             self.every_menu_move(),
                             valve=((self.G2, 'cp_approved'),
                                    (self.G2, 'cp_completed'),
                                    (self.O2, 'cp_need_changes')))
        self.assertEqual(allowed, [])
        self.escape_by_final_ruling()

    # ---- N2: preliminary review after a revert that kept a ruling ------
    def test_n2_stray_ruling_preliminary(self):
        set_init_value(self.ies, self.O1, 'no')
        set_init_value(self.ies, self.O2, 'yes')
        self.assertEqual(self.patch_a(self.G2, self.aq2, self.yes), 200)
        start_final_ruling(self.rev, self.A, 'Probamos.')
        AResponse.objects.filter(group_response=self.G2).update(
            final_option=self.no)               # the reviewer's ruling
        revert_final_ruling(self.admin, self.A, 'Fue un error.')
        self.fresh()
        print(f'\n--- N2a after the revert: {self.tree()}; G2 keeps a '
              f'ruling: {AResponse.objects.filter(group_response=self.G2, final_option__isnull=False).exists()}')
        self.go(self.ies, self.G2, 'cp_partial', 'Revisen esto.')
        self.go(self.ies, self.O2, 'cp_partial', 'Revisen esto.')
        self.go(self.ies, self.A, 'cp_sent')
        self.go(self.rev, self.A, 'cp_in_review')
        self.go(self.rev, self.G2, 'cp_partial_approved')
        self.go(self.rev, self.O2, 'cp_partial_approved')
        allowed = self.probe('N2a the axis can never return to the IES',
                             self.every_menu_move())
        self.assertEqual(allowed, [])
        self.escape_by_final_ruling()

    # ---- N2: readjust round after a revert that kept a ruling ----------
    def test_n2_stray_ruling_readjust(self):
        set_init_value(self.ies, self.O1, 'no')
        set_init_value(self.ies, self.O2, 'yes')
        self.assertEqual(self.patch_a(self.G2, self.aq2, self.yes), 200)
        self.go(self.ies, self.G2, 'cp_completed')
        self.go(self.ies, self.O2, 'cp_completed')
        self.go(self.ies, self.A, 'cp_sent')
        self.go(self.rev, self.A, 'cp_in_review')
        for obj in (self.G2, self.O2, self.A):
            self.go(self.rev, obj, 'cp_approved')
        self.go(self.ies, self.G2, 'cp_voluntary_readjust', 'Corregir.')
        self.go(self.rev, self.G2, 'cp_need_changes', 'Corrige.')
        start_final_ruling(self.rev, self.A, 'Mejor lo dictamino.')
        AResponse.objects.filter(group_response=self.G2).update(
            final_option=self.no)
        revert_final_ruling(self.admin, self.A, 'Siempre no.')
        self.fresh()
        allowed = self.probe('N2b the readjust can be neither returned '
                             'nor closed', self.every_menu_move())
        self.assertEqual(allowed, [])
        self.escape_by_final_ruling()


    # ---- review-active residual: a reviewed block re-marked completed ---
    def test_review_active_residual(self):
        """My label «revisado que se olvida»: `review_started` is a
        property of the status, so a block that passed the preliminary
        review and is marked «Completado» again no longer counts, and
        «No» goes through on its observable. Asserts that it does."""
        set_init_value(self.ies, self.O1, 'no')
        set_init_value(self.ies, self.O2, 'yes')
        self.assertEqual(self.patch_a(self.G2, self.aq2, self.yes), 200)
        self.go(self.ies, self.G2, 'cp_partial', 'Revisen esto.')
        self.go(self.ies, self.O2, 'cp_partial', 'Revisen esto.')
        self.go(self.ies, self.A, 'cp_sent')
        self.go(self.rev, self.A, 'cp_in_review')
        self.go(self.rev, self.G2, 'cp_partial_approved')
        self.go(self.rev, self.O2, 'cp_partial_approved')
        self.go(self.rev, self.A, 'cp_need_changes', 'Sigue.')
        self.go(self.ies, self.G2, 'cp_completed')
        before = self.tree()
        set_init_value(self.ies, self.O2, 'no')
        print(f'\n--- review-active residual\n    before: {before}\n'
              f'    after «No» on O2: {self.tree()}')
        self.assertEqual(self.O2.status_id, 'cp_not_present')

class GenNoTurnLockTests(APITestCase):
    """N3 (my label «generales sin candado de turno»): the Survey PATCH
    has no turn lock (task-55 covers only the period); since 7329bcc its
    `_content_saved` applies `on_save`, so a PATCH while the package is
    on the reviewer's side moves a group back to «Borrador» under
    «Enviado a revisión». Not a dead end: the reviewer still returns the
    package. Asserts the move happens."""

    @classmethod
    def setUpTestData(cls):
        from indicator.models import GeneralGroup
        from question.models import GeneralQuestion
        seed_flow()
        cls.period = Period.objects.create(year=2025)
        cls.group = GeneralGroup.objects.create(
            name='estructuras', public_name='Estructuras')
        cls.q = GeneralQuestion.objects.create(
            general_group=cls.group, name='academic_instances',
            text='Instancias académicas', order=1)
        cls.institution = Institution.objects.create(
            name='IES de prueba', acronym='IESP')
        cls.survey = cls.institution.surveys.get(period=cls.period)
        cls.ies = User.objects.create_user(
            'ies', password='x', institution=cls.institution)
        cls.rev = User.objects.create_user('rev', password='x',
                                           reviewer=True)

    def test_n3_gen_patch_in_review_demotes(self):
        from survey.models import GeneralQuestionResponse
        GeneralQuestionResponse.objects.create(
            survey=self.survey, general_question=self.q, value_integer=3)
        group = self.survey.general_group_responses.get()
        package = self.survey.general_package
        type(group).objects.filter(pk=group.pk).update(
            status_id='gen_completed')
        type(package).objects.filter(pk=package.pk).update(
            status_id='gen_sent')
        self.client.force_authenticate(self.ies)
        response = self.client.patch(
            reverse('survey-detail', args=[self.survey.pk]),
            {'question_responses': [
                {'general_question': self.q.pk, 'value_integer': 4}]},
            format='json')
        group.refresh_from_db()
        package.refresh_from_db()
        print(f'\n--- N3 IES PATCH of gen content with the package in '
              f'{package.status_id}: HTTP {response.status_code}; group '
              f'now {group.status_id}')
        for target in ('gen_finished', 'gen_need_changes'):
            errs = validate_transition(self.rev, package, S(target),
                                       'motivo')
            print(f'    rev GeneralPackage:{package.status_id} -> '
                  f'{target}: {errs or "ALLOWED"}')
        self.assertEqual(response.status_code, 200)
        self.assertEqual((package.status_id, group.status_id),
                         ('gen_sent', 'gen_draft'))
