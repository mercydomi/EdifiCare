import uuid
from django.contrib.postgres.constraints import ExclusionConstraint
from django.contrib.postgres.fields import DateTimeRangeField, RangeOperators
from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal
from django.db.models import F, Func, Q, Value
from django.db.models.functions import Lower

class AreaComun(models.Model):
    class Tipo(models.TextChoices):
        SALON = 'SALON', 'Salón'
        PARRILLA = 'PARRILLA', 'Parrilla'
        JARDIN = 'JARDIN', 'Jardín'
        OTRO = 'OTRO', 'Otro'
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    edificio_id = models.UUIDField(db_index=True)
    nombre = models.CharField(max_length=150)
    tipo = models.CharField(max_length=20, choices=Tipo.choices)
    descripcion = models.TextField(blank=True)
    capacidad = models.PositiveIntegerField()
    apertura = models.TimeField()
    cierre = models.TimeField()
    duracion_maxima_minutos = models.PositiveIntegerField()
    reglamento = models.TextField(blank=True)
    tarifa = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"), validators=[MinValueValidator(Decimal("0.00"))])
    activo = models.BooleanField(default=True)
    creado = models.DateTimeField(auto_now_add=True)
    modificado = models.DateTimeField(auto_now=True)
    class Meta:
        ordering = ['nombre', 'id']
        constraints = [
            models.UniqueConstraint(Lower('nombre'), 'edificio_id', name='area_nombre_edificio_unico'),
            models.CheckConstraint(condition=Q(capacidad__gt=0), name='area_capacidad_positiva'),
            models.CheckConstraint(condition=Q(tarifa__gte=0), name='area_tarifa_no_negativa'),
            models.CheckConstraint(condition=Q(duracion_maxima_minutos__gt=0), name='area_duracion_positiva'),
            models.CheckConstraint(condition=Q(apertura__lt=F('cierre')), name='area_horario_valido'),
        ]

class Reserva(models.Model):
    class Estado(models.TextChoices):
        PENDIENTE = 'PENDIENTE', 'Pendiente'
        CONFIRMADA = 'CONFIRMADA', 'Confirmada'
        RECHAZADA = 'RECHAZADA', 'Rechazada'
        CANCELADA = 'CANCELADA', 'Cancelada'
        FINALIZADA = 'FINALIZADA', 'Finalizada'
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    area = models.ForeignKey(AreaComun, on_delete=models.PROTECT, related_name='reservas')
    departamento_id = models.UUIDField()
    usuario_id = models.PositiveBigIntegerField()
    inicio = models.DateTimeField()
    fin = models.DateTimeField()
    motivo = models.CharField(max_length=250)
    asistentes = models.PositiveIntegerField()
    tarifa_aplicada = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(Decimal("0.00"))])
    estado = models.CharField(max_length=15, choices=Estado.choices, default=Estado.PENDIENTE)
    administrador_id = models.PositiveBigIntegerField(null=True, blank=True)
    motivo_resolucion = models.CharField(max_length=500, blank=True)
    creado = models.DateTimeField(auto_now_add=True)
    modificado = models.DateTimeField(auto_now=True)
    class Meta:
        ordering = ['-inicio', 'id']
        constraints = [
            models.CheckConstraint(condition=Q(inicio__lt=F('fin')), name='reserva_inicio_antes_fin'),
            models.CheckConstraint(condition=Q(asistentes__gt=0), name='reserva_asistentes_positivos'),
            models.CheckConstraint(condition=Q(tarifa_aplicada__isnull=True) | Q(tarifa_aplicada__gte=0), name='reserva_tarifa_no_negativa'),
            models.UniqueConstraint(fields=['area','usuario_id','inicio','fin'], condition=Q(estado__in=['PENDIENTE','CONFIRMADA']), name='reserva_solicitud_unica'),
            ExclusionConstraint(name='reserva_confirmada_sin_solape', expressions=[
                ('area', RangeOperators.EQUAL),
                (Func(F('inicio'), F('fin'), Value('[)'), function='TSTZRANGE', output_field=DateTimeRangeField()), RangeOperators.OVERLAPS),
            ], condition=Q(estado='CONFIRMADA')),
        ]

class EventoReserva(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    reserva = models.ForeignKey(Reserva, on_delete=models.PROTECT, related_name='eventos')
    accion = models.CharField(max_length=20)
    actor_id = models.PositiveBigIntegerField()
    rol = models.CharField(max_length=20)
    motivo = models.CharField(max_length=500, blank=True)
    creado = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ['creado', 'id']

class Comunicado(models.Model):
    class Categoria(models.TextChoices):
        GENERAL='GENERAL','General'
        MANTENIMIENTO='MANTENIMIENTO','Mantenimiento'
        SEGURIDAD='SEGURIDAD','Seguridad'
        REUNION='REUNION','Reunión'
        SERVICIOS='SERVICIOS','Servicios'
        EMERGENCIA='EMERGENCIA','Emergencia'
    class Prioridad(models.TextChoices):
        NORMAL='NORMAL','Normal'
        IMPORTANTE='IMPORTANTE','Importante'
        URGENTE='URGENTE','Urgente'
    class Estado(models.TextChoices):
        BORRADOR='BORRADOR','Borrador'
        PUBLICADO='PUBLICADO','Publicado'
        ARCHIVADO='ARCHIVADO','Archivado'
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    edificio_id = models.UUIDField(db_index=True)
    titulo = models.CharField(max_length=200)
    contenido = models.TextField()
    categoria = models.CharField(max_length=20, choices=Categoria.choices)
    prioridad = models.CharField(max_length=15, choices=Prioridad.choices, default=Prioridad.NORMAL)
    estado = models.CharField(max_length=15, choices=Estado.choices, default=Estado.BORRADOR)
    autor_id = models.PositiveBigIntegerField()
    creado = models.DateTimeField(auto_now_add=True)
    publicado = models.DateTimeField(null=True, blank=True)
    vigente_hasta = models.DateTimeField(null=True, blank=True)
    modificado = models.DateTimeField(auto_now=True)
    class Meta:
        ordering = ['-creado', 'id']


class ServicioAdicional(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    edificio_id = models.UUIDField(db_index=True)
    nombre = models.CharField(max_length=150)
    descripcion = models.TextField(blank=True)
    tarifa = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    unidad = models.CharField(max_length=12, choices=[('SERVICIO','Por servicio'),('MES','Por mes')], default='SERVICIO')
    activo = models.BooleanField(default=True)
    class Meta:
        ordering = ['nombre']
        constraints = [models.UniqueConstraint(fields=['edificio_id','nombre'], name='servicio_nombre_edificio_unico'), models.CheckConstraint(condition=Q(tarifa__gt=0), name='servicio_tarifa_positiva')]

class SolicitudServicio(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    servicio = models.ForeignKey(ServicioAdicional, on_delete=models.PROTECT, related_name='solicitudes')
    usuario_id = models.PositiveBigIntegerField()
    departamento_id = models.UUIDField()
    fecha = models.DateField()
    detalle = models.CharField(max_length=500, blank=True)
    tarifa_aplicada = models.DecimalField(max_digits=10, decimal_places=2)
    unidad_aplicada = models.CharField(max_length=12)
    estado = models.CharField(max_length=15, choices=[(x,x) for x in ['PENDIENTE','APROBADA','RECHAZADA','CANCELADA','FINALIZADA']], default='PENDIENTE')
    motivo = models.CharField(max_length=500, blank=True)
    administrador_id = models.PositiveBigIntegerField(null=True, blank=True)
    creado = models.DateTimeField(auto_now_add=True)
    modificado = models.DateTimeField(auto_now=True)
    class Meta:
        ordering = ['-creado','id']
        constraints = [models.UniqueConstraint(fields=['servicio','usuario_id','fecha'], condition=Q(estado__in=['PENDIENTE','APROBADA']), name='solicitud_servicio_activa_unica')]
