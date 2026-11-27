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
from ies.models import Institution, InvitationToken, User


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
