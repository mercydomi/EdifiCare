from decimal import Decimal
from uuid import uuid5, NAMESPACE_URL
from django.core.management.base import BaseCommand
from django.db import transaction
from comunidad.models import AreaComun

class Command(BaseCommand):
    help = 'Configura tarifas iniciales de las areas academicas Fabre.'

    def add_arguments(self, parser):
        parser.add_argument('--force', action='store_true', help='Autoriza modificar tarifas existentes.')

    @transaction.atomic
    def handle(self, *args, **options):
        for edificio, claves in [('brindizi', [('parrilla', 25), ('sala', 20)]), ('wabi-sabi', [('parrilla', 25), ('salon', 20)])]:
            for clave, monto in claves:
                pk = uuid5(NAMESPACE_URL, f'edificare-fabre:{edificio}-area-{clave}')
                if not options['force']:
                    self.stdout.write(f'{edificio} / {clave}: sin cambios (use --force para actualizar).')
                    continue
                cantidad = AreaComun.objects.filter(pk=pk).update(tarifa=Decimal(monto))
                self.stdout.write(f'{edificio} / {clave}: {cantidad} actualizada(s)')
