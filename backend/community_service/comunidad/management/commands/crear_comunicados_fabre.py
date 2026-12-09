
from uuid import uuid5, NAMESPACE_URL

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from comunidad.models import Comunicado


def identificador(clave):
    return uuid5(NAMESPACE_URL, f'edificare-fabre:{clave}')


COMUNICADOS = {
    'brindizi': [
        (
            'ascensor',
            'Mantenimiento preventivo del ascensor',
            'El 12 de diciembre se realizará el mantenimiento '
            'del ascensor entre las 9:00 y las 12:00 horas. '
            'Agradecemos tomar las previsiones correspondientes.',
            'MANTENIMIENTO',
            'IMPORTANTE'
        ),
        (
            'junta',
            'Reunión de junta de propietarios',
            'Se convoca a reunión el 19 de diciembre a las '
            '18:00 horas en la sala común. Se revisará el '
            'presupuesto de mantenimiento del próximo año.',
            'REUNION',
            'NORMAL'
        ),
        (
            'tendedero',
            'Horarios de uso del tendedero',
            'El tendedero está disponible de 7:00 a 20:00. '
            'Se solicita respetar los turnos y retirar '
            'las prendas al finalizar su reserva.',
            'SERVICIOS',
            'NORMAL'
        ),
        (
            'parque',
            'Mantenimiento del miniparque infantil',
            'El 16 de diciembre se realizará la limpieza '
            'y revisión de los juegos infantiles.',
            'MANTENIMIENTO',
            'NORMAL'
        ),
    ],

    'wabi-sabi': [
        (
            'mascotas',
            'Propuesta de servicio de paseo de mascotas',
            'Se propone un servicio voluntario para residentes. '
            'Tarifa referencial: S/ 10 por paseo o S/ 80 '
            'por un paquete mensual de 10 paseos.',
            'SERVICIOS',
            'NORMAL'
        ),
        (
            'coworking',
            'Reglamento de la sala de coworking',
            'La sala está disponible de 7:00 a 22:00. '
            'Las reservas tienen una duración máxima de '
            'tres horas. Mantener el orden y evitar ruidos.',
            'GENERAL',
            'NORMAL'
        ),
        (
            'bicicletas',
            'Registro de bicicletas',
            'Los residentes que utilicen el estacionamiento '
            'de bicicletas deberán registrar su unidad '
            'ante la administración.',
            'SEGURIDAD',
            'IMPORTANTE'
        ),
        (
            'fin-anio',
            'Reservas de fin de año',
            'Las solicitudes para el salón y la zona de '
            'parrilladas deberán respetar los horarios '
            'y el aforo establecido.',
            'GENERAL',
            'NORMAL'
        ),
    ],
}


class Command(BaseCommand):

    help = 'Registra comunicados ficticios por edificio.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--admin-brindizi', type=int, required=True
        )
        parser.add_argument(
            '--admin-wabi', type=int, required=True
        )

    @transaction.atomic
    def handle(self, *args, **options):

        administradores = {
            'brindizi': options['admin_brindizi'],
            'wabi-sabi': options['admin_wabi'],
        }

        for edificio, comunicados in COMUNICADOS.items():

            for clave, titulo, contenido, categoria, prioridad in comunicados:

                Comunicado.objects.get_or_create(
                    id=identificador(
                        f'{edificio}-comunicado-{clave}'
                    ),
                    defaults={
                        'edificio_id': identificador(edificio),
                        'titulo': titulo,
                        'contenido': contenido,
                        'categoria': categoria,
                        'prioridad': prioridad,
                        'estado': 'PUBLICADO',
                        'autor_id': administradores[edificio],
                        'publicado': timezone.now(),
                    }
                )

                self.stdout.write(f'{edificio}: {titulo}')

        self.stdout.write(
            self.style.SUCCESS(
                'Comunicados registrados correctamente.'
            )
        )
