
import json
from datetime import datetime, time, timedelta
from uuid import uuid5, NAMESPACE_URL

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from comunidad.models import AreaComun, Reserva, EventoReserva


def identificador(clave):
    return uuid5(NAMESPACE_URL, f'edificare-fabre:{clave}')


class Command(BaseCommand):

    help = 'Genera reservas simuladas para ambos edificios.'

    @transaction.atomic
    def handle(self, *args, **options):

        with open('/tmp/fabre_usuarios.json', encoding='utf-8') as f:
            usuarios = json.loads(f.read())

        hoy = timezone.localdate()

        cantidad = 0

        for edificio in ['brindizi', 'wabi-sabi']:

            edificio_id = identificador(edificio)

            residentes = [
                u for u in usuarios
                if u['edificio_id'] == str(edificio_id)
                and u['rol'] == 'RESIDENTE'
                and u['departamento_id']
            ]

            administradores = [
                u for u in usuarios
                if u['edificio_id'] == str(edificio_id)
                and u['rol'] == 'ADMIN_EDIFICIO'
            ]

            areas = list(
                AreaComun.objects.filter(
                    edificio_id=edificio_id,
                    activo=True
                ).order_by('nombre')
            )

            if not residentes or not administradores or not areas:
                self.stdout.write(
                    f'{edificio}: faltan datos.'
                )
                continue

            admin_id = administradores[0]['usuario_id']

            estados = [
                'FINALIZADA',
                'FINALIZADA',
                'CANCELADA',
                'RECHAZADA',
                'CONFIRMADA',
                'PENDIENTE',
            ]

            motivos = [
                'Reunión familiar',
                'Actividad de convivencia',
                'Uso particular del espacio',
                'Visita familiar',
                'Reunión de residentes',
                'Actividad programada',
            ]

            for indice in range(24):

                residente = residentes[
                    indice % len(residentes)
                ]

                area = areas[indice % len(areas)]

                estado = estados[indice % len(estados)]

                if estado in [
                    'FINALIZADA',
                    'CANCELADA',
                    'RECHAZADA'
                ]:
                    dia = hoy - timedelta(days=indice + 2)
                else:
                    dia = hoy + timedelta(days=indice + 1)

                inicio = timezone.make_aware(
                    datetime.combine(dia, time(10))
                )

                duracion = min(
                    120,
                    area.duracion_maxima_minutos
                )

                fin = inicio + timedelta(minutes=duracion)

                if Reserva.objects.filter(
                    area=area,
                    inicio__lt=fin,
                    fin__gt=inicio,
                    estado__in=[
                        'CONFIRMADA',
                        'PENDIENTE'
                    ]
                ).exists():
                    continue

                reserva, creada = Reserva.objects.get_or_create(
                    id=identificador(
                        f'{edificio}-reserva-{indice}'
                    ),
                    defaults={
                        'area': area,
                        'departamento_id':
                            residente['departamento_id'],
                        'usuario_id':
                            residente['usuario_id'],
                        'inicio': inicio,
                        'fin': fin,
                        'motivo':
                            motivos[indice % len(motivos)],
                        'asistentes': min(
                            area.capacidad,
                            1 + indice % 5
                        ),
                        'estado': estado,
                        'administrador_id':
                            None if estado == 'PENDIENTE'
                            else admin_id,
                        'motivo_resolucion':
                            'Solicitud cancelada por el residente.'
                            if estado == 'CANCELADA'
                            else 'Horario solicitado no disponible.'
                            if estado == 'RECHAZADA'
                            else '',
                    }
                )

                if not creada:
                    continue

                EventoReserva.objects.create(
                    reserva=reserva,
                    accion='SOLICITAR',
                    actor_id=residente['usuario_id'],
                    rol='RESIDENTE'
                )

                acciones = {
                    'CONFIRMADA': 'CONFIRMAR',
                    'FINALIZADA': 'FINALIZAR',
                    'RECHAZADA': 'RECHAZAR',
                    'CANCELADA': 'CANCELAR',
                }

                if estado == 'FINALIZADA':
                    EventoReserva.objects.create(
                        reserva=reserva,
                        accion='CONFIRMAR',
                        actor_id=admin_id,
                        rol='ADMIN_EDIFICIO'
                    )

                if estado in acciones:
                    EventoReserva.objects.create(
                        reserva=reserva,
                        accion=acciones[estado],
                        actor_id=(
                            residente['usuario_id']
                            if estado == 'CANCELADA'
                            else admin_id
                        ),
                        rol=(
                            'RESIDENTE'
                            if estado == 'CANCELADA'
                            else 'ADMIN_EDIFICIO'
                        )
                    )

                cantidad += 1

                self.stdout.write(
                    f'{edificio} | {area.nombre} | {estado}'
                )

        self.stdout.write(
            self.style.SUCCESS(
                f'{cantidad} reservas nuevas registradas.'
            )
        )
