from decimal import Decimal
from uuid import uuid5, NAMESPACE_URL
from django.core.management.base import BaseCommand
from django.db import transaction
from comunidad.models import AreaComun

class Command(BaseCommand):
    help = 'Configura tarifas iniciales de las areas academicas Fabre.'

    @transaction.atomic
    def handle(self, *args, **options):
        for edificio, claves in [('brindizi', [('parrilla', 25), ('sala', 20)]), ('wabi-sabi', [('parrilla', 25), ('salon', 20)])]:
            for clave, monto in claves:
                pk = uuid5(NAMESPACE_URL, f'edificare-fabre:{edificio}-area-{clave}')
                cantidad = AreaComun.objects.filter(pk=pk, tarifa=0).update(tarifa=Decimal(monto))
                self.stdout.write(f'{edificio} / {clave}: {cantidad} actualizada(s)')
