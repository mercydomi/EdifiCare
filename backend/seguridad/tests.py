from datetime import datetime, timedelta, timezone
from json import dumps
from unittest.mock import MagicMock, patch
from uuid import UUID, uuid4

import jwt
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from django.test import SimpleTestCase
from rest_framework.test import APIClient


class SeguridadDistribuidaTests(SimpleTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.private = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        cls.public = cls.private.public_key().public_bytes(
            serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo
        ).decode()

    def setUp(self):
        self.client = APIClient()
        self.building = UUID(int=1)
        self.apartment = UUID(int=101)
        self.user = {'id': 7, 'activo': True, 'rol': 'ADMIN_EDIFICIO', 'edificio_id': str(self.building), 'departamento_id': None}
        self.key_patch = patch('seguridad.autenticacion.Path.read_text', return_value=self.public)
        self.remote_patch = patch('seguridad.autenticacion.urlopen', side_effect=self.remote)
        self.key_patch.start()
        self.remote_patch.start()
        self.addCleanup(self.key_patch.stop)
        self.addCleanup(self.remote_patch.stop)

    def remote(self, *args, **kwargs):
        response = MagicMock()
        response.__enter__.return_value.read.return_value = dumps(self.user).encode()
        return response

    def token(self, overrides=None, key=None):
        now = datetime.now(timezone.utc)
        payload = {'user_id': '7', 'token_type': 'access', 'iss': 'edificare-auth', 'aud': 'edificare',
                   'iat': now, 'exp': now + timedelta(minutes=5), 'jti': uuid4().hex}
        payload.update(overrides or {})
        return jwt.encode(payload, key or self.private, algorithm='RS256')

    def get(self, token, path='/api/verificacion/identidad/'):
        return self.client.get(path, HTTP_AUTHORIZATION='Bearer ' + token)

    def test_valido(self):
        self.assertEqual(self.get(self.token()).status_code, 200)

    def test_sin_token(self):
        self.assertEqual(self.client.get('/api/verificacion/identidad/').status_code, 401)

    def test_manipulado(self):
        token = self.token()
        first, payload, signature = token.split('.')
        tampered = first + '.' + payload + '.' + ('A' if signature[0] != 'A' else 'B') + signature[1:]
        self.assertEqual(self.get(tampered).status_code, 401)

    def test_expirado(self):
        self.assertEqual(self.get(self.token({'exp': datetime.now(timezone.utc) - timedelta(seconds=1)})).status_code, 401)

    def test_firma_incorrecta(self):
        other = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        self.assertEqual(self.get(self.token(key=other)).status_code, 401)

    def test_emisor_incorrecto(self):
        self.assertEqual(self.get(self.token({'iss': 'otro'})).status_code, 401)

    def test_audiencia_incorrecta(self):
        self.assertEqual(self.get(self.token({'aud': 'otra'})).status_code, 401)

    def test_refresh_rechazado(self):
        self.assertEqual(self.get(self.token({'token_type': 'refresh'})).status_code, 401)

    def test_admin(self):
        self.assertEqual(self.get(self.token(), '/api/verificacion/administrador/').status_code, 200)

    def test_residente_no_admin(self):
        self.user.update(rol='RESIDENTE', departamento_id=str(self.apartment))
        self.assertEqual(self.get(self.token(), '/api/verificacion/administrador/').status_code, 403)

    def test_ambito_edificio(self):
        self.assertEqual(self.get(self.token(), f'/api/verificacion/ambito/{UUID(int=2)}/{self.apartment}/').status_code, 403)

    def test_ambito_departamento(self):
        self.user.update(rol='RESIDENTE', departamento_id=str(self.apartment))
        self.assertEqual(self.get(self.token(), f'/api/verificacion/ambito/{self.building}/{self.apartment}/').status_code, 200)
        self.assertEqual(self.get(self.token(), f'/api/verificacion/ambito/{self.building}/{UUID(int=102)}/').status_code, 403)

    def test_cuerpo_no_cambia_permisos(self):
        self.user.update(rol='RESIDENTE', departamento_id=str(self.apartment))
        r = self.client.post('/api/verificacion/administrador/', {'rol': 'ADMIN_EDIFICIO', 'edificio_id': str(self.building)},
                             format='json', HTTP_AUTHORIZATION='Bearer ' + self.token())
        self.assertEqual(r.status_code, 403)

    def test_usuario_desactivado(self):
        self.user['activo'] = False
        self.assertEqual(self.get(self.token()).status_code, 401)

    def test_indisponibilidad_auth_falla_cerrado(self):
        from urllib.error import URLError
        with patch('seguridad.autenticacion.urlopen', side_effect=URLError('no disponible')):
            self.assertEqual(self.get(self.token()).status_code, 401)
