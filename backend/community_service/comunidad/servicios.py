from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404
from rest_framework.exceptions import ValidationError
from .models import AreaComun, EventoReserva, Reserva
from .serializers import validar_reserva

def hay_solape(area, inicio, fin, excluir=None):
    qs = Reserva.objects.filter(area=area, estado=Reserva.Estado.CONFIRMADA, inicio__lt=fin, fin__gt=inicio)
    if excluir:
        qs = qs.exclude(pk=excluir)
    return qs.exists()

def crear_reserva(user, data):
    try:
        with transaction.atomic():
            area = get_object_or_404(AreaComun.objects.select_for_update(), pk=data['area'].pk, edificio_id=user.edificio_id)
            validar_reserva(area, data['inicio'], data['fin'], data['asistentes'])
            if hay_solape(area, data['inicio'], data['fin']):
                raise ValidationError('El horario ya está ocupado.')
            reserva = Reserva.objects.create(area=area, departamento_id=user.departamento_id, usuario_id=user.id,
                                          inicio=data['inicio'], fin=data['fin'], asistentes=data['asistentes'], motivo=data['motivo'], tarifa_aplicada=area.tarifa)
            EventoReserva.objects.create(reserva=reserva, accion='SOLICITAR', actor_id=user.id, rol=user.rol)
            return reserva
    except IntegrityError:
        raise ValidationError('Ya existe una solicitud igual o el horario está ocupado.')

def resolver_reserva(user, pk, accion, motivo=''):
    if user.rol != 'ADMIN_EDIFICIO' and accion != 'cancelar':
        from rest_framework.exceptions import PermissionDenied
        raise PermissionDenied('Operación no autorizada.')
    try:
        with transaction.atomic():
            ref = get_object_or_404(Reserva.objects.filter(area__edificio_id=user.edificio_id).values('area_id'), pk=pk)
            area = AreaComun.objects.select_for_update().get(pk=ref['area_id'])
            reserva = Reserva.objects.select_for_update().get(pk=pk, area=area)
            if accion == 'cancelar':
                if not isinstance(motivo, str) or len(motivo) > 500:
                    raise ValidationError('El motivo debe tener como máximo 500 caracteres.')
                if user.rol == 'RESIDENTE' and reserva.usuario_id != user.id:
                    from rest_framework.exceptions import NotFound
                    raise NotFound('Reserva no encontrada.')
                if reserva.estado not in ('PENDIENTE', 'CONFIRMADA'):
                    raise ValidationError('La reserva no se puede cancelar.')
                from django.utils import timezone
                if reserva.inicio <= timezone.now():
                    raise ValidationError('La reserva ya comenzó.')
                reserva.estado = Reserva.Estado.CANCELADA
                reserva.motivo_resolucion = motivo.strip()
                if user.rol == 'ADMIN_EDIFICIO':
                    reserva.administrador_id = user.id
            elif accion == 'finalizar':
                if user.rol != 'ADMIN_EDIFICIO':
                    from rest_framework.exceptions import PermissionDenied
                    raise PermissionDenied('Operación no autorizada.')
                from django.utils import timezone
                if reserva.estado != 'CONFIRMADA' or reserva.fin > timezone.now():
                    raise ValidationError('Solo pueden finalizarse reservas confirmadas que ya terminaron.')
                reserva.estado = Reserva.Estado.FINALIZADA
                reserva.administrador_id = user.id
            else:
                if user.rol != 'ADMIN_EDIFICIO':
                    from rest_framework.exceptions import PermissionDenied
                    raise PermissionDenied('Operación no autorizada.')
                if reserva.estado != 'PENDIENTE':
                    raise ValidationError('La solicitud ya fue procesada.')
                if accion == 'confirmar':
                    validar_reserva(area, reserva.inicio, reserva.fin, reserva.asistentes)
                    if hay_solape(area, reserva.inicio, reserva.fin, reserva.pk):
                        raise ValidationError('El horario ya está ocupado.')
                    reserva.estado = Reserva.Estado.CONFIRMADA
                elif accion == 'rechazar':
                    if not isinstance(motivo, str) or not motivo.strip() or len(motivo) > 500:
                        raise ValidationError('Indique un motivo de rechazo.')
                    reserva.estado = Reserva.Estado.RECHAZADA
                    reserva.motivo_resolucion = motivo.strip()
                else:
                    raise ValidationError('Operación inválida.')
                reserva.administrador_id = user.id
            reserva.save(update_fields=['estado','motivo_resolucion','administrador_id','modificado'])
            EventoReserva.objects.create(reserva=reserva, accion=accion.upper(), actor_id=user.id,
                                         rol=user.rol, motivo=reserva.motivo_resolucion)
            return reserva
    except IntegrityError:
        raise ValidationError('El horario ya está ocupado.')
