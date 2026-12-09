"""Respuestas a preguntas generales: dónde aterriza el valor.

Cubre las tres piezas que quedaron atadas a `GeneralQuestionResponse`
cuando los valores escalares salieron de las columnas del Survey:
la compuerta de contenido, el upsert del serializer y la
precarga de la forma de gobierno.
"""
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient

from api.views.survey.serializers import SurveySerializer
from flow.models import Status
from flow.seed import seed_flow
from flow.services import validate_transition
from ies.models import Institution, Period, User
from indicator.models import GeneralGroup
from question.models import GeneralQuestion
from survey.general_validation import (
    _answered_value, group_completion_issues)
from survey.models import GeneralQuestionResponse


class GeneralQuestionTestCase(TestCase):
    """Base: catálogo mínimo de preguntas generales y una IES.

    Los grupos y preguntas se construyen a mano en vez de correr
    `load_questionnaire`: lo que se prueba es el comportamiento por
    `addl_config` y `q_type`, no la redacción sembrada.
    """

    @classmethod
    def setUpTestData(cls):
        seed_flow()
        cls.period = Period.objects.create(year=2025)

        cls.group_structures = GeneralGroup.objects.create(
            name='estructuras', public_name='Estructuras')
        cls.group_plans = GeneralGroup.objects.create(
            name='planes_estudio', public_name='Planes de estudio')
        cls.group_government = GeneralGroup.objects.create(
            name='forma_gobierno', public_name='Forma de gobierno')

        cls.q_instances = GeneralQuestion.objects.create(
            general_group=cls.group_structures, name='academic_instances',
            text='Instancias académicas', order=1)
        cls.q_plans = GeneralQuestion.objects.create(
            general_group=cls.group_plans, name='media_plans',
            text='Planes de nivel medio superior', order=1,
            addl_config={'allow_no_apply': True})
        cls.q_centralized = GeneralQuestion.objects.create(
            general_group=cls.group_government, name='is_centralized',
            text='Forma de gobierno', q_type='boolean', order=1)

        # Institution.save aprovisiona el survey y sus grupos de
        # respuesta sobre los periodos y grupos que ya existen.
        cls.institution = Institution.objects.create(
            name='IES de prueba', acronym='IESP')
        cls.survey = cls.institution.surveys.get(period=cls.period)
        cls.responses = {
            response.general_group_id: response
            for response in cls.survey.general_group_responses.all()}


class GeneralValidationTests(GeneralQuestionTestCase):
    """Compuerta de contenido leyendo la fila de respuesta."""

    def test_missing_row_blocks(self):
        issues = group_completion_issues(
            self.responses['estructuras'])
        self.assertEqual(
            issues, ['Falta la respuesta: Instancias académicas'])

    def test_null_value_blocks(self):
        GeneralQuestionResponse.objects.create(
            survey=self.survey, general_question=self.q_instances)
        self.assertEqual(len(group_completion_issues(
            self.responses['estructuras'])), 1)

    def test_zero_is_an_answer(self):
        GeneralQuestionResponse.objects.create(
            survey=self.survey, general_question=self.q_instances,
            value_integer=0)
        self.assertEqual(
            group_completion_issues(self.responses['estructuras']), [])

    def test_empty_string_counts_as_empty(self):
        # La columna es entera: el `''` solo existe en memoria, así que
        # la lectura se prueba directa sobre el helper. Es la mitad
        # backend del acuerdo `'' == None` (la otra vive en el
        # serializer, que lo normaliza al entrar).
        response = GeneralQuestionResponse(
            survey=self.survey, general_question=self.q_instances)
        response.value_integer = ''
        self.assertIsNone(_answered_value(self.q_instances, response))

    def test_false_is_an_answer(self):
        GeneralQuestionResponse.objects.create(
            survey=self.survey, general_question=self.q_centralized,
            value_boolean=False)
        self.assertEqual(
            group_completion_issues(self.responses['forma_gobierno']), [])

    def test_no_apply_exempts_when_allowed(self):
        GeneralQuestionResponse.objects.create(
            survey=self.survey, general_question=self.q_plans,
            no_apply=True)
        self.assertEqual(
            group_completion_issues(self.responses['planes_estudio']), [])

    def test_no_apply_blocks_without_the_flag(self):
        GeneralQuestionResponse.objects.create(
            survey=self.survey, general_question=self.q_centralized,
            no_apply=True)
        self.assertEqual(
            group_completion_issues(self.responses['forma_gobierno']),
            ['Falta la respuesta: Forma de gobierno'])


class GeneralReviewTurnTests(GeneralQuestionTestCase):
    """La revisión no transiciona un grupo mientras el paquete de
    generales siga en turno de la IES (`flow.permissions.root_turn_errors`)."""

    def test_reviewer_waits_for_the_package_to_be_sent(self):
        reviewer = User.objects.create_user(
            'rev', password='x', reviewer=True)
        approved = Status.objects.get(name='gen_approved')
        group = self.responses['estructuras']
        type(group).objects.filter(pk=group.pk).update(
            status_id='gen_completed')
        package = self.survey.general_package
        type(package).objects.filter(pk=package.pk).update(
            status_id='gen_draft')
        group.refresh_from_db()
        errors = validate_transition(reviewer, group, approved)
        self.assertEqual(errors, [package.root_not_sent_message])
        type(package).objects.filter(pk=package.pk).update(
            status_id='gen_sent')
        group.refresh_from_db()
        self.assertEqual(validate_transition(reviewer, group, approved), [])

    def test_ies_waits_while_the_package_is_in_review(self):
        """La raíz gobierna el turno también hacia la IES: un grupo devuelto con
        ajustes tiene rol ies, pero la IES no lo mueve mientras el paquete siga
        en turno de la revisión."""
        ies = User.objects.create_user(
            'ies', password='x', institution=self.institution)
        adjusted = Status.objects.get(name='gen_adjusted')
        GeneralQuestionResponse.objects.create(
            survey=self.survey, general_question=self.q_instances,
            value_integer=3)
        group = self.responses['estructuras']
        type(group).objects.filter(pk=group.pk).update(
            status_id='gen_need_changes')
        package = self.survey.general_package
        type(package).objects.filter(pk=package.pk).update(
            status_id='gen_sent')
        group.refresh_from_db()
        errors = validate_transition(ies, group, adjusted)
        self.assertTrue(errors)
        self.assertEqual(errors, [package.root_in_review_message])
        type(package).objects.filter(pk=package.pk).update(
            status_id='gen_need_changes')
        group.refresh_from_db()
        self.assertEqual(validate_transition(ies, group, adjusted), [])


class GeneralQuestionResponseSyncTests(GeneralQuestionTestCase):
    """Upsert de las respuestas anidadas en el Survey."""

    def _save(self, rows: list) -> None:
        serializer = SurveySerializer(
            self.survey, data={'question_responses': rows}, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()

    def _row(self, question) -> GeneralQuestionResponse:
        return GeneralQuestionResponse.objects.get(
            survey=self.survey, general_question=question)

    def test_value_lands_in_its_typed_column(self):
        self._save([
            {'general_question': self.q_instances.pk, 'value_integer': 12},
            {'general_question': self.q_centralized.pk,
             'value_boolean': True},
        ])
        self.assertEqual(self._row(self.q_instances).value_integer, 12)
        self.assertIs(self._row(self.q_centralized).value_boolean, True)

    def test_empty_string_becomes_null(self):
        self._save([
            {'general_question': self.q_instances.pk, 'value_integer': ''}])
        self.assertIsNone(self._row(self.q_instances).value_integer)

    def test_no_apply_clears_both_values(self):
        self._save([
            {'general_question': self.q_plans.pk, 'value_integer': 7}])
        self._save([
            {'general_question': self.q_plans.pk, 'no_apply': True,
             'value_integer': 7}])
        row = self._row(self.q_plans)
        self.assertTrue(row.no_apply)
        self.assertIsNone(row.value_integer)
        self.assertIsNone(row.value_boolean)

    def test_second_write_updates_the_same_row(self):
        self._save([
            {'general_question': self.q_instances.pk, 'value_integer': 3}])
        self._save([
            {'general_question': self.q_instances.pk, 'value_integer': 5}])
        rows = GeneralQuestionResponse.objects.filter(
            survey=self.survey, general_question=self.q_instances)
        self.assertEqual(rows.count(), 1)
        self.assertEqual(rows.first().value_integer, 5)


class NoCentralizedPreloadTests(GeneralQuestionTestCase):
    """La forma de gobierno la contesta siempre la IES: el valor del
    catálogo de instituciones nunca llega a su respuesta."""

    def test_institution_value_is_not_written(self):
        institution = Institution.objects.create(
            name='IES centralizada', acronym='IESC', is_centralized=True)
        institution.save()
        self.assertFalse(GeneralQuestionResponse.objects.filter(
            survey__institution=institution).exists())


class GeneralContentTurnLockTests(GeneralQuestionTestCase):
    """El PATCH del Survey que escribe la información base sigue el turno
    del paquete, como cp: con el envío del lado de la revisión, 403
    `not_editable` sin cambios ni status movido (antes el guardado
    devolvía a «Borrador» un grupo completado bajo «Enviado a revisión»);
    un grupo ya aprobado no se modifica ni con el paquete devuelto; la
    administración no pasa por el candado."""

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.ies = User.objects.create_user(
            'ies', password='x', institution=cls.institution)
        cls.admin = User.objects.create_user(
            'adm', password='x', is_superuser=True, is_staff=True)

    def setUp(self):
        self.client = APIClient()
        GeneralQuestionResponse.objects.create(
            survey=self.survey, general_question=self.q_instances,
            value_integer=3)
        self.group = self.responses[self.group_structures.pk]

    def set_statuses(self, package: str, group: str) -> None:
        package_model = type(self.survey.general_package)
        package_model.objects.filter(
            pk=self.survey.general_package.pk).update(status_id=package)
        type(self.group).objects.filter(pk=self.group.pk).update(
            status_id=group)

    def patch(self, user, value: int):
        self.client.force_authenticate(user)
        return self.client.patch(
            reverse('survey-detail', args=[self.survey.pk]),
            {'question_responses': [{
                'general_question': self.q_instances.pk,
                'value_integer': value}]}, format='json')

    def value(self) -> int:
        return GeneralQuestionResponse.objects.get(
            survey=self.survey,
            general_question=self.q_instances).value_integer

    def test_ies_cannot_write_with_the_package_in_review(self):
        self.set_statuses('gen_sent', 'gen_completed')
        response = self.patch(self.ies, 4)
        self.assertEqual(response.status_code, 403, response.content)
        self.assertEqual(response.json()['code'], 'not_editable')
        self.group.refresh_from_db()
        self.assertEqual(
            (self.value(), self.group.status_id), (3, 'gen_completed'))

    def test_approved_group_stays_closed_in_a_return(self):
        self.set_statuses('gen_need_changes', 'gen_approved')
        response = self.patch(self.ies, 4)
        self.assertEqual(response.status_code, 403, response.content)
        self.assertEqual(self.value(), 3)

    def test_ies_writes_on_its_turn(self):
        self.set_statuses('gen_need_changes', 'gen_need_changes')
        response = self.patch(self.ies, 4)
        self.assertEqual(response.status_code, 200, response.content)
        self.group.refresh_from_db()
        self.assertEqual(
            (self.value(), self.group.status_id), (4, 'gen_need_changes'))

    def test_admin_path_is_untouched(self):
        self.set_statuses('gen_sent', 'gen_completed')
        response = self.patch(self.admin, 4)
        self.assertEqual(response.status_code, 200, response.content)
        self.assertEqual(self.value(), 4)
