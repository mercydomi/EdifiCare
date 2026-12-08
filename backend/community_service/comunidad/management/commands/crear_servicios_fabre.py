from uuid import uuid5, NAMESPACE_URL
from decimal import Decimal
from django.core.management.base import BaseCommand
from comunidad.models import ServicioAdicional

class Command(BaseCommand):
    help='Crea catálogo académico sin sobrescribir tarifas existentes.'
    def add_arguments(self, parser):
        parser.add_argument('--brindizi', required=True)
        parser.add_argument('--wabi', required=True)
    def handle(self,*args,**options):
        from uuid import UUID
        for clave in ('brindizi','wabi'):
            edificio=UUID(options[clave])
            if clave=='wabi': servicios.append(('Paseo de mascotas','Paseo individual programado','10','SERVICIO'))
            for nombre,descripcion,tarifa,unidad in servicios:
                ServicioAdicional.objects.get_or_create(edificio_id=edificio,nombre=nombre,defaults=dict(descripcion=descripcion,tarifa=Decimal(tarifa),unidad=unidad))
        self.stdout.write(self.style.SUCCESS('Catálogo académico creado.'))
