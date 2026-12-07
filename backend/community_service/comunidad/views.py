from datetime import date, datetime, time, timedelta
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import filters, generics
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.views import APIView
from seguridad.permisos import UsuarioAutenticado
from .models import AreaComun, Comunicado, Reserva
from .serializers import AreaSerializer, ComunicadoSerializer, EventoReservaSerializer, ReservaSerializer
from .servicios import crear_reserva, resolver_reserva

class Paginacion(PageNumberPagination):
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100

def admin(user):
    if user.rol != 'ADMIN_EDIFICIO':
        raise PermissionDenied('Operación reservada a la administración.')

def area_autorizada(user, pk):
    return get_object_or_404(AreaComun, pk=pk, edificio_id=user.edificio_id)

class Areas(generics.ListCreateAPIView):
    serializer_class = AreaSerializer
    permission_classes = [UsuarioAutenticado]
    pagination_class = Paginacion
    filter_backends = [filters.SearchFilter]
    search_fields = ['nombre', 'descripcion']
    def get_queryset(self):
        qs = AreaComun.objects.filter(edificio_id=self.request.user.edificio_id)
        if self.request.user.rol == 'RESIDENTE':
            qs = qs.filter(activo=True)
        estado = self.request.query_params.get('activo')
        if estado in ('true', 'false'):
            qs = qs.filter(activo=estado == 'true')
        return qs
    def create(self, request, *args, **kwargs):
        admin(request.user)
        try:
            return super().create(request, *args, **kwargs)
        except IntegrityError:
            raise ValidationError('El área ya existe o los datos son inválidos.')
    def perform_create(self, serializer):
        serializer.save(edificio_id=self.request.user.edificio_id)

class AreaDetalle(generics.RetrieveUpdateAPIView):
    serializer_class = AreaSerializer
    permission_classes = [UsuarioAutenticado]
    def get_queryset(self):
        qs = AreaComun.objects.filter(edificio_id=self.request.user.edificio_id)
        return qs if self.request.user.rol == 'ADMIN_EDIFICIO' else qs.filter(activo=True)
    def update(self, request, *args, **kwargs):
        admin(request.user)
        try:
            with transaction.atomic():
                get_object_or_404(AreaComun.objects.select_for_update(), pk=kwargs['pk'], edificio_id=request.user.edificio_id)
                return super().update(request, *args, **kwargs)
        except IntegrityError:
            raise ValidationError('El área ya existe o los datos son inválidos.')

def limites(fecha):
    zona = timezone.get_current_timezone()
    return (timezone.make_aware(datetime.combine(fecha, time.min), zona),
            timezone.make_aware(datetime.combine(fecha + timedelta(days=1), time.min), zona))

def intervalos(user, comienzo, fin, area=None):
    qs = Reserva.objects.filter(area__edificio_id=user.edificio_id, estado='CONFIRMADA', inicio__lt=fin, fin__gt=comienzo)
    if area:
        qs = qs.filter(area=area)
    return list(qs.order_by('inicio').values('area_id', 'inicio', 'fin'))

class Disponibilidad(APIView):
    permission_classes = [UsuarioAutenticado]
    def get(self, request, pk):
        area = area_autorizada(request.user, pk)
        try:
            fecha = date.fromisoformat(request.query_params.get('fecha', ''))
        except ValueError:
            raise ValidationError('Indique una fecha válida: AAAA-MM-DD.')
        try:
            inicio, fin = limites(fecha)
        except OverflowError:
            raise ValidationError('La fecha está fuera del rango admitido.')
        return Response({'area': AreaSerializer(area, context={'request': request}).data,
                         'fecha': fecha, 'reservados': intervalos(request.user, inicio, fin, area)})

class Calendario(APIView):
    permission_classes = [UsuarioAutenticado]
    def get(self, request):
        try:
            anio = int(request.query_params.get('anio', ''))
            mes = int(request.query_params.get('mes', ''))
            fecha = date(anio, mes, 1)
            siguiente = date(anio + (mes == 12), 1 if mes == 12 else mes + 1, 1)
        except (ValueError, OverflowError):
            raise ValidationError('Indique año y mes válidos.')
        area = None
        if request.query_params.get('area'):
            try:
                import uuid
                area = area_autorizada(request.user, uuid.UUID(request.query_params['area']))
            except ValueError:
                raise ValidationError('Área inválida.')
        inicio = timezone.make_aware(datetime.combine(fecha,time.min), timezone.get_current_timezone())
        fin = timezone.make_aware(datetime.combine(siguiente,time.min), timezone.get_current_timezone())
        return Response(intervalos(request.user, inicio, fin, area))

class Reservas(generics.ListCreateAPIView):
    serializer_class = ReservaSerializer
    permission_classes = [UsuarioAutenticado]
    pagination_class = Paginacion
    def get_queryset(self):
        qs = Reserva.objects.filter(area__edificio_id=self.request.user.edificio_id).select_related('area')
        if self.request.user.rol == 'RESIDENTE':
            qs = qs.filter(usuario_id=self.request.user.id)
        for parametro in ['estado', 'area_id']:
            valor = self.request.query_params.get(parametro)
            if valor:
                if parametro == 'area_id':
                    import uuid
                    try: valor = uuid.UUID(valor)
                    except ValueError: raise ValidationError('Área inválida.')
                qs = qs.filter(**{parametro: valor})
        if self.request.query_params.get('proximas') == 'true':
            qs = qs.filter(inicio__gte=timezone.now(), estado__in=['PENDIENTE', 'CONFIRMADA']).order_by('inicio', 'id')
        return qs
    def create(self, request, *args, **kwargs):
        if request.user.rol != 'RESIDENTE' or not request.user.departamento_id:
            raise PermissionDenied('Solo residentes pueden solicitar reservas.')
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        reserva = crear_reserva(request.user, serializer.validated_data)
        return Response(self.get_serializer(reserva).data, status=201)

class ReservaDetalle(generics.RetrieveAPIView):
    serializer_class = ReservaSerializer
    permission_classes = [UsuarioAutenticado]
    def get_queryset(self):
        qs = Reserva.objects.filter(area__edificio_id=self.request.user.edificio_id)
        return qs if self.request.user.rol == 'ADMIN_EDIFICIO' else qs.filter(usuario_id=self.request.user.id)

class ReservaAccion(APIView):
    permission_classes = [UsuarioAutenticado]
    def post(self, request, pk, accion):
        if accion not in ('confirmar', 'rechazar', 'cancelar', 'finalizar'):
            raise ValidationError('Acción inválida.')
        reserva = resolver_reserva(request.user, pk, accion, request.data.get('motivo', ''))
        return Response(ReservaSerializer(reserva).data)

class ReservaHistorial(APIView):
    permission_classes = [UsuarioAutenticado]
    def get(self, request, pk):
        qs = Reserva.objects.filter(area__edificio_id=request.user.edificio_id)
        if request.user.rol == 'RESIDENTE':
            qs = qs.filter(usuario_id=request.user.id)
        reserva = get_object_or_404(qs, pk=pk)
        return Response(EventoReservaSerializer(reserva.eventos.all(), many=True).data)

def comunicados(user):
    qs = Comunicado.objects.filter(edificio_id=user.edificio_id)
    if user.rol == 'RESIDENTE':
        qs = qs.filter(estado='PUBLICADO').filter(Q(vigente_hasta__isnull=True) | Q(vigente_hasta__gte=timezone.now()))
    return qs

class Comunicados(generics.ListCreateAPIView):
    serializer_class = ComunicadoSerializer
    permission_classes = [UsuarioAutenticado]
    pagination_class = Paginacion
    filter_backends = [filters.SearchFilter]
    search_fields = ['titulo', 'contenido']
    def get_queryset(self):
        qs = comunicados(self.request.user)
        for campo in ['categoria','prioridad','estado']:
            if self.request.query_params.get(campo):
                qs = qs.filter(**{campo:self.request.query_params[campo]})
        for parametro, filtro in [('desde', 'creado__date__gte'), ('hasta', 'creado__date__lte')]:
            valor = self.request.query_params.get(parametro)
            if valor:
                try: fecha = date.fromisoformat(valor)
                except ValueError: raise ValidationError('La fecha debe tener formato AAAA-MM-DD.')
                qs = qs.filter(**{filtro:fecha})
        return qs
    def create(self, request, *args, **kwargs):
        admin(request.user)
        return super().create(request, *args, **kwargs)
    def perform_create(self, serializer):
        serializer.save(edificio_id=self.request.user.edificio_id, autor_id=self.request.user.id)

class ComunicadoDetalle(generics.RetrieveUpdateAPIView):
    serializer_class = ComunicadoSerializer
    permission_classes = [UsuarioAutenticado]
    def get_queryset(self):
        return comunicados(self.request.user)
    @transaction.atomic
    def update(self, request, *args, **kwargs):
        admin(request.user)
        comunicado = get_object_or_404(Comunicado.objects.select_for_update(), pk=kwargs['pk'], edificio_id=request.user.edificio_id)
        if comunicado.estado != 'BORRADOR':
            raise ValidationError('Solo pueden editarse borradores.')
        return super().update(request, *args, **kwargs)

class ComunicadoAccion(APIView):
    permission_classes = [UsuarioAutenticado]
    @transaction.atomic
    def post(self, request, pk, accion):
        admin(request.user)
        obj = get_object_or_404(Comunicado.objects.select_for_update(), pk=pk, edificio_id=request.user.edificio_id)
        if accion == 'publicar' and obj.estado == 'BORRADOR':
            if obj.vigente_hasta and obj.vigente_hasta < timezone.now():
                raise ValidationError('La vigencia debe ser futura.')
            obj.estado = 'PUBLICADO'
            obj.publicado = timezone.now()
        elif accion == 'archivar' and obj.estado == 'PUBLICADO':
            obj.estado = 'ARCHIVADO'
        else:
            raise ValidationError('Transición no permitida.')
        obj.save(update_fields=['estado','publicado','modificado'])
        return Response(ComunicadoSerializer(obj).data)
