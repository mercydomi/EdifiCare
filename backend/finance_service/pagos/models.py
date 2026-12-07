import uuid
from decimal import Decimal
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q
from django.db.models.functions import Lower
from cuotas.models import Cuota, Gasto
from inmuebles.models import Edificio

class Pago(models.Model):
    class Estado(models.TextChoices):
        PENDIENTE_VALIDACION = 'PENDIENTE_VALIDACION', 'Pendiente de validación'
        VALIDADO = 'VALIDADO', 'Validado'
        RECHAZADO = 'RECHAZADO', 'Rechazado'
    class Medio(models.TextChoices):
        TRANSFERENCIA = 'TRANSFERENCIA', 'Transferencia bancaria'
        DEPOSITO = 'DEPOSITO', 'Depósito bancario'
        YAPE = 'YAPE', 'Yape'
        PLIN = 'PLIN', 'Plin'
        EFECTIVO = 'EFECTIVO', 'Efectivo'
        OTROS = 'OTROS', 'Otros'
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    edificio = models.ForeignKey(Edificio, on_delete=models.PROTECT)
    cuota = models.ForeignKey(Cuota, on_delete=models.PROTECT, related_name='pagos')
    monto = models.DecimalField(max_digits=14, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    fecha_pago = models.DateField()
    medio = models.CharField(max_length=20, choices=Medio.choices)
    codigo_operacion = models.CharField(max_length=120)
    entidad = models.CharField(max_length=120, blank=True)
    comprobante = models.CharField(max_length=250, blank=True)
    estado = models.CharField(max_length=24, choices=Estado.choices, default=Estado.PENDIENTE_VALIDACION)
    registrado_por = models.PositiveBigIntegerField()
    validado_por = models.PositiveBigIntegerField(null=True, blank=True)
    validado_en = models.DateTimeField(null=True, blank=True)
    motivo_rechazo = models.CharField(max_length=500, blank=True)
    creado = models.DateTimeField(auto_now_add=True)
    modificado = models.DateTimeField(auto_now=True)
    class Meta:
        ordering = ['-creado', '-id']
        constraints = [
            models.CheckConstraint(condition=Q(monto__gt=0), name='pago_monto_positivo'),
            models.UniqueConstraint(Lower('codigo_operacion'), 'edificio', name='pago_codigo_edificio_unico'),
        ]

class EventoPagoGasto(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    gasto = models.ForeignKey(Gasto, on_delete=models.PROTECT, related_name='eventos_pago')
    pagado = models.BooleanField()
    administrador_id = models.PositiveBigIntegerField()
    creado = models.DateTimeField(auto_now_add=True)
