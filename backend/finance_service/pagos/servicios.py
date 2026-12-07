from decimal import Decimal
from django.db import transaction
from django.db.models import Sum
from django.utils import timezone
from rest_framework.exceptions import ValidationError
from cuotas.models import Cuota
from inmuebles.models import Edificio
from .models import Pago

def total_validado(cuota):
    return cuota.pagos.filter(estado=Pago.Estado.VALIDADO).aggregate(total=Sum('monto'))['total'] or Decimal('0.00')

@transaction.atomic
def decidir_pago(edificio_id, pago_id, admin_id, decision, motivo=''):
    Edificio.objects.select_for_update().get(pk=edificio_id)
    pago_ref = Pago.objects.filter(pk=pago_id, edificio_id=edificio_id, cuota__periodo__tecnico=False).values('cuota_id').first()
    if not pago_ref:
        from rest_framework.exceptions import NotFound
        raise NotFound('Pago no encontrado.')
    cuota = Cuota.objects.select_for_update().get(pk=pago_ref['cuota_id'], periodo__edificio_id=edificio_id)
    pago = Pago.objects.select_for_update().get(pk=pago_id, cuota=cuota, edificio_id=edificio_id)
    if pago.estado != Pago.Estado.PENDIENTE_VALIDACION:
        raise ValidationError('El pago ya fue procesado.')
    if decision == 'VALIDADO':
        actual = total_validado(cuota)
        if actual + pago.monto > cuota.monto:
            raise ValidationError('El pago supera el saldo pendiente.')
        pago.estado = Pago.Estado.VALIDADO
        cuota.estado = 'PAGADA' if actual + pago.monto == cuota.monto else 'PARCIAL'
        cuota.save(update_fields=['estado'])
    elif decision == 'RECHAZADO':
        if not isinstance(motivo, str) or not motivo.strip() or len(motivo) > 500:
            raise ValidationError('Indique un motivo de rechazo de hasta 500 caracteres.')
        pago.estado = Pago.Estado.RECHAZADO
        pago.motivo_rechazo = motivo.strip()
    else:
        raise ValidationError('Decisión inválida.')
    pago.validado_por = admin_id
    pago.validado_en = timezone.now()
    pago.save(update_fields=['estado', 'motivo_rechazo', 'validado_por', 'validado_en', 'modificado'])
    return pago
