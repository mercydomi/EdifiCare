from dataclasses import dataclass
from uuid import UUID
from rest_framework.response import Response
from rest_framework.views import APIView
from .permisos import AdministradorEdificio, AmbitoDepartamento, UsuarioAutenticado


class VerificarIdentidad(APIView):
    permission_classes = [UsuarioAutenticado]

    def get(self, request):
        u = request.user
        return Response({'id': u.id, 'rol': u.rol, 'edificio_id': str(u.edificio_id),
                         'departamento_id': str(u.departamento_id) if u.departamento_id else None})


class VerificarAdministrador(APIView):
    permission_classes = [AdministradorEdificio]

    def get(self, request):
        return Response({'autorizado': True})


@dataclass(frozen=True)
class AmbitoPrueba:
    edificio_id: UUID
    departamento_id: UUID


class VerificarAmbito(APIView):
    permission_classes = [AmbitoDepartamento]

    def get(self, request, edificio_id, departamento_id):
        self.check_object_permissions(request, AmbitoPrueba(edificio_id, departamento_id))
        return Response({'autorizado': True})
