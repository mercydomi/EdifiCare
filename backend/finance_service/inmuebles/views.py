import hmac
import os
from django.db import IntegrityError, transaction
from rest_framework import generics, filters, status
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from seguridad.permisos import AdministradorEdificio, UsuarioAutenticado
from .models import Departamento, Edificio
from .serializers import DepartamentoSerializer, EdificioSerializer

class Paginacion(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 50

class EdificioView(generics.RetrieveUpdateAPIView):
    serializer_class = EdificioSerializer
    permission_classes = [UsuarioAutenticado]

    def get_object(self):
        from django.shortcuts import get_object_or_404
        return get_object_or_404(Edificio, pk=self.request.user.edificio_id)

    def update(self, request, *args, **kwargs):
        if request.user.rol != 'ADMIN_EDIFICIO':
            return Response({'detalle': 'Operación no autorizada.'}, status=403)
        with transaction.atomic():
            Edificio.objects.select_for_update().get(pk=request.user.edificio_id)
            return super().update(request, *args, **kwargs)

class DepartamentosView(generics.ListCreateAPIView):
    serializer_class = DepartamentoSerializer
    permission_classes = [UsuarioAutenticado]
    pagination_class = Paginacion
    filter_backends = [filters.SearchFilter]
    search_fields = ['numero']

    def get_queryset(self):
        user = self.request.user
        query = Departamento.objects.filter(edificio_id=user.edificio_id)
        if user.rol == 'RESIDENTE':
            query = query.filter(pk=user.departamento_id)
        piso = self.request.query_params.get('piso')
        activo = self.request.query_params.get('activo')
        if piso:
            if not piso.isdecimal():
                return query.none()
            query = query.filter(piso=int(piso))
        if activo in ('true', 'false'):
            query = query.filter(activo=activo == 'true')
        return query

    def create(self, request, *args, **kwargs):
        if request.user.rol != 'ADMIN_EDIFICIO':
            return Response({'detalle': 'Operación no autorizada.'}, status=403)
        try:
            with transaction.atomic():
                Edificio.objects.select_for_update().get(pk=request.user.edificio_id)
                return super().create(request, *args, **kwargs)
        except IntegrityError:
            return Response({'detalle': 'El departamento ya existe o los datos son inválidos.'}, status=400)

    def perform_create(self, serializer):
        serializer.save(edificio_id=self.request.user.edificio_id)

class DepartamentoDetalleView(generics.RetrieveUpdateAPIView):
    serializer_class = DepartamentoSerializer
    permission_classes = [UsuarioAutenticado]

    def get_queryset(self):
        user = self.request.user
        qs = Departamento.objects.filter(edificio_id=user.edificio_id)
        return qs if user.rol == 'ADMIN_EDIFICIO' else qs.filter(pk=user.departamento_id)

    def update(self, request, *args, **kwargs):
        if request.user.rol != 'ADMIN_EDIFICIO':
            return Response({'detalle': 'Operación no autorizada.'}, status=403)
        try:
            with transaction.atomic():
                Edificio.objects.select_for_update().get(pk=request.user.edificio_id)
                return super().update(request, *args, **kwargs)
        except IntegrityError:
            return Response({'detalle': 'El departamento ya existe o los datos son inválidos.'}, status=400)

class IndicadoresView(APIView):
    permission_classes = [AdministradorEdificio]
    def get(self, request):
        qs = Departamento.objects.filter(edificio_id=request.user.edificio_id)
        return Response({'total': qs.count(), 'activos': qs.filter(activo=True).count(),
                         'inactivos': qs.filter(activo=False).count()})

class VerificarDepartamentoView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]
    def get(self, request, edificio_id, departamento_id):
        expected = os.getenv('FINANCE_INTERNAL_TOKEN', '')
        supplied = request.headers.get('X-Internal-Token', '')
        if not expected or not hmac.compare_digest(expected, supplied):
            return Response({'detalle': 'No autorizado.'}, status=status.HTTP_403_FORBIDDEN)
        exists = Departamento.objects.filter(pk=departamento_id, edificio_id=edificio_id, activo=True, edificio__activo=True).exists()
        return Response({'valido': True}) if exists else Response({'detalle': 'No encontrado.'}, status=404)
