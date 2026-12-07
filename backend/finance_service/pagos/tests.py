from datetime import date
from decimal import Decimal
from unittest.mock import patch
from django.test import TestCase, TransactionTestCase
from rest_framework.test import APIClient
from seguridad.autenticacion import Identidad
from inmuebles.models import Edificio, Departamento
from cuotas.models import Cuota, Gasto, PeriodoMensual
from cuotas.servicios import prorratear
from .models import EventoPagoGasto, Pago
from .servicios import decidir_pago

class PagosTests(TestCase):
    def setUp(self):
        self.ed = Edificio.objects.create(nombre='Edificio', direccion='Jr. Prueba', departamento_geografico='Junín', provincia='Huancayo', distrito='Huancayo', pisos=5)
        self.periodo = PeriodoMensual.objects.create(edificio=self.ed, anio=2027, mes=1, vencimiento=date(2027,1,31), administrador_id=1)
        self.dptos = [Departamento.objects.create(edificio=self.ed, numero=str((i//2+1)*100+(i%2+1)), piso=i//2+1, area=80, coeficiente=Decimal('10.0000')) for i in range(10)]
        for cat, monto in [('AGUA','480.00'),('LUZ','720.00'),('VIGILANCIA','1800.00')]:
            Gasto.objects.create(periodo=self.periodo, categoria=cat, descripcion=cat, monto=Decimal(monto), fecha_gasto=date(2027,1,1), aprobado=True, responsable_id=1)
        prorratear(self.ed.id, self.periodo.id, generar=True)
        self.cuota = Cuota.objects.get(periodo=self.periodo, departamento=self.dptos[0])
        self.client = APIClient()
        self.admin = Identidad(1,'ADMIN_EDIFICIO',self.ed.id,None)
        self.residente = Identidad(2,'RESIDENTE',self.ed.id,self.dptos[0].id)
        self.client.force_authenticate(user=self.admin)
        self.url = '/api/pagos/'

    def registrar(self, codigo='OP-001', monto='300.00'):
        return self.client.post(self.url, {'cuota':str(self.cuota.id), 'monto':monto, 'fecha_pago':'2027-01-02',
            'medio':'YAPE', 'codigo_operacion':codigo}, format='json')

    def test_flujo_integral_balance(self):
        r = self.registrar()
        self.assertEqual(r.status_code,201)
        antes=self.client.get(f'/api/periodos/{self.periodo.id}/balance/').data
        self.assertEqual(Decimal(antes['ingresos_validados']),Decimal('0'))
        self.assertEqual(Decimal(antes['cuentas_pendientes']),Decimal('3000'))
        self.assertEqual(self.client.post(f"/api/pagos/{r.data['id']}/validar/",{},format='json').status_code,200)
        self.cuota.refresh_from_db()
        self.assertEqual(self.cuota.estado,'PAGADA')
        despues=self.client.get(f'/api/periodos/{self.periodo.id}/balance/').data
        self.assertEqual(Decimal(despues['ingresos_validados']),Decimal('300'))
        self.assertEqual(Decimal(despues['cuentas_pendientes']),Decimal('2700'))
        self.assertEqual(Decimal(despues['saldo_caja_periodo']),Decimal('300'))
        gasto=self.periodo.gastos.first()
        self.assertEqual(self.client.post(f'/api/periodos/{self.periodo.id}/gastos/{gasto.id}/pago/',{'pagado':True},format='json').status_code,200)
        self.assertEqual(EventoPagoGasto.objects.filter(gasto=gasto, pagado=True, administrador_id=1).count(),1)
        result=self.client.get(f'/api/periodos/{self.periodo.id}/balance/').data
        self.assertEqual(Decimal(result['egresos_pagados']),gasto.monto)
        self.assertEqual(Decimal(result['saldo_caja_periodo']),Decimal('300')-gasto.monto)

    def test_parcial_completo_y_repeticion(self):
        r=self.registrar(monto='100.00')
        self.assertEqual(self.client.post(f"/api/pagos/{r.data['id']}/validar/",{},format='json').status_code,200)
        self.cuota.refresh_from_db()
        self.assertEqual(self.cuota.estado,'PARCIAL')
        self.assertEqual(self.client.post(f"/api/pagos/{r.data['id']}/validar/",{},format='json').status_code,400)
        s=self.registrar('OP-002','200.00')
        self.assertEqual(self.client.post(f"/api/pagos/{s.data['id']}/validar/",{},format='json').status_code,200)
        self.cuota.refresh_from_db()
        self.assertEqual(self.cuota.estado,'PAGADA')

    def test_monto_y_duplicado(self):
        self.assertEqual(self.registrar(monto='-1').status_code,400)
        self.assertEqual(self.registrar().status_code,201)
        self.assertEqual(self.registrar('op-001').status_code,400)
        self.assertEqual(self.client.get('/api/pagos/?search=OP-001').data['count'],1)
        self.assertEqual(self.client.get('/api/pagos/?search=NO-EXISTE').data['count'],0)

    def test_sobrepago_pendiente_y_rechazo(self):
        a=self.registrar('a','200.00'); b=self.registrar('b','200.00')
        self.assertEqual(self.client.post(f"/api/pagos/{a.data['id']}/validar/",{},format='json').status_code,200)
        self.assertEqual(self.client.post(f"/api/pagos/{b.data['id']}/validar/",{},format='json').status_code,400)
        self.assertEqual(self.client.post(f"/api/pagos/{b.data['id']}/rechazar/",{'motivo':'Referencia incorrecta'},format='json').status_code,200)

    def test_residente_aislamiento_y_privacidad(self):
        self.client.force_authenticate(user=self.residente)
        pago=self.registrar()
        self.assertEqual(pago.status_code,201)
        self.assertEqual(self.client.post(f"/api/pagos/{pago.data['id']}/validar/",{},format='json').status_code,403)
        otra=Cuota.objects.filter(periodo=self.periodo).exclude(pk=self.cuota.pk).first()
        data={'cuota':str(otra.pk),'monto':'1.00','fecha_pago':'2027-01-02','medio':'YAPE','codigo_operacion':'otra'}
        self.assertEqual(self.client.post(self.url,data,format='json').status_code,404)
        self.assertEqual(self.client.get(f'/api/periodos/{self.periodo.id}/recaudacion/').status_code,403)
        result=self.client.get(f'/api/periodos/{self.periodo.id}/balance/')
        self.assertEqual(result.status_code,200)
        self.assertNotIn('pagos',result.data)

    def test_reversion_por_error(self):
        r=self.registrar(monto='100.00')
        with patch('pagos.models.Pago.save',side_effect=RuntimeError('error')):
            with self.assertRaises(RuntimeError):
                decidir_pago(self.ed.id,r.data['id'],1,'VALIDADO')
        self.cuota.refresh_from_db()
        self.assertEqual(self.cuota.estado,'PENDIENTE')
        self.assertEqual(Pago.objects.get(pk=r.data['id']).estado,'PENDIENTE_VALIDACION')

    def test_recibo_refleja_pago_y_vencimiento(self):
        r=self.registrar(monto='100.00')
        self.client.post(f"/api/pagos/{r.data['id']}/validar/",{},format='json')
        self.client.force_authenticate(user=self.residente)
        recibo=self.client.get('/api/recibos/').data[0]
        self.assertEqual(Decimal(recibo['pagado']),Decimal('100'))
        self.assertEqual(Decimal(recibo['saldo_pendiente']),Decimal('200'))
        self.assertEqual(recibo['estado'],'PARCIAL')

    def test_edificio_ajeno_y_pago_inmutable(self):
        otro=Edificio.objects.create(nombre='Otro',direccion='Jr. Otro',departamento_geografico='Junín',provincia='Huancayo',distrito='Huancayo',pisos=1)
        dep=Departamento.objects.create(edificio=otro,numero='101',piso=1,area=80,coeficiente=100)
        periodo=PeriodoMensual.objects.create(edificio=otro,anio=2027,mes=1,vencimiento=date(2027,1,31),administrador_id=3)
        cuota=Cuota.objects.create(periodo=periodo,departamento=dep,coeficiente_aplicado=100,monto=300,vencimiento=date(2027,1,31))
        data={'cuota':str(cuota.pk),'monto':'1.00','fecha_pago':'2027-01-02','medio':'YAPE','codigo_operacion':'ajeno'}
        self.assertEqual(self.client.post(self.url,data,format='json').status_code,404)
        pago=self.registrar()
        self.assertEqual(self.client.post(f"/api/pagos/{pago.data['id']}/validar/",{},format='json').status_code,200)
        self.assertEqual(self.client.patch(f"/api/pagos/{pago.data['id']}/",{'monto':'1.00'},format='json').status_code,405)
        self.assertEqual(self.client.delete(f"/api/pagos/{pago.data['id']}/").status_code,405)

    def test_periodo_tecnico_excluido(self):
        self.periodo.tecnico=True
        self.periodo.save()
        self.assertEqual(len(self.client.get('/api/balance/').data),0)
        self.assertEqual(self.client.get(f'/api/periodos/{self.periodo.id}/balance/').status_code,404)
        self.client.force_authenticate(user=self.residente)
        self.assertEqual(len(self.client.get('/api/recibos/').data),0)


class ConcurrenciaPagosTests(TransactionTestCase):
    def test_dos_validaciones_no_sobrepagan(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Barrier
        from django.db import close_old_connections
        from rest_framework.exceptions import ValidationError
        ed=Edificio.objects.create(nombre='Prueba',direccion='Jr. 1',departamento_geografico='Junín',provincia='Huancayo',distrito='Huancayo',pisos=1)
        dep=Departamento.objects.create(edificio=ed,numero='101',piso=1,area=80,coeficiente=Decimal('100'))
        periodo=PeriodoMensual.objects.create(edificio=ed,anio=2027,mes=1,vencimiento=date(2027,1,31),administrador_id=1)
        cuota=Cuota.objects.create(periodo=periodo,departamento=dep,coeficiente_aplicado=100,monto=Decimal('300'),vencimiento=date(2027,1,31))
        pagos=[Pago.objects.create(edificio=ed,cuota=cuota,monto=Decimal('200'),fecha_pago=date(2027,1,1),medio='YAPE',codigo_operacion=str(i),registrado_por=1) for i in range(2)]
        barrera=Barrier(2)
        def validar(pk):
            close_old_connections()
            try:
                barrera.wait(timeout=5)
                try:
                    decidir_pago(ed.id,pk,1,'VALIDADO')
                    return 'validado'
                except ValidationError:
                    return 'rechazado'
            finally:
                close_old_connections()
        with ThreadPoolExecutor(max_workers=2) as pool:
            result=list(pool.map(validar,[p.id for p in pagos]))
        self.assertCountEqual(result,['validado','rechazado'])
        self.assertEqual(Pago.objects.filter(estado='VALIDADO').count(),1)
