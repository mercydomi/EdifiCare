
import secrets
import string

from uuid import uuid5, NAMESPACE_URL
from pathlib import Path
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction
from cuentas.models import Perfil


def identificador(clave):
    return uuid5(NAMESPACE_URL, f'edificare-fabre:{clave}')


USUARIOS = [
    ('claudia.salazar', 'Claudia', 'Salazar Mendoza',
     'ADMIN_EDIFICIO', 'brindizi', None),

    ('ricardo.torres', 'Ricardo', 'Torres Huamán',
     'ADMIN_EDIFICIO', 'wabi-sabi', None),

    ('andrea.gutierrez', 'Andrea', 'Gutiérrez Rojas',
     'RESIDENTE', 'brindizi', '101'),

    ('miguel.ramos', 'Miguel', 'Ramos Cárdenas',
     'RESIDENTE', 'brindizi', '202'),

    ('valeria.mendoza', 'Valeria', 'Mendoza Castro',
     'RESIDENTE', 'brindizi', '303'),

    ('sebastian.flores', 'Sebastián', 'Flores García',
     'RESIDENTE', 'wabi-sabi', '102'),

    ('daniela.vargas', 'Daniela', 'Vargas Soto',
     'RESIDENTE', 'wabi-sabi', '203'),

    ('gabriel.morales', 'Gabriel', 'Morales Ríos',
     'RESIDENTE', 'wabi-sabi', '304'),
]


def generar_password():
    caracteres = string.ascii_letters + string.digits
    return ''.join(
        secrets.choice(caracteres) for _ in range(12)
    ) + '!'


class Command(BaseCommand):

    help = 'Crea las cuentas ficticias del caso Fabre.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--renovar-claves',
            action='store_true'
        )

    @transaction.atomic
    def handle(self, *args, **options):

        User = get_user_model()
        credenciales = []

        for alias, nombre, apellido, rol, edificio, dep in USUARIOS:

            correo = f'{alias}@fabre.example'

            usuario, creado = User.objects.get_or_create(
                username=correo,
                defaults={
                    'email': correo,
                    'first_name': nombre,
                    'last_name': apellido,
                    'is_active': True,
                }
            )

            if creado or options['renovar_claves']:
                password = generar_password()
                usuario.set_password(password)
                usuario.save()

                credenciales.append(
                    f'{correo} | {password} | {rol}'
                )

            Perfil.objects.update_or_create(
                usuario=usuario,
                defaults={
                    'rol': rol,
                    'edificio_id': identificador(edificio),
                    'departamento_id': (
                        identificador(f'{edificio}-{dep}')
                        if dep else None
                    )
                }
            )

            self.stdout.write(
                f'ID: {usuario.id} | {correo} | {rol}'
            )

        if credenciales:
            ruta = Path('/tmp/credenciales_fabre.txt')

            ruta.write_text(
                '\n'.join(credenciales),
                encoding='utf-8'
            )

            ruta.chmod(0o600)

        self.stdout.write(
            self.style.SUCCESS('Usuarios Fabre registrados.')
        )
