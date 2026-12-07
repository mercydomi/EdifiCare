from uuid import UUID
from rest_framework.permissions import BasePermission


class UsuarioAutenticado(BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated)


class AdministradorEdificio(UsuarioAutenticado):
    def has_permission(self, request, view):
        return super().has_permission(request, view) and request.user.rol == 'ADMIN_EDIFICIO'


class Residente(UsuarioAutenticado):
    def has_permission(self, request, view):
        return super().has_permission(request, view) and request.user.rol == 'RESIDENTE'


class AmbitoEdificio(UsuarioAutenticado):
    def has_object_permission(self, request, view, obj):
        return super().has_permission(request, view) and UUID(str(obj.edificio_id)) == request.user.edificio_id


class AmbitoDepartamento(AmbitoEdificio):
    def has_object_permission(self, request, view, obj):
        if not super().has_object_permission(request, view, obj):
            return False
        return request.user.rol == 'ADMIN_EDIFICIO' or UUID(str(obj.departamento_id)) == request.user.departamento_id
