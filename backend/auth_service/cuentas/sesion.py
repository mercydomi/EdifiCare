"""Sesión de navegador: refresh HttpOnly y CSRF, sin alterar la API JWT existente."""
from django.conf import settings
from django.middleware.csrf import get_token
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework_simplejwt.tokens import RefreshToken
from .views import LoginView

COOKIE = 'edificare_refresh'
COOKIE_PATH = '/api/session/'


def guardar_refresh(response, token):
    response.set_cookie(COOKIE, token, max_age=8 * 60 * 60, httponly=True,
                        secure=settings.AUTH_COOKIE_SECURE, samesite='Lax', path=COOKIE_PATH)
    return response


def borrar_refresh(response):
    response.delete_cookie(COOKIE, path=COOKIE_PATH, samesite='Lax')
    return response


@method_decorator(ensure_csrf_cookie, name='dispatch')
class CsrfView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request):
        return Response({'csrfToken': get_token(request)})


@method_decorator(csrf_protect, name='dispatch')
class SessionLoginView(LoginView):
    def post(self, request):
        response = super().post(request)
        if response.status_code == 200:
            refresh = response.data.pop('refresh')
            guardar_refresh(response, refresh)
        return response


@method_decorator(csrf_protect, name='dispatch')
class SessionRefreshView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        token = request.COOKIES.get(COOKIE)
        if not token:
            return Response({'detalle': 'Sesión no disponible.'}, status=401)
        serializer = TokenRefreshSerializer(data={'refresh': token})
        try:
            serializer.is_valid(raise_exception=True)
        except Exception as exc:
            from rest_framework.exceptions import APIException
            if not isinstance(exc, (TokenError, APIException)):
                raise
            return borrar_refresh(Response({'detalle': 'Sesión expirada.'}, status=401))
        return guardar_refresh(Response({'access': serializer.validated_data['access']}), serializer.validated_data['refresh'])


@method_decorator(csrf_protect, name='dispatch')
class SessionLogoutView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        token = request.COOKIES.get(COOKIE)
        if token:
            try:
                RefreshToken(token).blacklist()
            except TokenError:
                pass
        return borrar_refresh(Response(status=204))
