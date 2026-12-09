
from decimal import Decimal, ROUND_DOWN
from uuid import uuid5, NAMESPACE_URL
from django.core.management.base import BaseCommand
from django.db import transaction
from inmuebles.models import Edificio, Departamento


def identificador(clave):
    return uuid5(NAMESPACE_URL, f'edificare-fabre:{clave}')


PROYECTOS = [
    {
        'clave': 'brindizi',
        'nombre': 'Edificio Brindizi',
        'direccion': 'Lorenzo de Brindisi 166, San Carlos',
        'pisos': 5,
        'activo': True,
        'unidades': [
            ('101', 1, 65),
            ('102', 1, 75),
            ('103', 1, 85),
            ('104', 1, 95),
            ('201', 2, 65),
            ('202', 2, 75),
            ('203', 2, 85),
            ('204', 2, 95),
            ('301', 3, 65),
            ('302', 3, 75),
            ('303', 3, 85),
            ('304', 3, 95),
            ('401', 4, 65),
            ('402', 4, 75),
            ('501', 5, 85),
            ('502', 5, 95),
        ],
    },
    {
        'clave': 'wabi-sabi',
        'nombre': 'Residencial Wabi Sabi',
        'direccion': 'Calle Edmundo Mezger 164, San Carlos',
        'pisos': 5,
        'activo': True,
        'unidades': [
            (str(piso * 100 + numero), piso, area)
            for piso in range(1, 6)
            for numero, area in enumerate(
                [70, 80, 90, 100], start=1
            )
        ],
    },
    {
        'clave': 'lumen-park',
        'nombre': 'Edificio Lumen Park',
        'direccion': 'Paseo Las Retamas Mz. B, lote 11',
        'pisos': 5,
        'activo': False,
        'unidades': [],
    },
]


class Command(BaseCommand):

    help = 'Crea los inmuebles del caso academico Fabre.'

    def add_arguments(self, parser):
        parser.add_argument('--force', action='store_true', help='Autoriza actualizar registros Fabre existentes.')

    @transaction.atomic
    def handle(self, *args, **options):

        for proyecto in PROYECTOS:

            metodo_edificio = Edificio.objects.update_or_create if options['force'] else Edificio.objects.get_or_create
            edificio, creado = metodo_edificio(
                id=identificador(proyecto['clave']),
                defaults={
                    'nombre': proyecto['nombre'],
                    'direccion': proyecto['direccion'],
                    'departamento_geografico': 'Junín',
                    'provincia': 'Huancayo',
                    'distrito': 'Huancayo',
                    'pisos': proyecto['pisos'],
                    'activo': proyecto['activo'],
                }
            )

            unidades = proyecto['unidades']

            if not unidades:
                self.stdout.write(
                    f'{edificio.nombre}: proyecto no operativo'
                )
                continue

            total_area = sum(
                Decimal(str(unidad[2]))
                for unidad in unidades
            )

            acumulado = Decimal('0.0000')

            for indice, (numero, piso, area) in enumerate(unidades):

                area = Decimal(str(area))

                if indice == len(unidades) - 1:
                    coeficiente = Decimal('100') - acumulado
                else:
                    coeficiente = (
                        area / total_area * Decimal('100')
                    ).quantize(
                        Decimal('0.0001'),
                        rounding=ROUND_DOWN
                    )

                acumulado += coeficiente

                metodo_departamento = Departamento.objects.update_or_create if options['force'] else Departamento.objects.get_or_create
                metodo_departamento(
                    id=identificador(
                        f"{proyecto['clave']}-{numero}"
                    ),
                    defaults={
                        'edificio': edificio,
                        'numero': numero,
                        'piso': piso,
                        'area': area,
                        'coeficiente': coeficiente,
                        'activo': True,
                    }
                )

            self.stdout.write(
                self.style.SUCCESS(
                    f'{edificio.nombre}: '
                    f'{len(unidades)} departamentos | '
                    f'{total_area} m2 | '
                    f'Participacion: {acumulado}%'
                )
            )

        self.stdout.write(
            self.style.SUCCESS(
                'Inmuebles del caso Fabre registrados.'
            )
        )
