from getpass import getpass
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from cuentas.models import Perfil

class Command(BaseCommand):
    help='Crea la cuenta general local sin privilegios de superusuario Django.'
    @transaction.atomic
    def handle(self,*args,**kwargs):
        User=get_user_model(); correo='general@fabre.example'
        if User.objects.filter(email__iexact=correo).exists():
            raise CommandError('La cuenta ya existe; no se modificó.')
        u=User(username=correo,email=correo,first_name='Administración',last_name='General Fabre')
        a=getpass('Contraseña (mínimo 12 caracteres): ')
        b=getpass('Confirmar contraseña: ')
        if a!=b or len(a)<12: raise CommandError('Contraseñas diferentes o demasiado cortas.')
        validate_password(a,user=u)
        u.set_password(a); u.save()
        Perfil.objects.create(usuario=u,rol='ADMIN_GENERAL')
        self.stdout.write(self.style.SUCCESS('Cuenta creada: '+correo))
