from uuid import UUID
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient
from seguridad.autenticacion import Identidad
from .models import ServicioAdicional

class ServiciosAdicionalesTests(TestCase):
    def setUp(self):
        self.ed=UUID(int=1)
        self.admin=Identidad(1,'ADMIN_EDIFICIO',self.ed,None)
        self.res=Identidad(2,'RESIDENTE',self.ed,UUID(int=101))
        self.otro=Identidad(3,'RESIDENTE',UUID(int=2),UUID(int=201))
        self.s=ServicioAdicional.objects.create(edificio_id=self.ed,nombre='Limpieza',tarifa='50')
        self.c=APIClient();self.c.force_authenticate(user=self.res)
        self.data={'servicio':str(self.s.id),'fecha':timezone.localdate().isoformat(),'detalle':'Prueba'}
    def test_catalogo_y_permisos(self):
        self.assertEqual(self.c.get('/api/servicios/').data['count'],1)
        self.assertEqual(self.c.post('/api/servicios/',{'nombre':'Otro','tarifa':'10'},format='json').status_code,403)
    def test_flujo_y_tarifa_historica(self):
        r=self.c.post('/api/solicitudes-servicios/',self.data,format='json');self.assertEqual(r.status_code,201)
        url=f"/api/solicitudes-servicios/{r.data['id']}/"
        self.assertEqual(self.c.patch(url,{'estado':'APROBADA'},format='json').status_code,403)
        self.c.force_authenticate(user=self.admin)
        self.assertEqual(self.c.patch(f'/api/servicios/{self.s.id}/',{'tarifa':'60'},format='json').status_code,200)
        r=self.c.patch(url,{'estado':'APROBADA'},format='json');self.assertEqual(r.status_code,200);self.assertEqual(r.data['tarifa_aplicada'],'50.00')
    def test_duplicidad(self):
        self.assertEqual(self.c.post('/api/solicitudes-servicios/',self.data,format='json').status_code,201)
        self.assertEqual(self.c.post('/api/solicitudes-servicios/',self.data,format='json').status_code,400)
    def test_aislamiento(self):
        self.c.force_authenticate(user=self.otro)
        self.assertEqual(self.c.get('/api/servicios/').data['count'],0)
        self.assertEqual(self.c.post('/api/solicitudes-servicios/',self.data,format='json').status_code,404)
