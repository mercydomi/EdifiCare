from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError, transaction
from rest_framework import serializers, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import SimpleRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from django.conf import settings
import os

from .models import Perfil

User = get_user_model()


class LoginThrottle(SimpleRateThrottle):
    scope = 'login'

    def get_cache_key(self, request, view):
        return self.cache_format % {'scope': self.scope, 'ident': self.get_ident(request)}


def datos_usuario(user):
    perfil = user.perfil
    return {'id': user.pk, 'correo': user.email, 'nombres': user.first_name,
            'apellidos': user.last_name, 'activo': user.is_active, 'rol': perfil.rol,
            'edificio_id': str(perfil.edificio_id) if perfil.edificio_id else None,
            'departamento_id': str(perfil.departamento_id) if perfil.departamento_id else None}


class LoginView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []
    throttle_classes = [LoginThrottle]

    def post(self, request):
        correo = request.data.get('correo', '')
        password = request.data.get('password', '')
        if not isinstance(correo, str) or not correo.strip() or not isinstance(password, str) or not password:
            return Response({'detalle': 'Credenciales inválidas.'}, status=401)
        candidate = User.objects.filter(email__iexact=correo.strip()).first()
        user = authenticate(request, username=candidate.username if candidate else '', password=password)
        if not user or not hasattr(user, 'perfil'):
            return Response({'detalle': 'Credenciales inválidas.'}, status=401)
        refresh = RefreshToken.for_user(user)
        return Response({'access': str(refresh.access_token), 'refresh': str(refresh), 'usuario': datos_usuario(user)})


class RefreshView(TokenRefreshView):
    authentication_classes = []
    permission_classes = [AllowAny]


class LogoutView(APIView):
    def post(self, request):
        try:
            token = RefreshToken(request.data.get('refresh', ''))
            if str(token.get('user_id')) != str(request.user.pk):
                raise TokenError('Token inválido')
            token.blacklist()
        except (TokenError, TypeError, ValueError):
            return Response({'detalle': 'Token de renovación inválido o revocado.'}, status=400)
        return Response(status=204)


class MeView(APIView):
    def get(self, request):
        if not hasattr(request.user, 'perfil'):
            return Response({'detalle': 'Usuario sin perfil asignado.'}, status=403)
        return Response(datos_usuario(request.user))


def admin_perfil(user):
    perfil = getattr(user, 'perfil', None)
    return perfil if perfil and perfil.rol == Perfil.Rol.ADMIN_EDIFICIO else None


class CrearUsuarioSerializer(serializers.Serializer):
    correo = serializers.EmailField()
    password = serializers.CharField(write_only=True, trim_whitespace=False)
    nombres = serializers.CharField(max_length=150)
    apellidos = serializers.CharField(max_length=150)
    departamento_id = serializers.UUIDField()

    def validate_correo(self, value):
        value = value.strip().lower()
        if len(value) > 150:
            raise serializers.ValidationError('El correo no puede superar 150 caracteres.')
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError('Este correo ya está registrado.')
        return value

    def validate_password(self, value):
        try:
            validate_password(value)
        except DjangoValidationError as exc:
            raise serializers.ValidationError(list(exc.messages))
        return value


class UsersView(APIView):
    def get(self, request):
        from .general import es_general, usuarios_general
        if es_general(request.user):
            return usuarios_general(request)
        admin = admin_perfil(request.user)
        if not admin:
            return Response({'detalle': 'Operación no autorizada.'}, status=403)
        users = User.objects.filter(perfil__edificio_id=admin.edificio_id).select_related('perfil').order_by('id')
        return Response([datos_usuario(user) for user in users])

    def post(self, request):
        from .general import es_general, usuarios_general
        if es_general(request.user):
            return usuarios_general(request)
        admin = admin_perfil(request.user)
        if not admin:
            return Response({'detalle': 'Operación no autorizada.'}, status=403)
        permitidos = {'correo', 'password', 'nombres', 'apellidos', 'departamento_id'}
        if set(request.data) - permitidos:
            return Response({'detalle': 'No se permite modificar roles ni edificios.'}, status=400)
        serializer = CrearUsuarioSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        token = os.getenv('FINANCE_INTERNAL_TOKEN', '')
        if not token:
            return Response({'detalle': 'Validación de departamentos no disponible.'}, status=503)
        base = os.getenv('FINANCE_INTERNAL_URL', 'http://127.0.0.1:18002').rstrip('/')
        url = f"{base}/api/interno/edificios/{admin.edificio_id}/departamentos/{data['departamento_id']}/"
        try:
            req = Request(url, headers={'X-Internal-Token': token})
            with urlopen(req, timeout=3) as response:
                if response.status != 200:
                    raise ValueError('Respuesta inválida')
        except HTTPError as exc:
            if exc.code == 404:
                return Response({'departamento_id': ['El departamento no está disponible en su edificio.']}, status=400)
            return Response({'detalle': 'Validación de departamentos no disponible.'}, status=503)
        except (URLError, OSError, ValueError):
            return Response({'detalle': 'Validación de departamentos no disponible.'}, status=503)
        try:
            with transaction.atomic():
                user = User.objects.create_user(username=data['correo'], email=data['correo'], password=data['password'],
                                                first_name=data['nombres'], last_name=data['apellidos'])
                Perfil.objects.create(usuario=user, rol=Perfil.Rol.RESIDENTE, edificio_id=admin.edificio_id,
                                      departamento_id=data['departamento_id'])
        except IntegrityError:
            return Response({'detalle': 'No se pudo crear el usuario; verifique el correo.'}, status=400)
        return Response(datos_usuario(user), status=201)


class UserDetailView(APIView):
    def patch(self, request, pk):
        from .general import es_general, editar_general
        if es_general(request.user):
            return editar_general(request, pk)
        admin = admin_perfil(request.user)
        if not admin:
            return Response({'detalle': 'Operación no autorizada.'}, status=403)
        user = User.objects.filter(pk=pk, perfil__edificio_id=admin.edificio_id,
                                   perfil__rol=Perfil.Rol.RESIDENTE).select_related('perfil').first()
        if not user:
            return Response({'detalle': 'Usuario no encontrado.'}, status=404)
        permitidos = {'nombres', 'apellidos', 'activo'}
        if set(request.data) - permitidos:
            return Response({'detalle': 'No se permite modificar roles ni asignaciones.'}, status=400)
        for key, field in [('nombres', 'first_name'), ('apellidos', 'last_name')]:
            if key in request.data:
                value = request.data[key]
                if not isinstance(value, str) or not value.strip() or len(value) > 150:
                    return Response({'detalle': 'Nombre o apellido inválido.'}, status=400)
                setattr(user, field, value.strip())
        if 'activo' in request.data:
            if not isinstance(request.data['activo'], bool):
                return Response({'detalle': 'El estado debe ser booleano.'}, status=400)
            user.is_active = request.data['activo']
        user.save()
        return Response(datos_usuario(user))
