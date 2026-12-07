from decimal import Decimal
from uuid import UUID
from django.db import IntegrityError, transaction
from django.db.models import Q, Sum
from django.shortcuts import get_object_or_404
from rest_framework import generics
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView
from seguridad.permisos import AdministradorEdificio, UsuarioAutenticado
from inmuebles.models import Edificio
from inmuebles.views import Paginacion
from cuotas.models import Cuota, Gasto, PeriodoMensual
from .models import EventoPagoGasto, Pago
from .serializers import PagoSerializer
from .servicios import decidir_pago, total_validado

def pagos_autorizados(user):
    qs = Pago.objects.filter(edificio_id=user.edificio_id, cuota__periodo__tecnico=False).select_related('cuota__departamento', 'cuota__periodo')
    return qs if user.rol == 'ADMIN_EDIFICIO' else qs.filter(cuota__departamento_id=user.departamento_id)

def cuota_autorizada(user, pk):
    qs = Cuota.objects.filter(periodo__edificio_id=user.edificio_id, periodo__tecnico=False)
    if user.rol != 'ADMIN_EDIFICIO':
        qs = qs.filter(departamento_id=user.departamento_id)
    return get_object_or_404(qs, pk=pk)

class Pagos(generics.ListCreateAPIView):
    serializer_class = PagoSerializer
    permission_classes = [UsuarioAutenticado]
    pagination_class = Paginacion
    def get_queryset(self):
        qs = pagos_autorizados(self.request.user)
        for parametro, campo in [('periodo', 'cuota__periodo_id'), ('departamento', 'cuota__departamento_id')]:
            valor = self.request.query_params.get(parametro)
            if valor:
                try:
                    qs = qs.filter(**{campo: UUID(valor)})
                except ValueError:
                    raise ValidationError({parametro: 'Identificador inválido.'})
        estado = self.request.query_params.get('estado')
        if estado:
            qs = qs.filter(estado=estado)
        search = self.request.query_params.get('search', '').strip()
        if search:
            qs = qs.filter(Q(cuota__departamento__numero__icontains=search) | Q(codigo_operacion__icontains=search))
        return qs
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        cuota_recibida = serializer.validated_data['cuota']
        try:
            with transaction.atomic():
                Edificio.objects.select_for_update().get(pk=request.user.edificio_id)
                cuota = cuota_autorizada(request.user, cuota_recibida.pk)
                cuota = Cuota.objects.select_for_update().get(pk=cuota.pk)
                if cuota.estado == 'PAGADA' or serializer.validated_data['monto'] > cuota.monto - total_validado(cuota):
                    raise ValidationError('El pago supera el saldo pendiente.')
                serializer.save(edificio_id=request.user.edificio_id, cuota=cuota, registrado_por=request.user.id)
        except IntegrityError:
            raise ValidationError({'codigo_operacion': 'Ya existe una operación con ese código en el edificio.'})
        return Response(serializer.data, status=201)

class PagoDetalle(generics.RetrieveAPIView):
    serializer_class = PagoSerializer
    permission_classes = [UsuarioAutenticado]
    def get_queryset(self):
        return pagos_autorizados(self.request.user)

class ValidarPago(APIView):
    permission_classes = [AdministradorEdificio]
    def post(self, request, pk):
        return Response(PagoSerializer(decidir_pago(request.user.edificio_id, pk, request.user.id, 'VALIDADO')).data)

class RechazarPago(APIView):
    permission_classes = [AdministradorEdificio]
    def post(self, request, pk):
        return Response(PagoSerializer(decidir_pago(request.user.edificio_id, pk, request.user.id, 'RECHAZADO', request.data.get('motivo', ''))).data)

class HistorialCuota(APIView):
    permission_classes = [UsuarioAutenticado]
    def get(self, request, pk):
        cuota = cuota_autorizada(request.user, pk)
        pagado = total_validado(cuota)
        return Response({'monto': str(cuota.monto), 'pagado': str(pagado), 'saldo': str(cuota.monto - pagado),
                         'pagos': PagoSerializer(pagos_autorizados(request.user).filter(cuota=cuota), many=True).data})

def balance(periodo):
    gastos = periodo.gastos.all()
    cuotas = periodo.cuotas.all()
    pagos = Pago.objects.filter(cuota__periodo=periodo)
    def suma(qs, campo):
        return qs.aggregate(total=Sum(campo))['total'] or Decimal('0.00')
    emitido = suma(cuotas, 'monto')
    ingresos = suma(pagos.filter(estado=Pago.Estado.VALIDADO), 'monto')
    egresos = suma(gastos.filter(pagado=True), 'monto')
    return {'gastos_registrados': str(suma(gastos, 'monto')), 'gastos_aprobados': str(suma(gastos.filter(aprobado=True), 'monto')),
            'cuotas_emitidas': str(emitido), 'ingresos_validados': str(ingresos),
            'pagos_pendientes': str(suma(pagos.filter(estado=Pago.Estado.PENDIENTE_VALIDACION), 'monto')),
            'cuentas_pendientes': str(emitido - ingresos), 'egresos_pagados': str(egresos),
            'saldo_caja_periodo': str(ingresos - egresos),
            'porcentaje_recaudacion': str((ingresos * 100 / emitido).quantize(Decimal('0.01')) if emitido else Decimal('0.00')),
            'departamentos_pagados': cuotas.filter(estado='PAGADA').count(),
            'departamentos_parciales': cuotas.filter(estado='PARCIAL').count(),
            'departamentos_pendientes': cuotas.filter(estado='PENDIENTE').count(),
            'categorias': list(gastos.values('categoria').annotate(total=Sum('monto')).order_by('categoria'))}

class BalancePeriodo(APIView):
    permission_classes = [UsuarioAutenticado]
    def get(self, request, pk):
        periodo = get_object_or_404(PeriodoMensual, pk=pk, edificio_id=request.user.edificio_id, tecnico=False)
        return Response(balance(periodo))

class BalanceEdificio(APIView):
    permission_classes = [UsuarioAutenticado]
    def get(self, request):
        periodos = PeriodoMensual.objects.filter(edificio_id=request.user.edificio_id, tecnico=False)
        return Response([{'id': str(p.id), 'anio': p.anio, 'mes': p.mes, 'estado': p.estado, 'balance': balance(p)} for p in periodos])

class Recaudacion(APIView):
    permission_classes = [AdministradorEdificio]
    def get(self, request, pk):
        periodo = get_object_or_404(PeriodoMensual, pk=pk, edificio_id=request.user.edificio_id, tecnico=False)
        cuotas = periodo.cuotas.select_related('departamento').order_by('departamento__numero')
        return Response([{'cuota': str(c.id), 'departamento': c.departamento.numero, 'monto': str(c.monto),
                          'pagado': str(total_validado(c)), 'saldo': str(c.monto - total_validado(c)), 'estado': c.estado} for c in cuotas])

class PagoGasto(APIView):
    permission_classes = [AdministradorEdificio]
    @transaction.atomic
    def post(self, request, pk, gasto_id):
        pagado = request.data.get('pagado')
        if not isinstance(pagado, bool):
            raise ValidationError({'pagado': 'Debe ser verdadero o falso.'})
        Edificio.objects.select_for_update().get(pk=request.user.edificio_id)
        periodo = get_object_or_404(PeriodoMensual.objects.select_for_update(), pk=pk, edificio_id=request.user.edificio_id, tecnico=False)
        if periodo.estado == 'CERRADO':
            raise ValidationError('El periodo está cerrado.')
        gasto = get_object_or_404(Gasto.objects.select_for_update(), pk=gasto_id, periodo=periodo)
        if gasto.pagado != pagado:
            EventoPagoGasto.objects.create(gasto=gasto, pagado=pagado, administrador_id=request.user.id)
        gasto.pagado = pagado
        gasto.save(update_fields=['pagado'])
        return Response({'id': str(gasto.id), 'pagado': gasto.pagado})
