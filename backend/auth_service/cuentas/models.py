from django.conf import settings
from django.db import models
from django.db.models import Q


class Perfil(models.Model):
    class Rol(models.TextChoices):
        ADMIN_EDIFICIO = "ADMIN_EDIFICIO", "Administrador de edificio"
        RESIDENTE = "RESIDENTE", "Residente"

    usuario = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="perfil")
    rol = models.CharField(max_length=20, choices=Rol.choices)
    edificio_id = models.UUIDField()
    departamento_id = models.UUIDField(null=True, blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(rol="ADMIN_EDIFICIO", departamento_id__isnull=True)
                | Q(rol="RESIDENTE", departamento_id__isnull=False),
                name="perfil_rol_departamento_valido",
            ),
        ]
