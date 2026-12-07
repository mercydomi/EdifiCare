import uuid
from decimal import Decimal
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.db.models import Q
from django.db.models.functions import Lower

class Edificio(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nombre = models.CharField(max_length=150)
    direccion = models.CharField(max_length=250)
    departamento_geografico = models.CharField(max_length=100)
    provincia = models.CharField(max_length=100)
    distrito = models.CharField(max_length=100)
    pisos = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])
    activo = models.BooleanField(default=True)
    creado = models.DateTimeField(auto_now_add=True)
    modificado = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [models.CheckConstraint(condition=Q(pisos__gte=1), name='edificio_pisos_positivos')]

class Departamento(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    edificio = models.ForeignKey(Edificio, on_delete=models.PROTECT, related_name='departamentos')
    numero = models.CharField(max_length=20)
    piso = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])
    area = models.DecimalField(max_digits=9, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    coeficiente = models.DecimalField(max_digits=7, decimal_places=4, validators=[MinValueValidator(Decimal('0.0001')), MaxValueValidator(Decimal('100'))])
    activo = models.BooleanField(default=True)
    creado = models.DateTimeField(auto_now_add=True)
    modificado = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['numero', 'id']
        constraints = [
            models.UniqueConstraint(Lower('numero'), 'edificio', name='departamento_numero_edificio_unico'),
            models.CheckConstraint(condition=Q(area__gt=0), name='departamento_area_positiva'),
            models.CheckConstraint(condition=Q(coeficiente__gt=0, coeficiente__lte=100), name='departamento_coeficiente_valido'),
            models.CheckConstraint(condition=Q(piso__gte=1), name='departamento_piso_positivo'),
        ]
