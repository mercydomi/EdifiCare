from decimal import Decimal, ROUND_FLOOR
from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError
from inmuebles.models import Departamento, Edificio
from .models import Cuota, PeriodoMensual


@transaction.atomic
def prorratear(edificio_id, periodo_id, generar=False):
    # Orden global: edificio, periodo, departamentos. También lo usan las escrituras.
    Edificio.objects.select_for_update().get(pk=edificio_id)
    periodo = PeriodoMensual.objects.select_for_update().filter(pk=periodo_id, edificio_id=edificio_id, tecnico=False).first()
    if periodo is None:
        raise ValidationError('Periodo no encontrado.')
    if periodo.estado != PeriodoMensual.Estado.BORRADOR:
        raise ValidationError('El periodo ya fue generado o cerrado.')
    departamentos = list(Departamento.objects.select_for_update().filter(edificio_id=edificio_id, activo=True).order_by('numero', 'id'))
    if not departamentos:
        raise ValidationError('No hay departamentos activos.')
    if sum((d.coeficiente for d in departamentos), Decimal('0')) != Decimal('100'):
        raise ValidationError('Los coeficientes de departamentos activos deben sumar exactamente 100 %.')
    gastos = list(periodo.gastos.filter(aprobado=True).values_list('monto', flat=True))
    if not gastos:
        raise ValidationError('Debe registrar al menos un gasto aprobado.')
    total = sum(gastos, Decimal('0.00'))
    centavos = int(total * 100)
    calculos = []
    for d in departamentos:
        exacto = Decimal(centavos) * d.coeficiente / Decimal('100')
        base = int(exacto.to_integral_value(rounding=ROUND_FLOOR))
        calculos.append({'departamento': d, 'base': base, 'residuo': exacto - base})
    sobrantes = centavos - sum(x['base'] for x in calculos)
    for fila in sorted(calculos, key=lambda x: (-x['residuo'], x['departamento'].numero, str(x['departamento'].id)))[:sobrantes]:
        fila['base'] += 1
    resultado = [{'departamento_id': str(x['departamento'].id), 'numero': x['departamento'].numero,
                  'coeficiente': str(x['departamento'].coeficiente),
                  'monto': format(Decimal(x['base']) / Decimal('100'), '.2f')} for x in calculos]
    if generar:
        Cuota.objects.bulk_create([Cuota(periodo=periodo, departamento=x['departamento'],
            coeficiente_aplicado=x['departamento'].coeficiente, monto=Decimal(x['base']) / 100,
            vencimiento=periodo.vencimiento) for x in calculos])
        periodo.estado = PeriodoMensual.Estado.GENERADO
        periodo.generado = timezone.now()
        periodo.save(update_fields=['estado', 'generado'])
    return {'gastos_aprobados': format(total, '.2f'), 'total_distribuido': format(Decimal(sum(x['base'] for x in calculos)) / 100, '.2f'),
            'coeficiente_total': '100', 'departamentos': resultado}
