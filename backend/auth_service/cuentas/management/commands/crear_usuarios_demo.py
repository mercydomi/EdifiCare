import os
from uuid import UUID
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from dotenv import load_dotenv
from django.conf import settings
from cuentas.models import Perfil


class Command(BaseCommand):
    help = 'Crea usuarios ficticios sin modificar cuentas existentes.'

    def handle(self, *args, **options):
        load_dotenv(settings.BASE_DIR.parents[1] / '.env.demo')
        specs = [
            ('admin@example.com', 'María', 'Quispe', Perfil.Rol.ADMIN_EDIFICIO, 1, None, 'DEMO_ADMIN_PASSWORD'),
            ('residente1@example.com', 'José', 'Huamán', Perfil.Rol.RESIDENTE, 1, 101, 'DEMO_RESIDENTE1_PASSWORD'),
            ('residente2@example.com', 'Lucía', 'Rojas', Perfil.Rol.RESIDENTE, 1, 102, 'DEMO_RESIDENTE2_PASSWORD'),
            ('otro@example.com', 'Ana', 'Cáceres', Perfil.Rol.RESIDENTE, 2, 201, 'DEMO_OTRO_PASSWORD'),
        ]
        if any(not os.getenv(row[-1]) or len(os.environ[row[-1]]) < 12 for row in specs):
            raise CommandError('Configure las cuatro variables DEMO_*_PASSWORD con al menos 12 caracteres.')
        User = get_user_model()
        with transaction.atomic():
            for email, first, last, role, building, apartment, env in specs:
                if User.objects.filter(email__iexact=email).exists():
                    self.stdout.write(f'{email}: ya existe, sin cambios')
                    continue
                user = User.objects.create_user(username=email, email=email, password=os.environ[env], first_name=first, last_name=last)
                Perfil.objects.create(usuario=user, rol=role, edificio_id=UUID(int=building),
                                      departamento_id=UUID(int=apartment) if apartment else None)
                self.stdout.write(f'{email}: creado')
