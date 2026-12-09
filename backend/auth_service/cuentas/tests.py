from datetime import timedelta
from io import StringIO
from unittest.mock import patch
from uuid import UUID

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import AccessToken

from .models import Perfil


class AutenticacionTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()
        User = get_user_model()
        self.admin = User.objects.create_user('admin', 'admin@example.com', 'Clave-segura-123')
        self.residente = User.objects.create_user('res', 'res@example.com', 'Clave-segura-123')
        self.otro = User.objects.create_user('otro', 'otro@example.com', 'Clave-segura-123')
        Perfil.objects.create(usuario=self.admin, rol='ADMIN_EDIFICIO', edificio_id=UUID(int=1))
        Perfil.objects.create(usuario=self.residente, rol='RESIDENTE', edificio_id=UUID(int=1), departamento_id=UUID(int=101))
        Perfil.objects.create(usuario=self.otro, rol='RESIDENTE', edificio_id=UUID(int=2), departamento_id=UUID(int=201))

    def login(self, email='admin@example.com', password='Clave-segura-123'):
        return self.client.post('/api/auth/login/', {'correo': email, 'password': password}, format='json')

    def autenticar(self, user):
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + str(AccessToken.for_user(user)))

    def test_login_correcto(self):
        r = self.login()
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data['usuario']['rol'], 'ADMIN_EDIFICIO')

    def test_correo_insensible_mayusculas(self):
        self.assertEqual(self.login('ADMIN@EXAMPLE.COM').status_code, 200)

    def test_password_incorrecta(self):
        self.assertEqual(self.login(password='incorrecta').status_code, 401)

    def test_inactivo(self):
        self.admin.is_active = False
        self.admin.save()
        self.assertEqual(self.login().status_code, 401)

    def test_sin_token(self):
        self.assertEqual(self.client.get('/api/auth/me/').status_code, 401)

    def test_token_invalido(self):
        self.client.credentials(HTTP_AUTHORIZATION='Bearer invalido')
        self.assertEqual(self.client.get('/api/auth/me/').status_code, 401)

    def test_token_expirado(self):
        token = AccessToken.for_user(self.admin)
        token.set_exp(lifetime=timedelta(seconds=-1))
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + str(token))
        self.assertEqual(self.client.get('/api/auth/me/').status_code, 401)

    def test_perfil(self):
        self.autenticar(self.residente)
        self.assertEqual(self.client.get('/api/auth/me/').data['correo'], 'res@example.com')

    def test_rotacion_y_reutilizacion(self):
        original = self.login().data['refresh']
        rotated = self.client.post('/api/auth/refresh/', {'refresh': original}, format='json')
        self.assertEqual(rotated.status_code, 200)
        self.assertNotEqual(original, rotated.data['refresh'])
        self.assertEqual(self.client.post('/api/auth/refresh/', {'refresh': original}, format='json').status_code, 401)

    def test_logout_revoca_refresh(self):
        pair = self.login().data
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + pair['access'])
        self.assertEqual(self.client.post('/api/auth/logout/', {'refresh': pair['refresh']}, format='json').status_code, 204)
        self.client.credentials()
        self.assertEqual(self.client.post('/api/auth/refresh/', {'refresh': pair['refresh']}, format='json').status_code, 401)

    def test_residente_sin_admin(self):
        self.autenticar(self.residente)
        self.assertEqual(self.client.get('/api/auth/users/').status_code, 403)
        self.assertEqual(self.client.post('/api/auth/users/', {}, format='json').status_code, 403)

    def test_admin_general_aislado_y_sin_escalada(self):
        User = get_user_model()
        general = User.objects.create_user('general', 'general@example.com', 'Clave-segura-123')
        Perfil.objects.create(usuario=general, rol='ADMIN_GENERAL')
        self.autenticar(general)
        with patch('cuentas.general.catalogo', return_value=[]):
            respuesta = self.client.get('/api/auth/users/')
            self.assertEqual(respuesta.status_code, 200)
            self.assertEqual(respuesta.data, [])
            alta = self.client.post('/api/auth/users/', {
                'correo': 'privilegio@example.com', 'password': 'Una-clave-muy-segura-123',
                'nombres': 'No', 'apellidos': 'Permitido', 'rol': 'ADMIN_GENERAL',
                'edificio_id': str(UUID(int=1)),
            }, format='json')
        self.assertEqual(alta.status_code, 400)
        self.assertFalse(User.objects.filter(email='privilegio@example.com').exists())

    def test_aislamiento_edificio(self):
        self.autenticar(self.admin)
        r = self.client.get('/api/auth/users/')
        self.assertEqual({x['correo'] for x in r.data}, {'admin@example.com', 'res@example.com'})
        self.assertEqual(self.client.patch(f'/api/auth/users/{self.otro.pk}/', {'activo': False}, format='json').status_code, 404)

    def test_sin_escalada_privilegios(self):
        self.autenticar(self.admin)
        r = self.client.patch(f'/api/auth/users/{self.residente.pk}/', {'rol': 'ADMIN_EDIFICIO'}, format='json')
        self.assertEqual(r.status_code, 400)
        self.residente.perfil.refresh_from_db()
        self.assertEqual(self.residente.perfil.rol, 'RESIDENTE')

    def test_creacion_y_unicidad_correo(self):
        self.autenticar(self.admin)
        data = {'correo': 'nuevo@example.com', 'password': 'Una-clave-muy-segura-123',
                'nombres': 'Ana', 'apellidos': 'Quispe', 'departamento_id': str(UUID(int=103))}
        from urllib.error import URLError
        with patch('cuentas.views.urlopen', side_effect=URLError('no disponible')):
            self.assertEqual(self.client.post('/api/auth/users/', data, format='json').status_code, 503)
        self.assertFalse(get_user_model().objects.filter(email='nuevo@example.com').exists())

    def test_limite_login(self):
        for _ in range(5):
            self.assertEqual(self.login(password='incorrecta').status_code, 401)
        self.assertEqual(self.login(password='incorrecta').status_code, 429)

    def test_demo_idempotente(self):
        env = {name: 'Una-clave-segura-para-demo-123' for name in
               ['DEMO_ADMIN_PASSWORD', 'DEMO_RESIDENTE1_PASSWORD', 'DEMO_RESIDENTE2_PASSWORD', 'DEMO_OTRO_PASSWORD']}
        with patch.dict('os.environ', env):
            call_command('crear_usuarios_demo', stdout=StringIO())
            count = get_user_model().objects.count()
            call_command('crear_usuarios_demo', stdout=StringIO())
        self.assertEqual(get_user_model().objects.count(), count)
        self.assertTrue(get_user_model().objects.filter(email='residente2@example.com').exists())

    def test_sesion_cookie_csrf_rotacion_y_cierre(self):
        client = APIClient(enforce_csrf_checks=True)
        credentials = {'correo': 'admin@example.com', 'password': 'Clave-segura-123'}
        self.assertEqual(client.post('/api/session/login/', credentials, format='json').status_code, 403)
        csrf = client.get('/api/session/csrf/').data['csrfToken']
        headers = {'HTTP_X_CSRFTOKEN': csrf}
        login = client.post('/api/session/login/', credentials, format='json', **headers)
        self.assertEqual(login.status_code, 200)
        self.assertNotIn('refresh', login.data)
        self.assertTrue(login.cookies['edificare_refresh']['httponly'])
        original = login.cookies['edificare_refresh'].value
        refresh = client.post('/api/session/refresh/', {}, format='json', **headers)
        self.assertEqual(refresh.status_code, 200)
        self.assertNotEqual(original, refresh.cookies['edificare_refresh'].value)
        rotated = refresh.cookies['edificare_refresh'].value
        self.assertEqual(client.post('/api/session/logout/', {}, format='json', **headers).status_code, 204)
        client.cookies['edificare_refresh'] = rotated
        self.assertEqual(client.post('/api/session/refresh/', {}, format='json', **headers).status_code, 401)

    def test_asignacion_valida_y_rechazo_ajeno(self):
        from unittest.mock import MagicMock
        from urllib.error import HTTPError
        self.autenticar(self.admin)
        data = {'correo': 'nuevo@example.com', 'password': 'Una-clave-muy-segura-123',
                'nombres': 'Ana', 'apellidos': 'Quispe', 'departamento_id': str(UUID(int=103))}
        response = MagicMock()
        response.__enter__.return_value.status = 200
        with patch('cuentas.views.urlopen', return_value=response):
            self.assertEqual(self.client.post('/api/auth/users/', data, format='json').status_code, 201)
        data['correo'] = 'otro2@example.com'
        with patch('cuentas.views.urlopen', side_effect=HTTPError('http://finance', 404, 'No existe', {}, None)):
            self.assertEqual(self.client.post('/api/auth/users/', data, format='json').status_code, 400)
        self.assertFalse(get_user_model().objects.filter(email='otro2@example.com').exists())
