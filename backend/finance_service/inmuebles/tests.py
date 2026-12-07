from decimal import Decimal
from uuid import UUID
from django.test import TestCase
from rest_framework.test import APIClient
from seguridad.autenticacion import Identidad
from .models import Edificio, Departamento
from unittest.mock import patch
from django.core.management import call_command
from io import StringIO

class InmueblesTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.ed = Edificio.objects.create(id=UUID(int=1), nombre='Los Álamos', direccion='Jr. Prueba 1',
            departamento_geografico='Junín', provincia='Huancayo', distrito='Huancayo', pisos=5)
        self.otro = Edificio.objects.create(id=UUID(int=2), nombre='Otro', direccion='Jr. Prueba 2',
            departamento_geografico='Junín', provincia='Huancayo', distrito='Huancayo', pisos=5)
        self.d = Departamento.objects.create(id=UUID(int=101), edificio=self.ed, numero='101', piso=1, area=Decimal('80'), coeficiente=Decimal('10'))
        self.externo = Departamento.objects.create(id=UUID(int=201), edificio=self.otro, numero='201', piso=2, area=Decimal('80'), coeficiente=Decimal('100'))
        self.admin = Identidad(1, 'ADMIN_EDIFICIO', self.ed.id, None)
        self.residente = Identidad(2, 'RESIDENTE', self.ed.id, self.d.id)
        self.client.force_authenticate(user=self.admin)
        self.payload = {'numero':'102', 'piso':1, 'area':'85.00', 'coeficiente':'10.0000'}

    def test_creacion_y_consulta(self):
        self.assertEqual(self.client.post('/api/departamentos/', self.payload, format='json').status_code, 201)
        self.assertEqual(self.client.get('/api/edificio/').data['nombre'], 'Los Álamos')
        self.assertEqual(self.client.get('/api/departamentos/').data['count'], 2)

    def test_duplicado_y_area_invalida(self):
        self.assertEqual(self.client.post('/api/departamentos/', {**self.payload, 'numero':'101'}, format='json').status_code, 400)
        self.assertEqual(self.client.post('/api/departamentos/', {**self.payload, 'area':'-1'}, format='json').status_code, 400)

    def test_coeficiente_y_piso_invalidos(self):
        self.assertEqual(self.client.post('/api/departamentos/', {**self.payload, 'coeficiente':'101'}, format='json').status_code, 400)
        self.assertEqual(self.client.post('/api/departamentos/', {**self.payload, 'piso':6}, format='json').status_code, 400)

    def test_editar_y_desactivar(self):
        r = self.client.patch(f'/api/departamentos/{self.d.id}/', {'activo':False, 'area':'95.00'}, format='json')
        self.assertEqual(r.status_code, 200)
        self.d.refresh_from_db()
        self.assertFalse(self.d.activo)

    def test_busqueda_filtro_paginacion(self):
        r = self.client.get('/api/departamentos/?search=101&piso=1&activo=true&page_size=1')
        self.assertEqual(r.data['count'], 1)
        self.assertEqual(len(r.data['results']), 1)

    def test_aislamiento_y_residente(self):
        self.assertEqual(self.client.get(f'/api/departamentos/{self.externo.id}/').status_code, 404)
        self.client.force_authenticate(user=self.residente)
        self.assertEqual(self.client.get('/api/departamentos/').data['count'], 1)
        self.assertEqual(self.client.post('/api/departamentos/', self.payload, format='json').status_code, 403)

    def test_indicadores(self):
        self.assertEqual(self.client.get('/api/departamentos/indicadores/').data, {'total':1, 'activos':1, 'inactivos':0})

    def test_validacion_interna_activo_y_aislamiento(self):
        self.client.force_authenticate(user=None)
        url = f'/api/interno/edificios/{self.ed.id}/departamentos/{self.d.id}/'
        with patch.dict('os.environ', {'FINANCE_INTERNAL_TOKEN': 'solo-prueba'}):
            self.assertEqual(self.client.get(url).status_code, 403)
            self.assertEqual(self.client.get(url, HTTP_X_INTERNAL_TOKEN='solo-prueba').status_code, 200)
            ajeno = f'/api/interno/edificios/{self.ed.id}/departamentos/{self.externo.id}/'
            self.assertEqual(self.client.get(ajeno, HTTP_X_INTERNAL_TOKEN='solo-prueba').status_code, 404)
            self.d.activo = False
            self.d.save()
            self.assertEqual(self.client.get(url, HTTP_X_INTERNAL_TOKEN='solo-prueba').status_code, 404)

    def test_datos_demo_idempotentes(self):
        call_command('crear_inmuebles_demo', stdout=StringIO())
        total = Departamento.objects.count()
        call_command('crear_inmuebles_demo', stdout=StringIO())
        self.assertEqual(Departamento.objects.count(), total)
