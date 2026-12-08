"""
Regresiones de los callejones sin salida que encontró la auditoría del
seed (2026-12-04) y de las reglas que los cierran: cada prueba recorre
el camino real con el motor y afirma que la salida ya existe o que la
entrada ya se rechaza.

Árbol: un eje con O1 (bloques A, especial y población sin captura) y O2
(un bloque A).
"""
from datetime import timedelta
from io import StringIO

from django.core import mail
from django.core.management import call_command
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase

from answer.final_ruling import revert_final_ruling, start_final_ruling
from answer.flow_rules import AXIS_HAS_RULED, NO_POSTPONED_GROUP
from answer.management.commands.repair_preliminary_groups import (
    REASON as REPAIR_REASON, REASON_POSTPONED)
from answer.models import (
    AResponse, GroupResponse, ObservableResponse, SpecialResponse)
from answer.services import (
    CLOSED_AXIS_MESSAGE, InitValueError,
    set_init_value)
from answer.tests import CpCatalogTestCase, force
from flow.models import FlowEvent, Status
from flow.permissions import user_can_edit_flow_content
from flow.seed import seed_flow
from flow.services import (
    assign_auto_status, execute_transition, validate_transition)
from ies.models import Institution, Period, User
from indicator.models import Axis, Component, Observable
from question.initial_data import InitQuestionTypes
from question.models import (
    AOption, AQuestion, ObservableQuestionType, SpecialQuestion)
from survey.models import AxisValue


def status(name: str) -> Status:
    return Status.objects.get(name=name)


class DeadEndTestCase(APITestCase):

    @classmethod
    def setUpTestData(cls):
        seed_flow()
        InitQuestionTypes()
        cls.yes = AOption.objects.create(text='Sí', value=1)
        cls.no = AOption.objects.create(text='No', value=0)
        axis = Axis.objects.create(name='Eje 1', color='blue', order=1)
        component = Component.objects.create(name='C1', axis=axis)
        cls.ob1 = Observable.objects.create(
            component=component, number='1.1', order=1, name='O1',
            init_question='¿?')
        cls.ob2 = Observable.objects.create(
            component=component, number='1.2', order=2, name='O2',
            init_question='¿?')
        cls.aq1 = AQuestion.objects.create(
            observable=cls.ob1, text='q', order=1)
        cls.aq2 = AQuestion.objects.create(
            observable=cls.ob2, text='q', order=1)
        cls.sq = SpecialQuestion.objects.create(
            observable=cls.ob1, text='Proyectos')
        bridge = ((cls.ob1, ('a_questions', 'special', 'population')),
                  (cls.ob2, ('a_questions',)))
        for observable, types in bridge:
            for type_name in types:
                ObservableQuestionType.objects.create(
                    observable=observable, question_type_id=type_name)
        period = Period.objects.create(
            year=2026, cp_open_at=timezone.now() - timedelta(days=1))
        institution = Institution.objects.create(name='IES', acronym='IES')
        cls.survey = institution.surveys.get(period=period)
        type(cls.survey.general_package).objects.filter(
            pk=cls.survey.general_package.pk).update(status_id='gen_finished')
        cls.ies = User.objects.create_user(
            'ies', password='x', institution=institution)
        cls.reviewer = User.objects.create_user(
            'rev', password='x', reviewer=True)
        cls.admin = User.objects.create_user(
            'adm', password='x', is_staff=True)

    def setUp(self):
        self.axis = AxisValue.objects.get(survey=self.survey)
        self.o1 = ObservableResponse.objects.get(
            axis_value=self.axis, observable=self.ob1)
        self.o2 = ObservableResponse.objects.get(
            axis_value=self.axis, observable=self.ob2)
        self.ga = self.o1.statuses.get(question_type_id='a_questions')
        self.gs = self.o1.statuses.get(question_type_id='special')
        self.g2 = self.o2.statuses.get(question_type_id='a_questions')

    def fresh(self):
        for obj in (self.axis, self.o1, self.o2, self.ga, self.gs, self.g2):
            obj.refresh_from_db()

    def go(self, user, obj, target, comment='motivo'):
        obj.refresh_from_db()
        execute_transition(user, obj, status(target), comment)
        self.fresh()

    def errors(self, user, obj, target):
        obj.refresh_from_db()
        return validate_transition(user, obj, status(target), 'motivo')

    def fill(self, special=True):
        AResponse.objects.update_or_create(
            group_response=self.ga, question=self.aq1,
            defaults={'selected_option': self.yes})
        assign_auto_status(self.ies, GroupResponse.objects.get(pk=self.ga.pk))
        if special:
            SpecialResponse.objects.update_or_create(
                group_response=self.gs, question=self.sq,
                defaults={'total': 5, 'complying': 3})
        assign_auto_status(self.ies, GroupResponse.objects.get(pk=self.gs.pk))
        self.fresh()

    def send_complete(self):
        set_init_value(self.ies, self.o1, 'yes')
        set_init_value(self.ies, self.o2, 'no')
        self.fill()
        self.go(self.ies, self.ga, 'cp_completed')
        self.go(self.ies, self.gs, 'cp_completed')
        self.go(self.ies, self.o1, 'cp_completed')
        self.go(self.ies, self.axis, 'cp_sent')

    def close_approved(self):
        self.send_complete()
        self.go(self.reviewer, self.axis, 'cp_in_review')
        for obj in (self.ga, self.gs, self.o1, self.axis):
            self.go(self.reviewer, obj, 'cp_approved')


class AuditDeadEndTests(DeadEndTestCase):
    """Las cuatro clases de trampa de la auditoría (C1-C4)."""

    def test_readjust_returns_bottom_up_and_closes(self):
        """C2: el eje ya no baja a «Requiere ajustes» con un hijo en
        reajuste; de abajo hacia arriba sí, y la ronda se cierra."""
        self.close_approved()
        self.go(self.ies, self.ga, 'cp_voluntary_readjust', 'Corregir.')
        self.assertTrue(self.errors(
            self.reviewer, self.axis, 'cp_need_changes'))
        for obj in (self.ga, self.o1, self.axis):
            self.go(self.reviewer, obj, 'cp_need_changes', 'Atiende.')
        self.go(self.ies, self.ga, 'cp_in_adjustment')
        self.go(self.ies, self.ga, 'cp_adjusted')
        self.go(self.ies, self.o1, 'cp_adjusted')
        self.go(self.ies, self.axis, 'cp_resent')
        self.assertEqual(self.axis.status_id, 'cp_resent')

    def test_adjusted_with_postponed_group_moves_on(self):
        """C4: un bloque ajustado y otro pospuesto en el mismo observable
        ya no lo atoran; el pospuesto se retoma (es editable)."""
        set_init_value(self.ies, self.o1, 'yes')
        set_init_value(self.ies, self.o2, 'no')
        self.fill(special=False)
        self.go(self.ies, self.gs, 'cp_postponed')
        self.go(self.ies, self.ga, 'cp_completed')
        self.go(self.ies, self.o1, 'cp_postponed')
        self.go(self.ies, self.axis, 'cp_sent')
        self.go(self.reviewer, self.axis, 'cp_in_review')
        self.go(self.reviewer, self.ga, 'cp_need_changes', 'Corrige.')
        self.go(self.reviewer, self.axis, 'cp_need_changes', 'Corrige.')
        self.go(self.ies, self.ga, 'cp_in_adjustment')
        self.go(self.ies, self.ga, 'cp_adjusted')
        self.assertTrue(user_can_edit_flow_content(self.ies, self.gs))
        self.go(self.ies, self.o1, 'cp_adjusted')
        self.go(self.ies, self.axis, 'cp_resent')
        self.assertEqual(self.o1.status_id, 'cp_adjusted')

    def test_nothing_returns_after_a_ruled_close(self):
        """C3: con algo resuelto por dictamen, la revisión ya no devuelve
        el reajuste a la IES; mantiene el cierre."""
        self.send_complete()
        start_final_ruling(self.reviewer, self.axis, 'Cerramos.')
        self.fresh()
        AResponse.objects.filter(group_response=self.ga).update(
            final_option=self.no)
        self.go(self.reviewer, self.ga, 'cp_ruled', 'Valor final: No.')
        self.go(self.reviewer, self.gs, 'cp_approved')
        self.go(self.reviewer, self.o1, 'cp_ruled', 'Dictamen.')
        self.go(self.reviewer, self.axis, 'cp_ruled', 'Dictamen.')
        self.go(self.ies, self.gs, 'cp_voluntary_readjust', 'Corregir.')
        self.assertEqual(
            self.errors(self.reviewer, self.gs, 'cp_need_changes'),
            [AXIS_HAS_RULED])
        self.go(self.reviewer, self.gs, 'cp_approved')
        self.go(self.reviewer, self.o1, 'cp_ruled', 'Se mantiene.')
        self.go(self.reviewer, self.axis, 'cp_ruled', 'Se mantiene.')
        self.assertEqual(self.axis.status_id, 'cp_ruled')

    def test_no_measure_is_final_on_a_closed_axis(self):
        """C1: con el eje cerrado, salir del «No» ya no abre un observable
        que nadie puede volver a cerrar."""
        self.close_approved()
        with self.assertRaises(InitValueError) as ctx:
            set_init_value(self.ies, self.o2, 'yes')
        self.assertEqual(ctx.exception.args[0], [CLOSED_AXIS_MESSAGE])
        self.o2.refresh_from_db()
        self.assertEqual(self.o2.status_id, 'cp_not_present')


class SaveStatusTests(DeadEndTestCase):
    """Lo que el guardado de la IES hace con el status (`on_save`)."""

    def group_url(self, group) -> str:
        return reverse('group_response-detail', args=[group.pk])

    def patch_a(self, option):
        self.client.force_authenticate(self.ies)
        payload = {'a_responses': [
            {'question': self.aq1.pk, 'selected_option': option.pk}]}
        response = self.client.patch(
            self.group_url(self.ga), payload, format='json')
        self.assertEqual(response.status_code, 200, response.content)
        self.fresh()
        return response.json()

    def test_init_answer_changes_only_while_the_axis_is_open(self):
        """Point 4: con el eje abierto del lado de la IES la respuesta
        inicial cambia; cerrado, ya no."""
        set_init_value(self.ies, self.o2, 'no')
        set_init_value(self.ies, self.o2, 'yes')
        self.fresh()
        self.assertEqual(self.o2.status_id, 'cp_filling')
        set_init_value(self.ies, self.o2, 'no')
        self.close_approved()
        with self.assertRaises(InitValueError):
            set_init_value(self.ies, self.o2, 'yes')

    def test_first_save_in_need_changes_starts_the_adjustment(self):
        """Point 6: el primer guardado de un bloque devuelto lo pasa a
        «En ajustes», y con él al observable y al eje."""
        self.send_complete()
        self.go(self.reviewer, self.axis, 'cp_in_review')
        self.go(self.reviewer, self.ga, 'cp_need_changes', 'Corrige.')
        self.go(self.reviewer, self.gs, 'cp_approved')
        self.go(self.reviewer, self.o1, 'cp_need_changes', 'Corrige.')
        self.go(self.reviewer, self.axis, 'cp_need_changes', 'Corrige.')
        data = self.patch_a(self.no)
        self.assertEqual(data['status'], 'cp_in_adjustment')
        self.assertEqual(data['observable_status'], 'cp_in_adjustment')
        self.assertEqual(data['axis_status'], 'cp_in_adjustment')

    def test_editing_a_completed_group_reopens_its_capture(self):
        """Point 7: un bloque completado que la IES modifica vuelve a «En
        llenado», y su observable completado también; el eje no cambia
        de ronda."""
        set_init_value(self.ies, self.o1, 'yes')
        self.fill()
        self.go(self.ies, self.ga, 'cp_completed')
        self.go(self.ies, self.gs, 'cp_completed')
        self.go(self.ies, self.o1, 'cp_completed')
        data = self.patch_a(self.no)
        self.assertEqual(data['status'], 'cp_filling')
        self.assertEqual(data['observable_status'], 'cp_filling')
        self.assertEqual(data['axis_status'], 'cp_filling')
        self.assertEqual(self.gs.status_id, 'cp_completed')


class PreliminaryHelpers:
    """Pasos compartidos: guardar un bloque A por la API como la IES, la
    revisión preliminar de O1 y una fase revertida con dictamen suelto."""

    def patch_a(self, group, question, option) -> dict:
        self.client.force_authenticate(self.ies)
        url = reverse('group_response-detail', args=[group.pk])
        response = self.client.patch(url, {'a_responses': [
            {'question': question.pk, 'selected_option': option.pk}]},
            format='json')
        self.client.force_authenticate(None)
        self.assertEqual(response.status_code, 200, response.content)
        self.fresh()
        return response.json()

    def preliminary_o1(self):
        """O1 pide revisión preliminar con el bloque A completado y el
        especial pospuesto; O2 «No»."""
        set_init_value(self.ies, self.o1, 'yes')
        set_init_value(self.ies, self.o2, 'no')
        self.fill(special=False)
        self.go(self.ies, self.ga, 'cp_completed')
        self.go(self.ies, self.gs, 'cp_postponed')
        self.go(self.ies, self.o1, 'cp_partial', 'Lo demás después.')

    def revert_with_a_stray_ruling(self, group):
        start_final_ruling(self.reviewer, self.axis, 'Probamos.')
        AResponse.objects.filter(group_response=group).update(
            final_option=self.no)
        revert_final_ruling(self.admin, self.axis, 'Fue un error.')
        self.fresh()


class AuditRun2Tests(PreliminaryHelpers, DeadEndTestCase):
    """Segunda corrida de la auditoría (2026-12-05), con las
    reproducciones del motor real de `api/.claude/seed-audit/test_repro2.py`:
    la revisión preliminar solo del observable y el dictamen suelto que
    deja una reversión."""

    def test_preliminary_is_only_for_the_observable(self):
        """N1: un bloque ya no entra a la revisión preliminar, y editar
        un bloque de un observable que la pidió cancela la solicitud, así
        que el eje no viaja con un bloque en captura."""
        self.preliminary_o1()
        self.assertTrue(self.errors(self.ies, self.ga, 'cp_partial'))
        self.patch_a(self.ga, self.aq1, self.no)
        self.assertEqual((self.o1.status_id, self.ga.status_id),
                         ('cp_filling', 'cp_filling'))
        self.assertTrue(self.errors(self.ies, self.axis, 'cp_sent'))

    def test_preliminary_review_has_its_exits(self):
        """N1, del lado de la revisión: con el eje enviado, aprueba lo
        entregado (lo pospuesto sigue pendiente) y devuelve el eje."""
        self.preliminary_o1()
        self.go(self.ies, self.axis, 'cp_sent')
        self.go(self.reviewer, self.axis, 'cp_in_review')
        self.go(self.reviewer, self.ga, 'cp_approved')
        self.go(self.reviewer, self.o1, 'cp_partial_approved')
        self.assertEqual(
            self.errors(self.reviewer, self.axis, 'cp_need_changes'), [])

    def test_stray_ruling_does_not_block_the_return(self):
        """N2a: el dictamen que conserva una reversión no resolvió nada;
        con el eje enviado otra vez, la revisión devuelve a la IES."""
        set_init_value(self.ies, self.o1, 'no')
        set_init_value(self.ies, self.o2, 'yes')
        self.patch_a(self.g2, self.aq2, self.yes)
        self.revert_with_a_stray_ruling(self.g2)
        self.go(self.ies, self.g2, 'cp_completed')
        self.go(self.ies, self.o2, 'cp_completed')
        self.go(self.ies, self.axis, 'cp_sent')
        self.go(self.reviewer, self.axis, 'cp_in_review')
        for obj in (self.g2, self.o2, self.axis):
            self.assertEqual(
                self.errors(self.reviewer, obj, 'cp_need_changes'), [])
            self.go(self.reviewer, obj, 'cp_need_changes', 'Corrige.')

    def test_stray_ruling_does_not_block_a_readjust(self):
        """N2b: un reajuste que la revisión devolvía, interrumpido por una
        dictaminación revertida, se sigue devolviendo."""
        set_init_value(self.ies, self.o1, 'no')
        set_init_value(self.ies, self.o2, 'yes')
        self.patch_a(self.g2, self.aq2, self.yes)
        self.go(self.ies, self.g2, 'cp_completed')
        self.go(self.ies, self.o2, 'cp_completed')
        self.go(self.ies, self.axis, 'cp_sent')
        self.go(self.reviewer, self.axis, 'cp_in_review')
        for obj in (self.g2, self.o2, self.axis):
            self.go(self.reviewer, obj, 'cp_approved')
        self.go(self.ies, self.g2, 'cp_voluntary_readjust', 'Corregir.')
        self.go(self.reviewer, self.g2, 'cp_need_changes', 'Corrige.')
        self.revert_with_a_stray_ruling(self.g2)
        self.assertEqual(self.o2.status_id, 'cp_voluntary_readjust')
        self.go(self.reviewer, self.o2, 'cp_need_changes', 'Corrige.')
        self.go(self.reviewer, self.axis, 'cp_need_changes', 'Corrige.')
        self.assertEqual(self.axis.status_id, 'cp_need_changes')

    def test_ruled_group_shows_its_rulings_after_a_readjust(self):
        """Punto 4: lo formalizado sigue visible para la IES fuera de la
        fase (el grupo llegó a «Resuelto por dictamen»)."""
        set_init_value(self.ies, self.o1, 'no')
        set_init_value(self.ies, self.o2, 'yes')
        self.patch_a(self.g2, self.aq2, self.yes)
        start_final_ruling(self.reviewer, self.axis, 'Cerramos.')
        AResponse.objects.filter(group_response=self.g2).update(
            final_option=self.no)
        self.go(self.reviewer, self.g2, 'cp_ruled', 'Valor final.')
        self.go(self.reviewer, self.o2, 'cp_ruled', 'Dictamen.')
        self.go(self.reviewer, self.axis, 'cp_ruled', 'Dictamen.')
        self.go(self.ies, self.g2, 'cp_voluntary_readjust', 'Corregir.')
        self.client.force_authenticate(self.ies)
        data = self.client.get(
            reverse('group_response-detail', args=[self.g2.pk])).json()
        self.assertEqual(data['a_responses'][0]['final_option'],
                         self.no.pk)
        self.assertTrue(data['ruling']['has_rulings'])


class NoDoorAndPreliminaryTests(PreliminaryHelpers, DeadEndTestCase):
    """Reglas del 2026-12-07: el «No» pasa con el eje abierto y en turno
    de la IES aunque haya revisión hecha o pedida; la revisión preliminar
    exige un bloque pospuesto y se puede aprobar directo; nada vuelve a
    la IES mientras el eje conserve un dictamen vigente."""

    def test_no_passes_while_the_preliminary_review_waits(self):
        self.preliminary_o1()
        self.assertEqual(self.axis.status_id, 'cp_filling')
        set_init_value(self.ies, self.o1, 'no')
        self.fresh()
        self.assertEqual(self.o1.status_id, 'cp_not_present')

    def test_no_still_refused_with_the_axis_closed(self):
        self.send_complete()
        self.go(self.reviewer, self.axis, 'cp_in_review')
        for obj in (self.ga, self.gs, self.o1, self.axis):
            self.go(self.reviewer, obj, 'cp_approved')
        with self.assertRaises(InitValueError) as ctx:
            set_init_value(self.ies, self.o1, 'no')
        self.assertEqual(ctx.exception.args[0], [CLOSED_AXIS_MESSAGE])
        self.o1.refresh_from_db()
        self.assertEqual(self.o1.status_id, 'cp_approved')

    def test_preliminary_request_needs_a_postponed_block(self):
        set_init_value(self.ies, self.o1, 'yes')
        set_init_value(self.ies, self.o2, 'no')
        self.fill()
        self.go(self.ies, self.ga, 'cp_completed')
        self.go(self.ies, self.gs, 'cp_completed')
        self.assertEqual(self.errors(self.ies, self.o1, 'cp_partial'),
                         [NO_POSTPONED_GROUP])

    def test_preliminary_request_with_a_postponed_block_passes(self):
        self.preliminary_o1()
        self.assertEqual(self.o1.status_id, 'cp_partial')

    def test_preliminary_rule_off_the_observable_answers_400(self):
        """La regla no aplica fuera del observable: pedir «En revisión
        preliminar» sobre el eje o un bloque da el rechazo por modelo,
        no un error del servidor (lo encontró la auditoría, corrida 4)."""
        set_init_value(self.ies, self.o1, 'yes')
        self.fill()
        self.client.force_authenticate(self.ies)
        for model, obj in (('axisvalue', self.axis),
                           ('groupresponse', self.ga)):
            app = 'survey' if model == 'axisvalue' else 'answer'
            url = reverse('flow-transitions', args=[app, model, obj.pk])
            response = self.client.post(url, {'target_status': 'cp_partial'})
            self.assertEqual(response.status_code, 400, response.content)

    def test_preliminary_review_approves_directly(self):
        """Lo pospuesto se completó después de pedir la revisión
        preliminar: la revisión aprueba el observable sin pasar por
        «Preliminar aprobado» en cuanto la regla de hijos lo permite."""
        set_init_value(self.ies, self.o1, 'yes')
        set_init_value(self.ies, self.o2, 'no')
        self.fill()
        self.go(self.ies, self.gs, 'cp_postponed')
        self.go(self.ies, self.ga, 'cp_completed')
        self.go(self.ies, self.o1, 'cp_partial', 'Lo demás después.')
        self.go(self.ies, self.gs, 'cp_completed')
        self.go(self.ies, self.axis, 'cp_sent')
        self.go(self.reviewer, self.axis, 'cp_in_review')
        self.go(self.reviewer, self.ga, 'cp_approved')
        self.assertTrue(self.errors(self.reviewer, self.o1, 'cp_approved'))
        self.go(self.reviewer, self.gs, 'cp_approved')
        self.go(self.reviewer, self.o1, 'cp_approved')
        self.assertEqual(self.o1.status_id, 'cp_approved')

    def test_ruling_in_force_locks_the_return_until_approved(self):
        """adr-0035 con el dictamen vigente: el reajuste del único bloque
        resuelto por dictamen lo saca de «Resuelto por dictamen» con el
        dictamen intacto, y nada vuelve a la IES; la revisión conserva
        sus dos salidas. Cuando aprueba lo declarado (el dictamen se
        borra) ya no queda dictamen vigente en el eje, y el eje se
        devuelve como cualquier eje aprobado."""
        self.send_complete()
        start_final_ruling(self.reviewer, self.axis, 'Cerramos.')
        self.fresh()
        AResponse.objects.filter(group_response=self.ga).update(
            final_option=self.no)
        self.go(self.reviewer, self.ga, 'cp_ruled', 'Valor final: No.')
        self.go(self.reviewer, self.gs, 'cp_approved')
        self.go(self.reviewer, self.o1, 'cp_ruled', 'Dictamen.')
        self.go(self.reviewer, self.axis, 'cp_ruled', 'Dictamen.')
        self.go(self.ies, self.ga, 'cp_voluntary_readjust', 'Corregir.')
        self.assertEqual(self.axis.status_id, 'cp_voluntary_readjust')
        self.assertEqual(
            self.errors(self.reviewer, self.ga, 'cp_need_changes'),
            [AXIS_HAS_RULED])
        for obj in (self.o1, self.axis):
            self.assertIn(AXIS_HAS_RULED, self.errors(
                self.reviewer, obj, 'cp_need_changes'))
        self.assertEqual(self.errors(self.reviewer, self.ga, 'cp_ruled'), [])
        self.assertEqual(
            self.errors(self.reviewer, self.ga, 'cp_approved'), [])

        self.go(self.reviewer, self.ga, 'cp_approved')
        for obj in (self.o1, self.axis):
            self.assertEqual(
                self.errors(self.reviewer, obj, 'cp_need_changes'), [])
            self.go(self.reviewer, obj, 'cp_need_changes', 'Retómalo.')
        self.go(self.ies, self.ga, 'cp_in_adjustment')
        self.assertEqual(self.ga.status_id, 'cp_in_adjustment')


class RepairPreliminaryGroupsTests(CpCatalogTestCase):
    """`repair_preliminary_groups`: los bloques que quedaron en revisión
    preliminar vuelven a «En llenado» con el eje del lado de la IES y sin
    cerrar, pasan a «Pospuesta» con el eje en turno de la revisión y el
    observable en uno de la IES, y los demás se listan y no se tocan."""

    def setUp(self):
        super().setUp()
        self.admin = User.objects.create_user(
            'adm', password='x', is_staff=True)
        # Eje de la IES, abierto: se mueve.
        force(self.axis_value, 'cp_filling')
        force(self.group_a, 'cp_partial')
        # Eje y observable en turno de la revisión: se lista.
        other = ObservableResponse.objects.get(
            survey=self.survey_b, observable=self.obs_std)
        force(other.axis_value, 'cp_in_review')
        force(other, 'cp_partial')
        self.reviewer_side = other.statuses.get(
            question_type_id='a_questions')
        force(self.reviewer_side, 'cp_partial_approved')
        # Eje en turno de la revisión, observable pospuesto: se pospone.
        self.postponed_obs = ObservableResponse.objects.get(
            survey=self.survey_b, observable=self.obs_plan)
        force(self.postponed_obs, 'cp_postponed')
        self.postpone_side = self.postponed_obs.statuses.get(
            question_type_id='plans')
        force(self.postpone_side, 'cp_partial')
        # Eje cerrado: se lista.
        inst_c = Institution.objects.create(name='IES C', acronym='IESC')
        closed = ObservableResponse.objects.get(
            survey__institution=inst_c, observable=self.obs_std)
        force(closed.axis_value, 'cp_approved')
        self.closed_side = closed.statuses.get(
            question_type_id='a_questions')
        force(self.closed_side, 'cp_partial')

    def run_repair(self, *args) -> str:
        out = StringIO()
        with self.captureOnCommitCallbacks(execute=True):
            call_command('repair_preliminary_groups', *args, stdout=out)
        return out.getvalue()

    def test_dry_run_writes_nothing(self):
        events = FlowEvent.objects.count()
        self.run_repair()
        self.assertEqual(FlowEvent.objects.count(), events)
        for group, name in ((self.group_a, 'cp_partial'),
                            (self.reviewer_side, 'cp_partial_approved'),
                            (self.postpone_side, 'cp_partial'),
                            (self.closed_side, 'cp_partial')):
            group.refresh_from_db()
            self.assertEqual(group.status_id, name)

    def test_apply_moves_ies_side_and_lists_the_rest(self):
        output = self.run_repair('--apply', '--user', str(self.admin.pk))
        self.group_a.refresh_from_db()
        self.assertEqual(self.group_a.status_id, 'cp_filling')
        event = FlowEvent.objects.get(
            content_type__model='groupresponse', object_id=self.group_a.pk)
        self.assertEqual(
            (event.from_status_id, event.to_status_id, event.kind,
             event.user), ('cp_partial', 'cp_filling', 'domain', self.admin))
        self.assertEqual(event.comment, REPAIR_REASON)
        self.postpone_side.refresh_from_db()
        self.assertEqual(self.postpone_side.status_id, 'cp_postponed')
        event = FlowEvent.objects.get(
            content_type__model='groupresponse',
            object_id=self.postpone_side.pk)
        self.assertEqual(
            (event.from_status_id, event.to_status_id, event.kind,
             event.comment),
            ('cp_partial', 'cp_postponed', 'domain', REASON_POSTPONED))
        # Ni el observable ni el eje se mueven.
        self.postponed_obs.refresh_from_db()
        self.assertEqual(self.postponed_obs.status_id, 'cp_postponed')
        self.assertEqual(self.postponed_obs.axis_value.status_id,
                         'cp_in_review')
        self.assertIn('Bloques que pasan a «Pospuesta»: 1', output)
        self.assertEqual(mail.outbox, [])
        for group, name in ((self.reviewer_side, 'cp_partial_approved'),
                            (self.closed_side, 'cp_partial')):
            group.refresh_from_db()
            self.assertEqual(group.status_id, name)
            self.assertFalse(FlowEvent.objects.filter(
                content_type__model='groupresponse',
                object_id=group.pk).exists())
            self.assertIn(f'grupo id={group.pk}', output)
        self.assertIn('NO SE TOCA (revisión)', output)
        self.assertIn('NO SE TOCA (eje cerrado)', output)
