from decimal import Decimal
from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError
from django.db.models import Sum
from django.shortcuts import get_object_or_404
from rest_framework import generics
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView
from seguridad.permisos import AdministradorEdificio, Residente
from inmuebles.models import Edificio
from .models import Cuota, Gasto, PeriodoMensual
from .serializers import CuotaSerializer, GastoSerializer, PeriodoSerializer
from .servicios import prorratear

def bloquear_periodo(request, pk):
    Edificio.objects.select_for_update().get(pk=request.user.edificio_id)
    periodo = get_object_or_404(PeriodoMensual.objects.select_for_update(), pk=pk, edificio_id=request.user.edificio_id, tecnico=False)
    if periodo.estado != PeriodoMensual.Estado.BORRADOR:
        raise ValidationError('El periodo no está en borrador.')
    return periodo

class Periodos(generics.ListCreateAPIView):
    serializer_class = PeriodoSerializer
    permission_classes = [AdministradorEdificio]
    def get_queryset(self):
        return PeriodoMensual.objects.filter(edificio_id=self.request.user.edificio_id, tecnico=False)
    def perform_create(self, serializer):
        try:
            with transaction.atomic():
                Edificio.objects.select_for_update().get(pk=self.request.user.edificio_id, activo=True)
                serializer.save(edificio_id=self.request.user.edificio_id, administrador_id=self.request.user.id)
        except IntegrityError:
            raise ValidationError('Ya existe un periodo para ese edificio, año y mes.')

class PeriodoDetalle(generics.RetrieveUpdateAPIView):
    serializer_class = PeriodoSerializer
    permission_classes = [AdministradorEdificio]
    def get_queryset(self):
        return PeriodoMensual.objects.filter(edificio_id=self.request.user.edificio_id, tecnico=False)
    @transaction.atomic
    def update(self, request, *args, **kwargs):
        bloquear_periodo(request, kwargs['pk'])
        try:
            with transaction.atomic():
                return super().update(request, *args, **kwargs)
        except IntegrityError:
            raise ValidationError('Ya existe un periodo para ese edificio, año y mes.')

class Gastos(generics.ListCreateAPIView):
    serializer_class = GastoSerializer
    permission_classes = [AdministradorEdificio]
    def get_queryset(self):
        periodo = get_object_or_404(PeriodoMensual, pk=self.kwargs['pk'], edificio_id=self.request.user.edificio_id, tecnico=False)
        qs = periodo.gastos.all()
        search = self.request.query_params.get('search')
        categoria = self.request.query_params.get('categoria')
        if search:
            qs = qs.filter(descripcion__icontains=search)
        if categoria:
            qs = qs.filter(categoria=categoria)
        return qs
    @transaction.atomic
    def perform_create(self, serializer):
        periodo = bloquear_periodo(self.request, self.kwargs['pk'])
        gasto = serializer.save(periodo=periodo, responsable_id=self.request.user.id)
        if gasto.pagado:
            from pagos.models import EventoPagoGasto
            EventoPagoGasto.objects.create(gasto=gasto, pagado=True, administrador_id=self.request.user.id)

class GastoDetalle(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = GastoSerializer
    permission_classes = [AdministradorEdificio]
    lookup_url_kwarg = 'gasto_id'
    def get_queryset(self):
        return Gasto.objects.filter(periodo_id=self.kwargs['pk'], periodo__edificio_id=self.request.user.edificio_id, periodo__tecnico=False)
    def perform_update(self, serializer):
        anterior = serializer.instance.pagado
        gasto = serializer.save()
        if gasto.pagado != anterior:
            from pagos.models import EventoPagoGasto
            EventoPagoGasto.objects.create(gasto=gasto, pagado=gasto.pagado, administrador_id=self.request.user.id)
    @transaction.atomic
    def update(self, request, *args, **kwargs):
        bloquear_periodo(request, kwargs['pk'])
        return super().update(request, *args, **kwargs)
    @transaction.atomic
    def destroy(self, request, *args, **kwargs):
        bloquear_periodo(request, kwargs['pk'])
        try:
            return super().destroy(request, *args, **kwargs)
        except ProtectedError:
            raise ValidationError('No se puede eliminar un gasto con historial de pago.')

class Resumen(APIView):
    permission_classes = [AdministradorEdificio]
    def get(self, request, pk):
        periodo = get_object_or_404(PeriodoMensual, pk=pk, edificio_id=request.user.edificio_id, tecnico=False)
        gastos = periodo.gastos.all()
        def suma(qs): return str(qs.aggregate(total=Sum('monto'))['total'] or Decimal('0.00'))
        return Response({'registrados': suma(gastos), 'aprobados': suma(gastos.filter(aprobado=True)),
                         'pagados': suma(gastos.filter(pagado=True)),
                         'categorias': list(gastos.values('categoria').annotate(total=Sum('monto')).order_by('categoria'))})

class Previsualizar(APIView):
    permission_classes = [AdministradorEdificio]
    def get(self, request, pk):
        return Response(prorratear(request.user.edificio_id, pk))

class Generar(APIView):
    permission_classes = [AdministradorEdificio]
    def post(self, request, pk):
        return Response(prorratear(request.user.edificio_id, pk, generar=True), status=201)

class CuotasPeriodo(generics.ListAPIView):
    serializer_class = CuotaSerializer
    permission_classes = [AdministradorEdificio]
    def get_queryset(self):
        periodo = get_object_or_404(PeriodoMensual, pk=self.kwargs['pk'], edificio_id=self.request.user.edificio_id, tecnico=False)
        return periodo.cuotas.select_related('departamento', 'periodo').order_by('departamento__numero', 'departamento__id')

class MisRecibos(generics.ListAPIView):
    serializer_class = CuotaSerializer
    permission_classes = [Residente]
    def get_queryset(self):
        return Cuota.objects.filter(periodo__edificio_id=self.request.user.edificio_id, periodo__tecnico=False,
            departamento_id=self.request.user.departamento_id).select_related('departamento', 'periodo').order_by('-periodo__anio', '-periodo__mes')
