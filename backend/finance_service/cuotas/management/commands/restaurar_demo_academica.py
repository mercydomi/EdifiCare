from datetime import date
from decimal import Decimal
from uuid import UUID

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from cuotas.models import Gasto, PeriodoMensual


class Command(BaseCommand):
    help = 'Restaura únicamente los tres gastos académicos de diciembre de 2026 en desarrollo.'

    def add_arguments(self, parser):
        parser.add_argument('--confirmar-restauracion', action='store_true')

    @transaction.atomic
    def handle(self, *args, **options):
        db = settings.DATABASES['default']
        if not settings.DEBUG or db['HOST'] not in ('localhost', '127.0.0.1', '::1') or db['NAME'] != 'edificare_finance':
            raise CommandError('Solo se permite en desarrollo con PostgreSQL local de EdifiCare.')
        if not options['confirmar_restauracion']:
            raise CommandError('Se requiere --confirmar-restauracion de forma explícita.')
        try:
            periodo = PeriodoMensual.objects.select_for_update().get(edificio_id=UUID(int=1), anio=2026, mes=12)
        except PeriodoMensual.DoesNotExist as exc:
            raise CommandError('No existe el periodo académico esperado; no se creó ni modificó nada.') from exc
        if periodo.estado != PeriodoMensual.Estado.BORRADOR or periodo.cuotas.exists():
            raise CommandError('El periodo debe estar en borrador y no tener cuotas.')
        specs = {'AGUA': '480.00', 'LUZ': '720.00', 'VIGILANCIA': '1800.00'}
        gastos = list(periodo.gastos.select_for_update())
        if any(g.categoria not in specs or g.descripcion != 'Demostración ' + g.categoria for g in gastos):
            raise CommandError('Hay gastos ajenos al escenario académico; no se modificó nada.')
        if len({g.categoria for g in gastos}) != len(gastos) or any(g.eventos_pago.exists() for g in gastos):
            raise CommandError('Hay duplicados o historial de pagos; no se modificó nada.')
        for categoria, monto in specs.items():
            Gasto.objects.update_or_create(periodo=periodo, categoria=categoria,
                descripcion='Demostración ' + categoria,
                defaults={'monto': Decimal(monto), 'fecha_gasto': date(2026, 12, 1),
                          'aprobado': True, 'pagado': False, 'referencia': '',
                          'responsable_id': periodo.administrador_id})
        self.stdout.write('Escenario académico restaurado: BORRADOR, S/ 3,000.00 y cero cuotas.')
