"""Sondas de task-209: las dos hipótesis restantes y las entry_rules en
el servidor.

No entra en la suite (el nombre no casa con `python_files`). Desde la
raíz del monorepo:

    api/venv/bin/pytest -c api/pytest.ini api/.claude/repro_task209.py -q

Las dos primeras clases reproducen ejes atorados: cada test afirma el
estado atorado de HOY (el motor rechaza toda salida legal), así que pasa
mientras el defecto exista y falla el día que se corrija. Cuando se
decida el arreglo, el test que lo cubra va a la suite con la aserción
invertida.
"""
from django.utils import timezone

from answer.models import ObservableResponse
from answer.tests import CpCatalogTestCase, force, status
from example.models import (
    Feature, FeatureGoodPractice, FeatureOption, GoodPractice,
    GoodPracticePackage)
from flow.models import Status
from flow.services import (
    execute_admin_transition, execute_transition, validate_transition)
from flow.tests.base import FlowSecurityTestCase
from ies.models import User
from indicator.models import Axis


class CpTreeMixin:
    """Los tres observables del eje con valor y sus grupos."""

    def observables(self) -> list:
        rows = list(ObservableResponse.objects.filter(
            survey=self.survey_a).order_by('observable__order'))
        for row in rows:
            row.value = True
            row.save()
        return rows

    def set_tree(self, observable, name: str) -> None:
        force(observable, name)
        observable.statuses.update(status_id=name)


class ReadjustMidRoundTests(CpTreeMixin, CpCatalogTestCase):
    """Hipótesis 2: la IES pide «Solicitar reajuste» sobre un grupo
    aprobado mientras ajusta otro observable; `cp_voluntary_readjust`
    sube al eje y le da el turno a la revisión, cuya única salida
    (`cp_need_changes`) exige hijos que la IES ya no puede mover."""

    def test_axis_gets_stuck(self):
        adjusting, approved, third = self.observables()
        force(self.axis_value, 'cp_need_changes')
        self.set_tree(adjusting, 'cp_need_changes')
        self.set_tree(approved, 'cp_approved')
        self.set_tree(third, 'cp_approved')

        group = adjusting.statuses.first()
        execute_transition(self.ies_a, group, status('cp_in_adjustment'))
        adjusting.refresh_from_db()
        self.axis_value.refresh_from_db()
        self.assertEqual(adjusting.status_id, 'cp_in_adjustment')
        self.assertEqual(self.axis_value.status_id, 'cp_in_adjustment')

        readjust = approved.statuses.first()
        execute_transition(self.ies_a, readjust,
                           status('cp_voluntary_readjust'), 'Corregir.')
        self.axis_value.refresh_from_db()
        self.assertEqual(self.axis_value.status_id, 'cp_voluntary_readjust')

        # La única salida del eje la frena el observable en ajuste.
        errors = validate_transition(
            self.reviewer, self.axis_value, status('cp_need_changes'),
            'Atiende.')
        self.assertEqual(len(errors), 1)
        self.assertIn('elemento(s)', errors[0])
        # Ni la IES (raíz del lado de la revisión) ni la revisión (rol
        # ies del observable) mueven al observable que estorba.
        adjusting.refresh_from_db()
        for target in ('cp_adjusted', 'cp_postponed'):
            self.assertTrue(validate_transition(
                self.ies_a, adjusting, status(target)))
        self.assertEqual(Status.objects.get(
            name='cp_in_adjustment').role, 'ies')
        # Solo la válvula de admin lo destraba.
        admin = User.objects.create_user(
            'admin', password='x', is_staff=True)
        for g in adjusting.statuses.exclude(status_id='cp_need_changes'):
            execute_admin_transition(
                admin, g, status('cp_need_changes'), 'Destrabar.')
        execute_admin_transition(
            admin, adjusting, status('cp_need_changes'), 'Destrabar.')
        self.assertEqual(validate_transition(
            self.reviewer, self.axis_value, status('cp_need_changes'),
            'Atiende.'), [])


class PartialApprovedBlocksAxisTests(CpTreeMixin, CpCatalogTestCase):
    """Hipótesis 3: la revisión aprueba la parte entregada de un
    observable (`cp_partial_approved`, rol ies) con el eje en revisión;
    ese observable no es hijo válido de ninguna salida del eje."""

    def test_axis_gets_stuck(self):
        partial, other, third = self.observables()
        force(self.axis_value, 'cp_in_review')
        self.set_tree(partial, 'cp_partial')
        self.set_tree(other, 'cp_completed')
        self.set_tree(third, 'cp_completed')
        partial.statuses.update(status_id='cp_partial_approved')
        execute_transition(
            self.reviewer, partial, status('cp_partial_approved'))
        for row in (other, third):
            row.statuses.update(status_id='cp_approved')
            execute_transition(self.reviewer, row, status('cp_approved'))

        for target, comment in (('cp_approved', None),
                                ('cp_need_changes', 'Atiende.')):
            errors = validate_transition(
                self.reviewer, self.axis_value, status(target), comment)
            self.assertEqual(len(errors), 1, (target, errors))
            self.assertIn('elemento(s)', errors[0])
        partial.refresh_from_db()
        for target in ('cp_completed', 'cp_partial'):
            self.assertTrue(validate_transition(
                self.ies_a, partial, status(target), 'Avance.'))
            self.assertTrue(validate_transition(
                self.reviewer, partial, status(target), 'Avance.'))


class EntryRulesServerTests(FlowSecurityTestCase):
    """El motor exige en el POST las `entry_rules` del destino."""

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.feature = Feature.objects.create(name='Criterio 1', order=1)
        cls.other = Feature.objects.create(
            name='Otra', order=2, is_other=True)
        cls.option = FeatureOption.objects.create(
            feature=cls.feature, name='Alto', value=3)
        cls.axis = Axis.objects.create(name='Eje', color='blue', order=1)

    def practice(self, **fields) -> GoodPractice:
        practice = GoodPractice.objects.create(
            package=self.package_a, name='P', **fields)
        practice.refresh_from_db()
        return practice

    def complete(self, practice) -> None:
        year = timezone.now().year
        GoodPractice.objects.filter(pk=practice.pk).update(
            axis=self.axis, description='d', results='r',
            start_year=year - 1, end_year=year)
        FeatureGoodPractice.objects.filter(
            good_practice=practice).update(has_attribute=True)
        practice.refresh_from_db()

    def test_practice_complete_blocks_and_then_passes(self):
        practice = self.practice()
        target = Status.objects.get(name='bp_completed')
        errors = validate_transition(self.ies_a, practice, target)
        self.assertEqual(errors, [
            'Falta completar: Eje y componente',
            'Falta completar: Descripción',
            'Falta completar: Resultados obtenidos',
            'Falta completar: Periodo de vigencia',
            'Falta completar: Al menos un criterio marcado'])
        self.complete(practice)
        GoodPractice.objects.filter(pk=practice.pk).update(
            start_year=timezone.now().year + 1)
        practice.refresh_from_db()
        self.assertEqual(validate_transition(self.ies_a, practice, target),
                         ['Falta completar: Periodo de vigencia'])
        self.complete(practice)
        self.assertEqual(
            validate_transition(self.ies_a, practice, target), [])

    def test_features_rated_ignores_other(self):
        practice = self.practice(status_id='bp_completed')
        self.complete(practice)
        GoodPracticePackage.objects.filter(pk=self.package_a.pk).update(
            status_id='bp_sent')
        target = Status.objects.get(name='bp_for_ruling')
        self.assertEqual(
            validate_transition(self.reviewer, practice, target),
            ['Falta calificar el criterio: Criterio 1'])
        FeatureGoodPractice.objects.filter(
            good_practice=practice, feature=self.feature).update(
            final_option=self.option)
        self.assertEqual(
            validate_transition(self.reviewer, practice, target), [])

    def test_post_returns_400(self):
        practice = self.practice()
        self.client.force_authenticate(self.ies_a)
        from django.urls import reverse
        url = reverse('flow-transitions',
                      args=['example', 'goodpractice', practice.pk])
        response = self.client.post(url, {'target_status': 'bp_completed'})
        self.assertEqual(response.status_code, 400)
        practice.refresh_from_db()
        self.assertEqual(practice.status_id, 'bp_draft')

