
from datetime import date
from decimal import Decimal, ROUND_DOWN
from uuid import uuid5, NAMESPACE_URL

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from inmuebles.models import Edificio
from cuotas.models import PeriodoMensual
from cuotas.servicios import prorratear
from pagos.models import Pago, EventoPagoGasto
from pagos.servicios import decidir_pago, total_validado


def identificador(clave):
    return uuid5(NAMESPACE_URL, f'edificare-fabre:{clave}')


MEDIOS = [
    'YAPE',
    'PLIN',
    'TRANSFERENCIA',
    'DEPOSITO',
    'EFECTIVO',
]

RECAUDACION = {
    7: Decimal('1.00'),
    8: Decimal('1.00'),
    9: Decimal('0.97'),
    10: Decimal('0.95'),
    11: Decimal('0.90'),
    12: Decimal('0.65'),
}


class Command(BaseCommand):

    help = 'Completa cuotas y pagos simulados de Fabre.'

    @transaction.atomic
    def handle(self, *args, **options):

        hoy = timezone.localdate()
        cantidad_cuotas = 0
        cantidad_pagos = 0

        for clave in ['brindizi', 'wabi-sabi']:

            try:
                edificio = Edificio.objects.get(
                    pk=identificador(clave)
                )
            except Edificio.DoesNotExist:
                raise CommandError(
                    'Primero ejecute crear_inmuebles_fabre.'
                )

            periodos = PeriodoMensual.objects.filter(
                edificio=edificio,
                anio=2026,
                mes__gte=7,
                mes__lte=12,
                tecnico=False
            ).order_by('mes')

            if periodos.count() != 6:
                raise CommandError(
                    f'Faltan periodos de {edificio.nombre}. '
                    'Ejecute crear_finanzas_fabre.'
                )

            for periodo in periodos:

                if periodo.estado == 'CERRADO':
                    continue

                if date(periodo.anio, periodo.mes, 1) > hoy:
                    continue

                administrador = periodo.administrador_id

                if periodo.estado == 'BORRADOR':

                    resultado = prorratear(
                        edificio.id,
                        periodo.id,
                        generar=True
                    )

                    cantidad_cuotas += len(
                        resultado['departamentos']
                    )

                    periodo.refresh_from_db()

                cuotas = list(
                    periodo.cuotas.select_related(
                        'departamento'
                    ).order_by('departamento__numero')
                )

                if not cuotas:
                    continue

                # Conservar periodos que ya contienen pagos.

                if Pago.objects.filter(
                    cuota__periodo=periodo
                ).exists():
                    self.stdout.write(
                        f'{edificio.nombre} {periodo.mes}: '
                        'pagos existentes conservados.'
                    )
                    continue

                total = sum(
                    (c.monto for c in cuotas),
                    Decimal('0.00')
                )

                objetivo = (
                    total * RECAUDACION[periodo.mes]
                ).quantize(
                    Decimal('0.01'),
                    rounding=ROUND_DOWN
                )

                restante = objetivo

                # Rotar el orden de los departamentos
                # para no asignar siempre las deudas
                # a las mismas unidades.

                desplazamiento = periodo.mes % len(cuotas)

                cuotas = (
                    cuotas[desplazamiento:]
                    + cuotas[:desplazamiento]
                )

                for indice, cuota in enumerate(cuotas):

                    if restante <= 0:
                        break

                    monto = min(cuota.monto, restante)

                    if monto <= 0:
                        continue

                    dia_pago = 5 + (indice % 20)

                    fecha_pago = min(
                        date(
                            periodo.anio,
                            periodo.mes,
                            dia_pago
                        ),
                        hoy
                    )

                    medio = MEDIOS[indice % len(MEDIOS)]

                    codigo = (
                        f'SIM-FABRE-{clave.upper()}-'
                        f'{periodo.anio}{periodo.mes:02d}-'
                        f'{cuota.departamento.numero}'
                    )

                    pago = Pago.objects.create(
                        edificio=edificio,
                        cuota=cuota,
                        monto=monto,
                        fecha_pago=fecha_pago,
                        medio=medio,
                        codigo_operacion=codigo,
                        entidad='Operacion academica simulada',
                        registrado_por=administrador,
                    )

                    decidir_pago(
                        edificio.id,
                        pago.id,
                        administrador,
                        'VALIDADO'
                    )

                    restante -= monto
                    cantidad_pagos += 1

                # Agregar una operacion pendiente de
                # validacion cuando exista saldo.

                if periodo.mes in (11, 12):

                    for cuota in cuotas:

                        saldo = (
                            cuota.monto - total_validado(cuota)
                        )

                        if saldo <= 0:
                            continue

                        monto = min(
                            saldo,
                            Decimal('50.00')
                        )

                        Pago.objects.create(
                            edificio=edificio,
                            cuota=cuota,
                            monto=monto,
                            fecha_pago=min(
                                date(
                                    periodo.anio,
                                    periodo.mes,
                                    7
                                ),
                                hoy
                            ),
                            medio='YAPE',
                            codigo_operacion=(
                                f'SIM-PEND-{clave}-'
                                f'{periodo.anio}{periodo.mes:02d}'
                            ),
                            entidad='Operacion academica simulada',
                            registrado_por=administrador,
                        )

                        cantidad_pagos += 1
                        break

                # Registrar los gastos efectivamente pagados.
                # En diciembre solo se paga una parte.

                gastos = list(
                    periodo.gastos.filter(
                        aprobado=True,
                        fecha_gasto__lte=hoy
                    ).order_by('descripcion')
                )

                for indice, gasto in enumerate(gastos):

                    pagar = (
                        periodo.mes < 12
                        or indice % 2 == 0
                    )

                    if pagar and not gasto.pagado:

                        gasto.pagado = True
                        gasto.save(update_fields=['pagado'])

                        EventoPagoGasto.objects.create(
                            gasto=gasto,
                            pagado=True,
                            administrador_id=administrador
                        )

                self.stdout.write(
                    f'{edificio.nombre} | '
                    f'{periodo.mes:02d}/{periodo.anio} | '
                    f'Emitido: S/ {total:.2f} | '
                    f'Recaudado: S/ {objetivo-restante:.2f}'
                )

        self.stdout.write(
            self.style.SUCCESS(
                f'Cuotas nuevas: {cantidad_cuotas}'
            )
        )

        self.stdout.write(
            self.style.SUCCESS(
                f'Pagos nuevos: {cantidad_pagos}'
            )
        )
