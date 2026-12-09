import uuid
from decimal import Decimal
import django.core.validators
import django.db.models.deletion
from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies=[('comunidad','0004_fabre_tarifas')]
    operations=[
        migrations.CreateModel(name='ServicioAdicional',fields=[
            ('id',models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False,serialize=False)),
            ('edificio_id',models.UUIDField(db_index=True)),
            ('nombre',models.CharField(max_length=150)),('descripcion',models.TextField(blank=True)),
            ('tarifa',models.DecimalField(max_digits=10,decimal_places=2,validators=[django.core.validators.MinValueValidator(Decimal('0.01'))])),
            ('unidad',models.CharField(max_length=12,choices=[('SERVICIO','Por servicio'),('MES','Por mes')],default='SERVICIO')),
            ('activo',models.BooleanField(default=True))],options={'ordering':['nombre'],'constraints':[models.UniqueConstraint(fields=['edificio_id','nombre'],name='servicio_nombre_edificio_unico'),models.CheckConstraint(condition=models.Q(tarifa__gt=0),name='servicio_tarifa_positiva')]}),
        migrations.CreateModel(name='SolicitudServicio',fields=[
            ('id',models.UUIDField(primary_key=True,default=uuid.uuid4,editable=False,serialize=False)),
            ('usuario_id',models.PositiveBigIntegerField()),('departamento_id',models.UUIDField()),('fecha',models.DateField()),
            ('detalle',models.CharField(max_length=500,blank=True)),('tarifa_aplicada',models.DecimalField(max_digits=10,decimal_places=2)),
            ('unidad_aplicada',models.CharField(max_length=12)),('estado',models.CharField(max_length=15,choices=[(x,x) for x in ['PENDIENTE','APROBADA','RECHAZADA','CANCELADA','FINALIZADA']],default='PENDIENTE')),
            ('motivo',models.CharField(max_length=500,blank=True)),('administrador_id',models.PositiveBigIntegerField(null=True,blank=True)),
            ('creado',models.DateTimeField(auto_now_add=True)),('modificado',models.DateTimeField(auto_now=True)),
            ('servicio',models.ForeignKey(on_delete=django.db.models.deletion.PROTECT,related_name='solicitudes',to='comunidad.servicioadicional'))],options={'ordering':['-creado','id'],'constraints':[models.UniqueConstraint(fields=['servicio','usuario_id','fecha'],condition=models.Q(estado__in=['PENDIENTE','APROBADA']),name='solicitud_servicio_activa_unica')]}),
    ]
