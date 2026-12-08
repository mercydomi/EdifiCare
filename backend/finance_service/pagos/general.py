import os
from secrets import compare_digest
from uuid import uuid5, NAMESPACE_URL
from rest_framework.permissions import AllowAny
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied
from inmuebles.models import Edificio
from .views import balance

class ConsolidadoInterno(APIView):
    authentication_classes=[]
    permission_classes=[AllowAny]
    def get(self,request):
        esperado=os.getenv('FINANCE_INTERNAL_TOKEN','')
        recibido=request.headers.get('X-Internal-Token','')
        if not esperado or not compare_digest(esperado.encode(),recibido.encode()):
            raise PermissionDenied('Operación interna no autorizada.')
        ids=[uuid5(NAMESPACE_URL,'edificare-fabre:'+k) for k in ('brindizi','wabi-sabi','lumen-park')]
        result=[]
        for e in Edificio.objects.filter(id__in=ids).order_by('nombre'):
            result.append({'id':str(e.id),'nombre':e.nombre,'activo':e.activo,'direccion':e.direccion,
                'departamentos':[{'id':str(d.id),'numero':d.numero,'activo':d.activo} for d in e.departamentos.all()],
                'periodos':[{'anio':p.anio,'mes':p.mes,'estado':p.estado,'balance':balance(p)} for p in e.periodos.filter(tecnico=False)]})
        return Response(result)
