"""Verificación de access JWT y consulta de identidad vigente a Auth."""
from dataclasses import dataclass
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from uuid import UUID
import json

import jwt
from django.conf import settings
from rest_framework.authentication import BaseAuthentication, get_authorization_header
from rest_framework.exceptions import AuthenticationFailed


@dataclass(frozen=True)
class Identidad:
    id: int
    rol: str
    edificio_id: UUID
    departamento_id: UUID | None

    @property
    def is_authenticated(self):
        return True


class AutenticacionJWTExterna(BaseAuthentication):
    def authenticate_header(self, request):
        return 'Bearer'

    def authenticate(self, request):
        header = get_authorization_header(request).split()
        if not header:
            return None
        if len(header) != 2 or header[0].lower() != b'bearer':
            raise AuthenticationFailed('Credenciales inválidas.')
        try:
            token = header[1].decode('ascii')
            public_key = Path(settings.AUTH_PUBLIC_KEY_PATH).read_text(encoding='utf-8')
            claims = jwt.decode(token, public_key, algorithms=['RS256'],
                                audience='edificare', issuer='edificare-auth',
                                options={'require': ['exp', 'iat', 'jti', 'token_type', 'user_id', 'iss', 'aud']})
            if claims['token_type'] != 'access':
                raise ValueError('Tipo de token inválido')
            return self._identidad_vigente(token, claims), claims
        except (ValueError, TypeError, OSError, KeyError, jwt.PyJWTError, UnicodeError):
            raise AuthenticationFailed('Token inválido o no verificable.')

    def _identidad_vigente(self, token, claims):
        req = Request(settings.AUTH_USERINFO_URL, headers={'Authorization': 'Bearer ' + token, 'Accept': 'application/json'})
        try:
            with urlopen(req, timeout=3) as response:
                data = json.loads(response.read(8192))
            if str(data['id']) != str(claims['user_id']) or not data['activo']:
                raise ValueError('Identidad inválida')
            role = data['rol']
            if role not in ('ADMIN_EDIFICIO', 'RESIDENTE'):
                raise ValueError('Rol inválido')
            building = UUID(data['edificio_id'])
            apartment = UUID(data['departamento_id']) if data['departamento_id'] else None
            if (role == 'RESIDENTE' and apartment is None) or (role == 'ADMIN_EDIFICIO' and apartment is not None):
                raise ValueError('Ámbito inválido')
            return Identidad(id=int(data['id']), rol=role, edificio_id=building, departamento_id=apartment)
        except (HTTPError, URLError, OSError, KeyError, ValueError, TypeError):
            raise AuthenticationFailed('No se pudo verificar la identidad vigente.')
