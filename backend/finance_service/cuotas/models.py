import uuid
from decimal import Decimal
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.db.models import Q
from inmuebles.models import Departamento, Edificio

class PeriodoMensual(models.Model):
    class Estado(models.TextChoices):
        BORRADOR = 'BORRADOR', 'Borrador'
        GENERADO = 'GENERADO', 'Generado'
        CERRADO = 'CERRADO', 'Cerrado'
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    edificio = models.ForeignKey(Edificio, on_delete=models.PROTECT, related_name='periodos')
    anio = models.PositiveSmallIntegerField(validators=[MinValueValidator(2000), MaxValueValidator(9999)])
    mes = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(12)])
    vencimiento = models.DateField()
    estado = models.CharField(max_length=10, choices=Estado.choices, default=Estado.BORRADOR)
    creado = models.DateTimeField(auto_now_add=True)
    generado = models.DateTimeField(null=True, blank=True)
    administrador_id = models.PositiveBigIntegerField()
    tecnico = models.BooleanField(default=False)

    class Meta:
        ordering = ['-anio', '-mes']
        constraints = [
            models.UniqueConstraint(fields=['edificio', 'anio', 'mes'], name='periodo_edificio_mes_unico'),
            models.CheckConstraint(condition=Q(mes__gte=1, mes__lte=12), name='periodo_mes_valido'),
            models.CheckConstraint(condition=Q(anio__gte=2000, anio__lte=9999), name='periodo_anio_valido'),
        ]

class Gasto(models.Model):
    class Categoria(models.TextChoices):
        AGUA = 'AGUA', 'Agua'
        LUZ = 'LUZ', 'Luz'
        VIGILANCIA = 'VIGILANCIA', 'Vigilancia'
        LIMPIEZA = 'LIMPIEZA', 'Limpieza'
        ASCENSOR = 'ASCENSOR', 'Ascensor'
        MANTENIMIENTO = 'MANTENIMIENTO', 'Mantenimiento'
        OTROS = 'OTROS', 'Otros'
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    periodo = models.ForeignKey(PeriodoMensual, on_delete=models.PROTECT, related_name='gastos')
    categoria = models.CharField(max_length=20, choices=Categoria.choices)
    descripcion = models.CharField(max_length=250)
    monto = models.DecimalField(max_digits=14, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    fecha_gasto = models.DateField()
    referencia = models.CharField(max_length=150, blank=True)
    aprobado = models.BooleanField(default=False)
    pagado = models.BooleanField(default=False)
    registrado = models.DateTimeField(auto_now_add=True)
    responsable_id = models.PositiveBigIntegerField()

    class Meta:
        ordering = ['-fecha_gasto', 'id']
        constraints = [models.CheckConstraint(condition=Q(monto__gt=0), name='gasto_monto_positivo')]

class Cuota(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    periodo = models.ForeignKey(PeriodoMensual, on_delete=models.PROTECT, related_name='cuotas')
    departamento = models.ForeignKey(Departamento, on_delete=models.PROTECT, related_name='cuotas')
    coeficiente_aplicado = models.DecimalField(max_digits=7, decimal_places=4)
    monto = models.DecimalField(max_digits=14, decimal_places=2)
    emitido = models.DateTimeField(auto_now_add=True)
    vencimiento = models.DateField()
    estado = models.CharField(max_length=12, default='PENDIENTE')
    recibo = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['periodo', 'departamento'], name='cuota_periodo_departamento_unica'),
            models.CheckConstraint(condition=Q(monto__gte=0), name='cuota_monto_no_negativo'),
        ]
