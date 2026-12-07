from decimal import Decimal
from uuid import UUID
from django.core.management.base import BaseCommand
from django.db import transaction
from inmuebles.models import Edificio, Departamento

class Command(BaseCommand):
    help = 'Crea edificios ficticios sin modificar registros existentes.'

    @transaction.atomic
    def handle(self, *args, **options):
        principal, _ = Edificio.objects.get_or_create(id=UUID(int=1), defaults={
            'nombre': 'Residencial Los Álamos', 'direccion': 'Jr. Los Álamos 145',
            'departamento_geografico': 'Junín', 'provincia': 'Huancayo', 'distrito': 'Huancayo', 'pisos': 5})
        otro, _ = Edificio.objects.get_or_create(id=UUID(int=2), defaults={
            'nombre': 'Residencial El Mantaro', 'direccion': 'Jr. El Mantaro 250',
            'departamento_geografico': 'Junín', 'provincia': 'Huancayo', 'distrito': 'Huancayo', 'pisos': 5})
        for piso in range(1, 6):
            for terminacion in (1, 2):
                numero = piso * 100 + terminacion
                identificador = numero if numero in (101, 102) else 10000 + numero
                Departamento.objects.get_or_create(id=UUID(int=identificador), defaults={
                    'edificio': principal, 'numero': str(numero), 'piso': piso,
                    'area': Decimal('80.00'), 'coeficiente': Decimal('10.0000')})
        Departamento.objects.get_or_create(id=UUID(int=201), defaults={
            'edificio': otro, 'numero': '201', 'piso': 2, 'area': Decimal('80.00'), 'coeficiente': Decimal('100.0000')})
        self.stdout.write('Datos ficticios comprobados; registros existentes conservados.')
