"""Pruebas de autenticación JWT y autorización de la API REST."""

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Modulo


class JwtApiAuthenticationTests(APITestCase):
    password = 'TestPass-2026!'

    @classmethod
    def setUpTestData(cls):
        user_model = get_user_model()
        cls.admin = user_model.objects.create_superuser(
            username='admin',
            email='admin@example.test',
            password=cls.password,
        )
        cls.student = user_model.objects.create_user(
            username='student-test',
            email='student@example.test',
            password=cls.password,
        )

    def obtain_token(self, username):
        return self.client.post(
            reverse('api_token_obtain_pair'),
            {'username': username, 'password': self.password},
            format='json',
        )

    def authenticate_admin(self):
        tokens = self.obtain_token('admin')
        self.assertEqual(tokens.status_code, status.HTTP_200_OK)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {tokens.data['access']}"
        )

    @staticmethod
    def modulo_data(**changes):
        data = {
            'titulo': 'Comunicación',
            'descripcion': 'Módulo de prueba',
            'orden': 1,
        }
        data.update(changes)
        return data

    def test_admin_can_obtain_access_and_refresh_tokens(self):
        response = self.obtain_token('admin')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_valid_refresh_token_returns_new_access_token(self):
        tokens = self.obtain_token('admin')
        response = self.client.post(
            reverse('api_token_refresh'),
            {'refresh': tokens.data['refresh']},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)

    def test_admin_access_token_can_read_api_resources(self):
        self.authenticate_admin()

        response = self.client.get(reverse('api_modulo_lista'))

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_admin_can_create_module_with_post(self):
        self.authenticate_admin()

        response = self.client.post(
            reverse('api_modulo_lista'), self.modulo_data(), format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Modulo.objects.filter(titulo='Comunicación').exists())

    def test_admin_can_list_modules_with_get(self):
        self.authenticate_admin()
        Modulo.objects.create(**self.modulo_data())

        response = self.client.get(reverse('api_modulo_lista'))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['titulo'], 'Comunicación')

    def test_admin_can_replace_module_with_put(self):
        self.authenticate_admin()
        modulo = Modulo.objects.create(**self.modulo_data())

        response = self.client.put(
            reverse('api_modulo_detalle', args=[modulo.pk]),
            self.modulo_data(titulo='Comunicación alternativa', orden=2),
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        modulo.refresh_from_db()
        self.assertEqual(modulo.titulo, 'Comunicación alternativa')
        self.assertEqual(modulo.orden, 2)

    def test_admin_can_partially_update_module_with_patch(self):
        self.authenticate_admin()
        modulo = Modulo.objects.create(**self.modulo_data())

        response = self.client.patch(
            reverse('api_modulo_detalle', args=[modulo.pk]),
            {'orden': 3},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        modulo.refresh_from_db()
        self.assertEqual(modulo.orden, 3)
        self.assertEqual(modulo.titulo, 'Comunicación')

    def test_admin_can_delete_module(self):
        self.authenticate_admin()
        modulo = Modulo.objects.create(**self.modulo_data())

        response = self.client.delete(
            reverse('api_modulo_detalle', args=[modulo.pk])
        )

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Modulo.objects.filter(pk=modulo.pk).exists())

    def test_invalid_module_data_returns_bad_request(self):
        self.authenticate_admin()

        response = self.client.post(
            reverse('api_modulo_lista'), {'descripcion': 'Sin título'}, format='json'
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_anonymous_request_is_unauthorized(self):
        response = self.client.get(reverse('api_modulo_lista'))

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_authenticated_non_admin_is_forbidden(self):
        tokens = self.obtain_token('student-test')
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {tokens.data['access']}"
        )

        response = self.client.get(reverse('api_modulo_lista'))

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_invalid_credentials_do_not_issue_tokens(self):
        response = self.client.post(
            reverse('api_token_obtain_pair'),
            {'username': 'admin', 'password': 'wrong-password'},
            format='json',
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
