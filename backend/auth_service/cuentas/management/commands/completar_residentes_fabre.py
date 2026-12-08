
import secrets

from pathlib import Path
from uuid import uuid5, NAMESPACE_URL

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from cuentas.models import Perfil


def identificador(clave):
    return uuid5(NAMESPACE_URL, f'edificare-fabre:{clave}')


RESIDENTES = {
    'brindizi': [
        ('102', 'Carlos', 'Vílchez Soto', 'carlos.vilchez'),
        ('103', 'Patricia', 'Meza Rojas', 'patricia.meza'),
        ('104', 'Luis', 'Cárdenas Silva', 'luis.cardenas'),
        ('201', 'Rosa', 'Palomino Díaz', 'rosa.palomino'),
        ('203', 'Jorge', 'Espinoza León', 'jorge.espinoza'),
        ('204', 'Elena', 'Castro Rivas', 'elena.castro'),
        ('301', 'Fernando', 'Medina Torres', 'fernando.medina'),
        ('302', 'Gabriela', 'Paredes López', 'gabriela.paredes'),
        ('304', 'Daniel', 'Huamán Flores', 'daniel.huaman'),
        ('401', 'Carmen', 'Sánchez Ruiz', 'carmen.sanchez'),
        ('402', 'Alberto', 'Rojas Vega', 'alberto.rojas'),
    ],

    'wabi-sabi': [
        ('101', 'Luciana', 'Reyes Salas', 'luciana.reyes'),
        ('103', 'Diego', 'Navarro Peña', 'diego.navarro'),
        ('104', 'Sofía', 'Campos Arias', 'sofia.campos'),
        ('201', 'Martín', 'Chávez Ríos', 'martin.chavez'),
        ('202', 'Natalia', 'Gómez Soto', 'natalia.gomez'),
        ('204', 'Javier', 'Mendoza Vera', 'javier.mendoza'),
        ('301', 'Camila', 'Silva León', 'camila.silva'),
        ('302', 'Rodrigo', 'Pérez Ramos', 'rodrigo.perez'),
        ('303', 'Adriana', 'Vargas Ruiz', 'adriana.vargas'),
        ('401', 'Manuel', 'Rivera Castro', 'manuel.rivera'),
        ('402', 'Paola', 'Salazar Díaz', 'paola.salazar'),
        ('403', 'Eduardo', 'Torres Vega', 'eduardo.torres'),
        ('404', 'Isabel', 'Morales Cruz', 'isabel.morales'),
        ('501', 'Renato', 'García Rojas', 'renato.garcia'),
        ('502', 'Mónica', 'Arias López', 'monica.arias'),
    ],
}


class Command(BaseCommand):

    help = 'Completa los residentes ficticios de Fabre.'

    @transaction.atomic
    def handle(self, *args, **options):

        User = get_user_model()
        credenciales = []
        cantidad = 0

        for edificio, residentes in RESIDENTES.items():

            for numero, nombres, apellidos, alias in residentes:

                departamento = identificador(
                    f'{edificio}-{numero}'
                )

                if Perfil.objects.filter(
                    edificio_id=identificador(edificio),
                    departamento_id=departamento
                ).exists():
                    continue

                correo = f'{alias}@fabre.example'

                if User.objects.filter(
                    email__iexact=correo
                ).exists():
                    continue

                password = secrets.token_urlsafe(12)

                usuario = User.objects.create_user(
                    username=correo,
                    email=correo,
                    password=password,
                    first_name=nombres,
                    last_name=apellidos,
                    is_active=True
                )

                Perfil.objects.create(
                    usuario=usuario,
                    rol=Perfil.Rol.RESIDENTE,
                    edificio_id=identificador(edificio),
                    departamento_id=departamento
                )

                credenciales.append(
                    f'{correo} | {password} | '
                    f'{edificio} | Dpto. {numero}'
                )

                cantidad += 1

                self.stdout.write(
                    f'{edificio} | {numero} | {nombres} {apellidos}'
                )

        if credenciales:
            ruta = Path('/tmp/nuevos_residentes_fabre.txt')

            ruta.write_text(
                '\n'.join(credenciales),
                encoding='utf-8'
            )

            ruta.chmod(0o600)

        self.stdout.write(
            self.style.SUCCESS(
                f'{cantidad} residentes nuevos registrados.'
            )
        )
