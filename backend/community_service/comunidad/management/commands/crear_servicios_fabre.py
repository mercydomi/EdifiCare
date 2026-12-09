from decimal import Decimal
from uuid import UUID

from django.core.management.base import BaseCommand

from comunidad.models import ServicioAdicional


SERVICIOS = {
    'brindizi': (
        ('Limpieza de departamento', 'Limpieza programada del departamento.', '35', 'SERVICIO'),
        ('Mantenimiento menor', 'Atención para reparaciones menores.', '45', 'SERVICIO'),
    ),
    'wabi': (
        ('Limpieza de departamento', 'Limpieza programada del departamento.', '35', 'SERVICIO'),
        ('Mantenimiento menor', 'Atención para reparaciones menores.', '45', 'SERVICIO'),
        ('Paseo de mascotas', 'Paseo individual programado.', '10', 'SERVICIO'),
    ),
}


class Command(BaseCommand):
    help = 'Crea el catálogo académico Fabre sin sobrescribir servicios existentes.'

    def add_arguments(self, parser):
        parser.add_argument('--brindizi', required=True)
        parser.add_argument('--wabi', required=True)

    def handle(self, *args, **options):
        creados = existentes = 0
        for clave, servicios in SERVICIOS.items():
            edificio = UUID(options[clave])
            for nombre, descripcion, tarifa, unidad in servicios:
                _, creado = ServicioAdicional.objects.get_or_create(
                    edificio_id=edificio,
                    nombre=nombre,
                    defaults={
                        'descripcion': descripcion,
                        'tarifa': Decimal(tarifa),
                        'unidad': unidad,
                    },
                )
                creados += creado
                existentes += not creado
        self.stdout.write(self.style.SUCCESS(
            f'Catálogo académico creado: {creados} nuevos, {existentes} existentes sin cambios.'
        ))
