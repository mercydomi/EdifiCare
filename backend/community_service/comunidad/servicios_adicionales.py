from django.db import transaction, IntegrityError
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import serializers, generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied, ValidationError
from seguridad.permisos import UsuarioAutenticado
from .models import ServicioAdicional, SolicitudServicio
from .views import Paginacion

class ServicioSerializer(serializers.ModelSerializer):
    class Meta:
        model = ServicioAdicional
        fields = ['id','nombre','descripcion','tarifa','unidad','activo']

class SolicitudSerializer(serializers.ModelSerializer):
    servicio_nombre = serializers.CharField(source='servicio.nombre', read_only=True)
    class Meta:
        model = SolicitudServicio
        fields = ['id','servicio','servicio_nombre','usuario_id','departamento_id','fecha','detalle','tarifa_aplicada','unidad_aplicada','estado','motivo','administrador_id','creado']
        read_only_fields = ['id','usuario_id','departamento_id','tarifa_aplicada','unidad_aplicada','estado','motivo','administrador_id','creado']

def identidad(user, admin=False):
    if not getattr(user,'edificio_id',None) or user.rol not in ('ADMIN_EDIFICIO','RESIDENTE') or (admin and user.rol != 'ADMIN_EDIFICIO'):
        raise PermissionDenied('Operación no autorizada.')

class Catalogo(generics.ListCreateAPIView):
    permission_classes = [UsuarioAutenticado]
    serializer_class = ServicioSerializer
    pagination_class = Paginacion
    def get_queryset(self):
        u=self.request.user; identidad(u)
        qs=ServicioAdicional.objects.filter(edificio_id=u.edificio_id)
        return qs if u.rol=='ADMIN_EDIFICIO' else qs.filter(activo=True)
    def perform_create(self, serializer):
        identidad(self.request.user, True)
        try:
            with transaction.atomic(): serializer.save(edificio_id=self.request.user.edificio_id)
        except IntegrityError: raise ValidationError('Ya existe un servicio con ese nombre.')

class ServicioDetalle(generics.RetrieveUpdateAPIView):
    permission_classes = [UsuarioAutenticado]
    serializer_class = ServicioSerializer
    http_method_names = ['get','patch','head','options']
    def get_queryset(self):
        u=self.request.user; identidad(u)
        qs=ServicioAdicional.objects.filter(edificio_id=u.edificio_id)
        return qs if u.rol=='ADMIN_EDIFICIO' else qs.filter(activo=True)
    def perform_update(self, serializer):
        identidad(self.request.user, True)
        try:
            with transaction.atomic(): serializer.save()
        except IntegrityError: raise ValidationError('Ya existe un servicio con ese nombre.')

class Solicitudes(generics.ListCreateAPIView):
    permission_classes = [UsuarioAutenticado]
    serializer_class = SolicitudSerializer
    pagination_class = Paginacion
    def get_queryset(self):
        u=self.request.user; identidad(u)
        qs=SolicitudServicio.objects.filter(servicio__edificio_id=u.edificio_id).select_related('servicio')
        return qs if u.rol=='ADMIN_EDIFICIO' else qs.filter(usuario_id=u.id)
    def perform_create(self, serializer):
        u=self.request.user; identidad(u)
        if u.rol!='RESIDENTE' or not u.departamento_id: raise PermissionDenied('Solo residentes pueden contratar.')
        if serializer.validated_data['fecha'] < timezone.localdate(): raise ValidationError('La fecha no puede ser pasada.')
        try:
            with transaction.atomic():
                servicio=get_object_or_404(ServicioAdicional.objects.select_for_update(),pk=serializer.validated_data['servicio'].pk,edificio_id=u.edificio_id,activo=True)
                serializer.save(servicio=servicio,usuario_id=u.id,departamento_id=u.departamento_id,tarifa_aplicada=servicio.tarifa,unidad_aplicada=servicio.unidad)
        except IntegrityError: raise ValidationError('Ya existe una solicitud activa para esa fecha.')

class SolicitudDetalle(APIView):
    permission_classes=[UsuarioAutenticado]
    @transaction.atomic
    def patch(self, request, pk):
        u=request.user; identidad(u)
        qs=SolicitudServicio.objects.select_for_update().filter(servicio__edificio_id=u.edificio_id)
        if u.rol=='RESIDENTE': qs=qs.filter(usuario_id=u.id)
        obj=get_object_or_404(qs,pk=pk)
        estado=request.data.get('estado'); motivo=request.data.get('motivo','')
        if not isinstance(motivo,str) or len(motivo)>500: raise ValidationError('Motivo inválido.')
        if u.rol=='RESIDENTE':
            if estado!='CANCELADA': raise PermissionDenied('Operación no autorizada.')
            permitido=obj.estado=='PENDIENTE'
        else:
            permitido=(obj.estado=='PENDIENTE' and estado in ('APROBADA','RECHAZADA','CANCELADA')) or (obj.estado=='APROBADA' and estado in ('FINALIZADA','CANCELADA'))
        if not permitido: raise ValidationError('Transición no permitida.')
        if estado=='RECHAZADA' and not motivo.strip(): raise ValidationError('Indique el motivo de rechazo.')
        if estado=='APROBADA' and (not obj.servicio.activo or obj.fecha<timezone.localdate()): raise ValidationError('Servicio inactivo o fecha vencida.')
        if estado=='FINALIZADA' and obj.fecha>timezone.localdate(): raise ValidationError('El servicio aún no está programado para hoy.')
        obj.estado=estado; obj.motivo=motivo.strip()
        if u.rol=='ADMIN_EDIFICIO': obj.administrador_id=u.id
        obj.save(update_fields=['estado','motivo','administrador_id','modificado'])
        return Response(SolicitudSerializer(obj).data)
