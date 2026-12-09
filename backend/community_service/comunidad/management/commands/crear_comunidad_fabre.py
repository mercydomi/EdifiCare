
from datetime import time
from uuid import uuid5, NAMESPACE_URL

from django.core.management.base import BaseCommand
from django.db import transaction
from comunidad.models import AreaComun


def identificador(clave):
    return uuid5(NAMESPACE_URL, f'edificare-fabre:{clave}')


AREAS = {
    'brindizi': [
        (
            'parrilla', 'Zona de parrilladas', 'PARRILLA',
            12, 9, 21, 240,
            'Espacio para reuniones familiares. '
            'Dejar limpia el área después de utilizarla.'
        ),
        (
            'tendedero', 'Tendedero común', 'OTRO',
            6, 7, 20, 120,
            'Espacio compartido para el secado de ropa.'
        ),
        (
            'estacionamiento-1', 'Estacionamiento visitas 1',
            'OTRO', 1, 6, 23, 240,
            'Uso exclusivo para vehículos de visitantes.'
        ),
        (
            'estacionamiento-2', 'Estacionamiento visitas 2',
            'OTRO', 1, 6, 23, 240,
            'Uso exclusivo para vehículos de visitantes.'
        ),
        (
            'bicicletas', 'Estacionamiento de bicicletas',
            'OTRO', 6, 6, 23, 240,
            'Estacionamiento comunitario para bicicletas.'
        ),
        (
            'sala', 'Sala común', 'SALON',
            20, 9, 21, 180,
            'Espacio para reuniones de propietarios y familias.'
        ),
        (
            'parque', 'Miniparque infantil', 'JARDIN',
            10, 8, 19, 120,
            'Los menores deben estar acompañados por un adulto.'
        ),
    ],

    'wabi-sabi': [
        (
            'parrilla', 'Zona de parrilladas', 'PARRILLA',
            16, 9, 22, 240,
            'Espacio para reuniones y celebraciones familiares.'
        ),
        (
            'terraza', 'Terraza panorámica', 'OTRO',
            15, 8, 21, 180,
            'Espacio de descanso y convivencia.'
        ),
        (
            'coworking', 'Sala de coworking', 'SALON',
            8, 7, 22, 180,
            'Área de trabajo y estudio compartido.'
        ),
        (
            'bicicletas', 'Estacionamiento de bicicletas',
            'OTRO', 12, 6, 23, 240,
            'Espacio destinado a bicicletas de residentes.'
        ),
        (
            'estacionamiento-1', 'Estacionamiento visitas 1',
            'OTRO', 1, 6, 23, 240,
            'Estacionamiento temporal para visitantes.'
        ),
        (
            'estacionamiento-2', 'Estacionamiento visitas 2',
            'OTRO', 1, 6, 23, 240,
            'Estacionamiento temporal para visitantes.'
        ),
        (
            'estacionamiento-3', 'Estacionamiento visitas 3',
            'OTRO', 1, 6, 23, 240,
            'Estacionamiento temporal para visitantes.'
        ),
        (
            'salon', 'Salón de reuniones', 'SALON',
            25, 9, 21, 180,
            'Espacio para reuniones y actividades comunitarias.'
        ),
    ]
}


class Command(BaseCommand):

    help = 'Registra las áreas comunes del caso Fabre.'

    def add_arguments(self, parser):
        parser.add_argument('--force', action='store_true', help='Autoriza actualizar registros Fabre existentes.')

    @transaction.atomic
    def handle(self, *args, **options):

        for edificio, areas in AREAS.items():

            for clave, nombre, tipo, capacidad, apertura, cierre, duracion, descripcion in areas:

                metodo = AreaComun.objects.update_or_create if options['force'] else AreaComun.objects.get_or_create
                metodo(
                    id=identificador(f'{edificio}-area-{clave}'),
                    defaults={
                        'edificio_id': identificador(edificio),
                        'nombre': nombre,
                        'tipo': tipo,
                        'descripcion': descripcion,
                        'capacidad': capacidad,
                        'apertura': time(apertura),
                        'cierre': time(cierre),
                        'duracion_maxima_minutos': duracion,
                        'reglamento': (
                            'Respetar los horarios, el aforo '
                            'y las normas de convivencia.'
                        ),
                        'activo': True,
                    }
                )

                self.stdout.write(f'{edificio}: {nombre}')

        self.stdout.write(
            self.style.SUCCESS('Áreas comunes registradas.')
        )
