from datetime import date
from decimal import Decimal
from unittest.mock import patch
from uuid import UUID
from django.db import IntegrityError, transaction
from django.test import TestCase, TransactionTestCase
from rest_framework.exceptions import ValidationError
from rest_framework.test import APIClient
from seguridad.autenticacion import Identidad
from inmuebles.models import Edificio, Departamento
from .models import Cuota, Gasto, PeriodoMensual
from .servicios import prorratear

class CuotasTests(TestCase):
    def setUp(self):
        self.ed = Edificio.objects.create(nombre='Edificio', direccion='Jr. Prueba', departamento_geografico='Junín', provincia='Huancayo', distrito='Huancayo', pisos=2)
        self.d1 = Departamento.objects.create(edificio=self.ed, numero='101', piso=1, area=80, coeficiente=Decimal('33.3333'))
        self.d2 = Departamento.objects.create(edificio=self.ed, numero='102', piso=1, area=80, coeficiente=Decimal('33.3333'))
        self.d3 = Departamento.objects.create(edificio=self.ed, numero='201', piso=2, area=80, coeficiente=Decimal('33.3334'))
        self.p = PeriodoMensual.objects.create(edificio=self.ed, anio=2026, mes=1, vencimiento=date(2026,1,31), administrador_id=1)
        self.g = Gasto.objects.create(periodo=self.p, categoria='AGUA', descripcion='Agua', monto=Decimal('1.00'), fecha_gasto=date(2026,1,1), aprobado=True, responsable_id=1)
        self.client = APIClient()
        self.client.force_authenticate(user=Identidad(1, 'ADMIN_EDIFICIO', self.ed.id, None))

    def test_preview_exacta_sin_escritura(self):
        result = prorratear(self.ed.id, self.p.id)
        self.assertEqual(sum(Decimal(x['monto']) for x in result['departamentos']), Decimal('1.00'))
        self.assertEqual([Decimal(x['monto']) for x in result['departamentos']], [Decimal('.33'), Decimal('.33'), Decimal('.34')])
        self.assertEqual(Cuota.objects.count(), 0)
        self.p.refresh_from_db()
        self.assertEqual(self.p.estado, 'BORRADOR')

    def test_generacion_y_repeticion(self):
        prorratear(self.ed.id, self.p.id, generar=True)
        self.assertEqual(Cuota.objects.count(), 3)
        with self.assertRaises(ValidationError):
            prorratear(self.ed.id, self.p.id, generar=True)
        self.assertEqual(Cuota.objects.count(), 3)

    def test_coeficiente_inconsistente(self):
        self.d1.coeficiente = Decimal('20')
        self.d1.save()
        with self.assertRaises(ValidationError):
            prorratear(self.ed.id, self.p.id, generar=True)
        self.assertFalse(Cuota.objects.exists())

    def test_inactivo_excluido_y_suma_validada(self):
        self.d1.activo = False
        self.d1.save()
        with self.assertRaises(ValidationError):
            prorratear(self.ed.id, self.p.id, generar=True)
        self.assertFalse(Cuota.objects.exists())

    def test_reversion_ante_error(self):
        with patch('cuotas.servicios.Cuota.objects.bulk_create', side_effect=RuntimeError('error')):
            with self.assertRaises(RuntimeError):
                prorratear(self.ed.id, self.p.id, generar=True)
        self.p.refresh_from_db()
        self.assertEqual(self.p.estado, 'BORRADOR')
        self.assertFalse(Cuota.objects.exists())

    def test_historico_y_modificacion_posterior(self):
        prorratear(self.ed.id, self.p.id, generar=True)
        self.d1.coeficiente = Decimal('20')
        self.d1.save()
        self.assertEqual(Cuota.objects.get(departamento=self.d1).coeficiente_aplicado, Decimal('33.3333'))
        self.assertEqual(self.client.patch(f'/api/periodos/{self.p.id}/gastos/{self.g.id}/', {'monto':'3.00'}, format='json').status_code, 400)

    def test_duplicado_periodo(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                PeriodoMensual.objects.create(edificio=self.ed, anio=2026, mes=1, vencimiento=date(2026,1,31), administrador_id=1)

    def test_residente_solo_sus_recibos(self):
        prorratear(self.ed.id, self.p.id, generar=True)
        self.client.force_authenticate(user=Identidad(2, 'RESIDENTE', self.ed.id, self.d1.id))
        self.assertEqual(self.client.get('/api/recibos/').status_code, 200)
        self.assertEqual(len(self.client.get('/api/recibos/').data), 1)
        self.assertEqual(self.client.post(f'/api/periodos/{self.p.id}/generar/').status_code, 403)

    def test_gasto_invalido(self):
        r = self.client.post(f'/api/periodos/{self.p.id}/gastos/', {'categoria':'AGUA','descripcion':'Otro','monto':'-1','fecha_gasto':'2026-01-01'}, format='json')
        self.assertEqual(r.status_code, 400)

    def test_otro_edificio_no_accesible(self):
        otro = Edificio.objects.create(nombre='Otro', direccion='Jr. 2', departamento_geografico='Junín', provincia='Huancayo', distrito='Huancayo', pisos=1)
        periodo = PeriodoMensual.objects.create(edificio=otro, anio=2026, mes=1, vencimiento=date(2026,1,31), administrador_id=3)
        self.assertEqual(self.client.get(f'/api/periodos/{periodo.id}/').status_code, 404)
        self.assertEqual(self.client.get(f'/api/periodos/{periodo.id}/gastos/').status_code, 404)

    def test_solo_gastos_aprobados(self):
        Gasto.objects.create(periodo=self.p, categoria='LUZ', descripcion='No aprobado', monto=Decimal('9.00'), fecha_gasto=date(2026,1,1), aprobado=False, responsable_id=1)
        self.assertEqual(Decimal(prorratear(self.ed.id, self.p.id)['gastos_aprobados']), Decimal('1.00'))

    def test_empate_se_resuelve_por_numero(self):
        self.d1.coeficiente = self.d2.coeficiente = Decimal('50')
        self.d1.save()
        self.d2.save()
        self.d3.activo = False
        self.d3.save()
        self.g.monto = Decimal('0.01')
        self.g.save()
        result = prorratear(self.ed.id, self.p.id)
        self.assertEqual([(x['numero'], x['monto']) for x in result['departamentos']], [('101', '0.01'), ('102', '0.00')])


class ConcurrenciaTests(TransactionTestCase):
    def test_generacion_concurrente(self):
        from concurrent.futures import ThreadPoolExecutor
        from django.db import close_old_connections
        from threading import Barrier
        ed = Edificio.objects.create(nombre='Concurrencia', direccion='Jr. Prueba', departamento_geografico='Junín', provincia='Huancayo', distrito='Huancayo', pisos=1)
        Departamento.objects.create(edificio=ed, numero='101', piso=1, area=80, coeficiente=Decimal('100.0000'))
        periodo = PeriodoMensual.objects.create(edificio=ed, anio=2026, mes=1, vencimiento=date(2026,1,31), administrador_id=1)
        Gasto.objects.create(periodo=periodo, categoria='AGUA', descripcion='Agua', monto=Decimal('1.00'), fecha_gasto=date(2026,1,1), aprobado=True, responsable_id=1)
        barrier = Barrier(2)
        def generar_una():
            close_old_connections()
            try:
                barrier.wait(timeout=5)
                try:
                    prorratear(ed.id, periodo.id, generar=True)
                    return 'generado'
                except ValidationError:
                    return 'rechazado'
            finally:
                close_old_connections()
        with ThreadPoolExecutor(max_workers=2) as pool:
            resultados = list(pool.map(lambda _: generar_una(), range(2)))
        self.assertCountEqual(resultados, ['generado', 'rechazado'])
        self.assertEqual(Cuota.objects.filter(periodo=periodo).count(), 1)
