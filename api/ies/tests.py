"""
Tests de la app ies.

Contrato del payload de sesión: qué campos de la institución le llegan al
frontend al iniciar sesión o rehidratarla; y qué correos acepta el alta
de invitaciones.
"""
from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from api.views.auth.serializers import UserDataSerializer
from ies.models import Institution, InvitationToken, Period, User


class LoginPayloadInstitutionTests(TestCase):
    """
    `is_test` viaja en el payload de `/login/` por las dos rutas en que la
    institución se serializa (`institution` e `institution_details`).

    Hoy llega gratis porque ambos serializers usan `fields='__all__'`; este
    test es la red por si alguien los cambia a una lista explícita. El
    frontend decide con esta bandera qué secciones muestra, así que
    perderla dejaría a las instituciones de prueba viendo solo lo
    publicado, sin ningún error visible.
    """

    @classmethod
    def setUpTestData(cls) -> None:
        cls.inst_test = Institution.objects.create(
            name='IES de prueba', acronym='TEST', is_test=True)
        cls.user_test = User.objects.create_user(
            'test', password='x', institution=cls.inst_test)
        cls.inst_real = Institution.objects.create(
            name='IES Real', acronym='REAL')
        cls.user_real = User.objects.create_user(
            'real', password='x', institution=cls.inst_real)

    def test_is_test_en_institution(self) -> None:
        data = UserDataSerializer(self.user_test).data
        self.assertIn('is_test', data['institution'])
        self.assertTrue(data['institution']['is_test'])

    def test_is_test_en_institution_details(self) -> None:
        data = UserDataSerializer(self.user_test).data
        self.assertIn('is_test', data['institution_details'])
        self.assertTrue(data['institution_details']['is_test'])

    def test_institucion_real_reporta_false(self) -> None:
        data = UserDataSerializer(self.user_real).data
        self.assertFalse(data['institution']['is_test'])
        self.assertFalse(data['institution_details']['is_test'])


class InvitationEmailUniquenessTests(APITestCase):
    """POST `/invitation/`: no se invita un correo ya registrado ni uno
    con una invitación sin usar; uno cuya invitación ya se usó, sí."""

    @classmethod
    def setUpTestData(cls) -> None:
        cls.institution = Institution.objects.create(
            name='IES Real', acronym='REAL')
        cls.reviewer = User.objects.create_user(
            'rev', password='x', reviewer=True)
        User.objects.create_user(
            'registrada', password='x', email='registrada@ies.mx')
        InvitationToken.objects.create(email='pendiente@ies.mx')
        InvitationToken.objects.create(
            email='usada@ies.mx', used_at=timezone.now())

    def _post(self, email: str):
        self.client.force_authenticate(self.reviewer)
        payload = {'email': email, 'institution': self.institution.pk}
        return self.client.post(reverse('invitation-list'), payload)

    @patch('email_send.service.send_named_template_email')
    def test_registered_email_is_rejected(self, _mock_send) -> None:
        resp = self._post('Registrada@ies.mx')
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('email', resp.data)

    @patch('email_send.service.send_named_template_email')
    def test_unused_invitation_email_is_rejected(self, _mock_send) -> None:
        resp = self._post('pendiente@ies.mx')
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('email', resp.data)

    @patch('email_send.service.send_named_template_email')
    def test_used_invitation_email_is_accepted(self, _mock_send) -> None:
        resp = self._post('usada@ies.mx')
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)


class AdminOnlyCatalogTests(APITestCase):
    """adr-0043: un catálogo sin permiso declarado es solo de
    administración; el de periodos lo es. Una revisora sin `is_staff`
    (como las reales) lo lee pero no lo escribe."""

    @classmethod
    def setUpTestData(cls) -> None:
        cls.period = Period.objects.create(year=2026)
        cls.reviewer = User.objects.create_user(
            'rev', password='x', reviewer=True)
        cls.admin = User.objects.create_user(
            'adm', password='x', is_staff=True)

    def url(self) -> str:
        return reverse('catalog_period-detail', args=[self.period.pk])

    def test_reviewer_gets_403_writing_and_nothing_changes(self) -> None:
        self.client.force_authenticate(self.reviewer)
        self.assertEqual(self.client.get(self.url()).status_code, 200)
        opens = timezone.now()
        response = self.client.patch(
            self.url(), {'cp_open_at': opens.isoformat()}, format='json')
        self.assertEqual(response.status_code, 403)
        self.period.refresh_from_db()
        self.assertIsNone(self.period.cp_open_at)
        self.assertEqual(self.client.delete(self.url()).status_code, 403)
        self.assertTrue(Period.objects.filter(pk=self.period.pk).exists())

    def test_admin_writes(self) -> None:
        self.client.force_authenticate(self.admin)
        opens = timezone.now()
        response = self.client.patch(
            self.url(), {'cp_open_at': opens.isoformat()}, format='json')
        self.assertEqual(response.status_code, 200, response.content)
        self.period.refresh_from_db()
        self.assertEqual(self.period.cp_open_at, opens)


class UserCatalogAdminTests(APITestCase):
    """El catálogo `user` de `/catalogs/all/` incluye las cuentas de
    administración (sin `reviewer` ni institución), que firman eventos del
    flujo y el timeline debe nombrar. A la IES le llegan en la fila
    recortada, sin `username` (a veces es el correo) ni banderas de staff,
    con `reviewer` verdadero para que el lado del evento se resuelva; la
    revisión recibe la fila completa."""

    TRIMMED_KEYS = {'id', 'first_name', 'last_name', 'full_name', 'reviewer'}

    @classmethod
    def setUpTestData(cls) -> None:
        cls.institution = Institution.objects.create(
            name='IES Real', acronym='REAL')
        cls.ies_user = User.objects.create_user(
            'ies', password='x', institution=cls.institution)
        cls.reviewer = User.objects.create_user(
            'rev', password='x', reviewer=True)
        cls.admin = User.objects.create_superuser(
            'adm', password='x', email='adm@x.mx')

    def user_rows(self, requester: User) -> dict:
        self.client.force_authenticate(requester)
        response = self.client.get(reverse('catalogs_all'))
        self.assertEqual(response.status_code, 200)
        return {row['id']: row for row in response.data['user']}

    def test_reviewer_sees_admin(self) -> None:
        rows = self.user_rows(self.reviewer)
        self.assertIn(self.admin.pk, rows)
        self.assertEqual(rows[self.admin.pk]['username'], 'adm')

    def test_ies_sees_admin(self) -> None:
        rows = self.user_rows(self.ies_user)
        self.assertIn(self.admin.pk, rows)
        for row in rows.values():
            self.assertEqual(set(row), self.TRIMMED_KEYS)
        self.assertTrue(rows[self.admin.pk]['reviewer'])


class UserFullnameTests(APITestCase):
    """`fullname` llega igual a `User.get_full_name()` en la fila de la
    lista de personas staff y en el payload de sesión: de él lee la columna
    «Nombre» del panel, y un `source` que no resuelve hace que DRF omita
    el campo sin error."""

    @classmethod
    def setUpTestData(cls) -> None:
        cls.admin = User.objects.create_superuser(
            'adm', password='x', email='adm@x.mx')
        cls.reviewer = User.objects.create_user(
            'rev', password='x', reviewer=True,
            first_name='Ana', last_name='Ruiz')

    def test_staff_list_row(self) -> None:
        self.client.force_authenticate(self.admin)
        response = self.client.get(reverse('user-list'))
        self.assertEqual(response.status_code, 200)
        data = response.data
        rows = data['results'] if isinstance(data, dict) else data
        row = next(r for r in rows if r['id'] == self.reviewer.pk)
        self.assertEqual(row.get('fullname'), self.reviewer.get_full_name())

    def test_login_payload(self) -> None:
        data = UserDataSerializer(self.reviewer).data
        self.assertEqual(data.get('fullname'), self.reviewer.get_full_name())
