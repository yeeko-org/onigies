"""
Regresiones de los callejones sin salida que encontró la auditoría del
seed (2026-12-04) y de las reglas que los cierran: cada prueba recorre
el camino real con el motor y afirma que la salida ya existe o que la
entrada ya se rechaza.

Árbol: un eje con O1 (bloques A, especial y población sin captura) y O2
(un bloque A).
"""
from datetime import timedelta

from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase

from answer.final_ruling import revert_final_ruling, start_final_ruling
from answer.flow_rules import AXIS_HAS_RULED
from answer.models import (
    AResponse, GroupResponse, ObservableResponse, SpecialResponse)
from answer.services import (
    CLOSED_AXIS_MESSAGE, OBSERVABLE_REVIEWED_MESSAGE,
    PRELIMINARY_PENDING_MESSAGE, InitValueError, set_init_value)
from flow.models import Status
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


class AuditRun2Tests(DeadEndTestCase):
    """Segunda corrida de la auditoría (2026-12-05), con las
    reproducciones del motor real de `api/.claude/seed-audit/test_repro2.py`:
    la revisión preliminar solo del observable, el dictamen suelto que
    deja una reversión y el «No» con el observable ya revisado."""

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

    def revert_with_a_stray_ruling(self, group):
        start_final_ruling(self.reviewer, self.axis, 'Probamos.')
        AResponse.objects.filter(group_response=group).update(
            final_option=self.no)
        revert_final_ruling(self.admin, self.axis, 'Fue un error.')
        self.fresh()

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

    def test_no_refused_by_the_observable_own_review(self):
        """Residual del «No»: el observable ya revisado («Preliminar
        aprobado») con su bloque marcado otra vez «Completado» —el estado
        que dejaron los bloques en revisión preliminar— ya no se niega."""
        set_init_value(self.ies, self.o1, 'no')
        set_init_value(self.ies, self.o2, 'yes')
        self.patch_a(self.g2, self.aq2, self.yes)
        self.go(self.ies, self.g2, 'cp_completed')
        self.go(self.ies, self.o2, 'cp_partial', 'Revisen esto.')
        self.go(self.ies, self.axis, 'cp_sent')
        self.go(self.reviewer, self.axis, 'cp_in_review')
        self.go(self.reviewer, self.g2, 'cp_approved')
        self.go(self.reviewer, self.o2, 'cp_partial_approved')
        self.go(self.reviewer, self.axis, 'cp_need_changes', 'Sigue.')
        GroupResponse.objects.filter(pk=self.g2.pk).update(
            status_id='cp_completed')
        with self.assertRaises(InitValueError) as ctx:
            set_init_value(self.ies, self.o2, 'no')
        self.assertEqual(ctx.exception.args[0], [OBSERVABLE_REVIEWED_MESSAGE])
        self.o2.refresh_from_db()
        self.assertEqual(self.o2.status_id, 'cp_partial_approved')

    def test_no_with_a_pending_preliminary_request(self):
        """Tercera corrida: con la revisión preliminar pedida y el eje aún
        sin revisar, el «No» se rechaza con su propio texto (cancelar la
        solicitud), no con el de lo ya revisado; editar un bloque la
        cancela y entonces el «No» pasa."""
        self.preliminary_o1()
        self.assertEqual(self.axis.status_id, 'cp_filling')
        with self.assertRaises(InitValueError) as ctx:
            set_init_value(self.ies, self.o1, 'no')
        self.assertEqual(ctx.exception.args[0],
                         [PRELIMINARY_PENDING_MESSAGE])
        self.patch_a(self.ga, self.aq1, self.no)
        self.assertEqual(self.o1.status_id, 'cp_filling')
        set_init_value(self.ies, self.o1, 'no')
        self.o1.refresh_from_db()
        self.assertEqual(self.o1.status_id, 'cp_not_present')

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
