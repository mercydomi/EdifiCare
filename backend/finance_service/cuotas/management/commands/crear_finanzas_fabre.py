
from calendar import monthrange
from datetime import date
from decimal import Decimal
from uuid import uuid5, NAMESPACE_URL

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from inmuebles.models import Edificio
from cuotas.models import PeriodoMensual, Gasto


def identificador(clave):
    return uuid5(NAMESPACE_URL, f'edificare-fabre:{clave}')


GASTOS_MENSUALES = {
    'brindizi': [
        ('VIGILANCIA', 'Seguridad compartida y monitoreo', 1200),
        ('LIMPIEZA', 'Limpieza de áreas comunes', 600),
        ('LUZ', 'Electricidad de áreas comunes', 240),
        ('AGUA', 'Agua de áreas comunes', 120),
        ('OTROS', 'Administración residencial', 400),
        ('LIMPIEZA', 'Insumos de limpieza', 80),
        ('MANTENIMIENTO', 'Mantenimiento de jardines', 80),
    ],

    'wabi-sabi': [
        ('VIGILANCIA', 'Seguridad compartida y monitoreo', 1400),
        ('LIMPIEZA', 'Limpieza de áreas comunes', 800),
        ('LUZ', 'Electricidad de áreas comunes', 320),
        ('AGUA', 'Agua de áreas comunes', 160),
        ('OTROS', 'Administración residencial', 500),
        ('LIMPIEZA', 'Insumos de limpieza', 100),
    ],
}


# Categoría, descripción, mes, costo Brindizi, costo Wabi Sabi

PERIODICOS = [
    ('MANTENIMIENTO', 'Mantenimiento de cámaras', 7, 320, 400),
    ('MANTENIMIENTO', 'Mantenimiento de bomba de agua', 8, 400, 500),
    ('ASCENSOR', 'Mantenimiento preventivo de ascensor', 9, 720, 800),
    ('MANTENIMIENTO', 'Limpieza de tanque de agua', 10, 400, 500),
    ('MANTENIMIENTO', 'Fumigación de áreas comunes', 11, 240, 300),
    ('ASCENSOR', 'Mantenimiento preventivo de ascensor', 12, 720, 800),
    ('MANTENIMIENTO', 'Recarga de extintores', 12, 240, 300),
]


class Command(BaseCommand):

    help = 'Genera gastos residenciales simulados para Fabre.'

    def add_arguments(self, parser):
        parser.add_argument('--admin-brindizi', type=int, required=True)
        parser.add_argument('--admin-wabi', type=int, required=True)
        parser.add_argument('--force', action='store_true', help='Autoriza actualizar gastos Fabre existentes.')

    @transaction.atomic
    def handle(self, *args, **options):

        administradores = {
            'brindizi': options['admin_brindizi'],
            'wabi-sabi': options['admin_wabi'],
        }

        for clave, gastos_base in GASTOS_MENSUALES.items():

            try:
                edificio = Edificio.objects.get(
                    pk=identificador(clave)
                )
            except Edificio.DoesNotExist:
                raise CommandError(
                    'Primero ejecute crear_inmuebles_fabre.'
                )

            administrador = administradores[clave]

            for mes in range(7, 13):

                periodo, _ = PeriodoMensual.objects.get_or_create(
                    edificio=edificio,
                    anio=2026,
                    mes=mes,
                    defaults={
                        'vencimiento': date(
                            2026, mes, monthrange(2026, mes)[1]
                        ),
                        'administrador_id': administrador,
                    }
                )

                if periodo.estado != 'BORRADOR':
                    self.stdout.write(
                        f'{edificio.nombre} {mes}: '
                        'periodo emitido, sin cambios.'
                    )
                    continue

                gastos = list(gastos_base)

                for categoria, descripcion, mes_gasto, costo_b, costo_w in PERIODICOS:

                    if mes == mes_gasto:
                        monto = (
                            costo_b if clave == 'brindizi'
                            else costo_w
                        )
                        gastos.append(
                            (categoria, descripcion, monto)
                        )

                total = Decimal('0.00')

                for indice, (categoria, descripcion, monto) in enumerate(gastos):

                    monto = Decimal(str(monto))
                    total += monto

                    referencia = (
                        f'FABRE-{clave.upper()}-'
                        f'2026{mes:02d}-{indice+1:02d}'
                    )

                    metodo_gasto = Gasto.objects.update_or_create if options['force'] else Gasto.objects.get_or_create
                    metodo_gasto(
                        id=identificador(referencia),
                        defaults={
                            'periodo': periodo,
                            'categoria': categoria,
                            'descripcion': descripcion,
                            'monto': monto,
                            'fecha_gasto': date(2026, mes, 5),
                            'referencia': referencia,
                            'aprobado': True,
                            'pagado': False,
                            'responsable_id': administrador,
                        }
                    )

                self.stdout.write(
                    f'{edificio.nombre} | '
                    f'{mes:02d}/2026 | S/ {total:.2f}'
                )

        self.stdout.write(
            self.style.SUCCESS('Periodos y gastos registrados.')
        )
