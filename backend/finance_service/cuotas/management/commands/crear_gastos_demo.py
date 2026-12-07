from datetime import date
from decimal import Decimal
from uuid import UUID
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from inmuebles.models import Edificio
from cuotas.models import Gasto, PeriodoMensual

class Command(BaseCommand):
    help = 'Prepara un periodo ficticio en borrador sin generar cuotas.'

    @transaction.atomic
    def handle(self, *args, **options):
        try:
            edificio = Edificio.objects.select_for_update().get(pk=UUID(int=1))
        except Edificio.DoesNotExist:
            raise CommandError('Primero ejecute crear_inmuebles_demo.')
        periodo, _ = PeriodoMensual.objects.get_or_create(edificio=edificio, anio=2026, mes=12,
            defaults={'vencimiento': date(2026, 12, 31), 'administrador_id': 1})
        if periodo.estado != PeriodoMensual.Estado.BORRADOR:
            self.stdout.write('El periodo ya no está en borrador; no se alteró.')
            return
        for categoria, monto in [('AGUA', '480.00'), ('LUZ', '720.00'), ('VIGILANCIA', '1800.00')]:
            Gasto.objects.get_or_create(periodo=periodo, categoria=categoria, descripcion='Demostración ' + categoria,
                defaults={'monto': Decimal(monto), 'fecha_gasto': date(2026, 12, 1),
                          'aprobado': True, 'pagado': False, 'responsable_id': 1})
        self.stdout.write('Periodo de demostración preparado en borrador.')
