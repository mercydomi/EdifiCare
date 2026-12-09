from datetime import datetime, time, timedelta
from io import StringIO
from uuid import UUID
from django.core.management import call_command
from django.test import TestCase, TransactionTestCase
from django.utils import timezone
from rest_framework.test import APIClient
from seguridad.autenticacion import Identidad
from .models import AreaComun, Comunicado, Reserva, ServicioAdicional

class ComunidadTests(TestCase):
    def setUp(self):
        self.edificio=UUID(int=1)
        self.admin=Identidad(1,'ADMIN_EDIFICIO',self.edificio,None)
        self.residente=Identidad(2,'RESIDENTE',self.edificio,UUID(int=101))
        self.otro=Identidad(3,'RESIDENTE',self.edificio,UUID(int=102))
        self.client=APIClient()
        self.area=AreaComun.objects.create(edificio_id=self.edificio,nombre='Salón',tipo='SALON',capacidad=10,apertura=time(9),cierre=time(20),duracion_maxima_minutos=180)
        self.inicio=timezone.make_aware(datetime.combine(timezone.localdate()+timedelta(days=3),time(12)),timezone.get_current_timezone())
        self.data={'area':str(self.area.id),'inicio':self.inicio.isoformat(),'fin':(self.inicio+timedelta(hours=2)).isoformat(),'motivo':'Reunión','asistentes':5}
        self.client.force_authenticate(user=self.residente)

    def test_crear_y_confirmar(self):
        r=self.client.post('/api/reservas/',self.data,format='json')
        self.assertEqual(r.status_code,201)
        self.client.force_authenticate(user=self.admin)
        self.assertEqual(self.client.post(f"/api/reservas/{r.data['id']}/confirmar/",{},format='json').status_code,200)

    def test_pasada_horario_capacidad_inactiva(self):
        pasada=timezone.now()-timedelta(days=1)
        self.assertEqual(self.client.post('/api/reservas/',{**self.data,'inicio':pasada.isoformat()},format='json').status_code,400)
        self.assertEqual(self.client.post('/api/reservas/',{**self.data,'fin':self.inicio.isoformat()},format='json').status_code,400)
        self.assertEqual(self.client.post('/api/reservas/',{**self.data,'asistentes':11},format='json').status_code,400)
        self.area.activo=False;self.area.save()
        self.assertEqual(self.client.post('/api/reservas/',self.data,format='json').status_code,400)

    def test_horario_apertura_y_duracion(self):
        self.assertEqual(self.client.post('/api/reservas/',{**self.data,'fin':(self.inicio+timedelta(hours=4)).isoformat()},format='json').status_code,400)
        inicio=self.inicio.replace(hour=7)
        self.assertEqual(self.client.post('/api/reservas/',{**self.data,'inicio':inicio.isoformat()},format='json').status_code,400)

    def test_solape_y_calendario_sin_datos_personales(self):
        reserva=self.client.post('/api/reservas/',self.data,format='json').data
        self.client.force_authenticate(user=self.admin)
        self.client.post(f"/api/reservas/{reserva['id']}/confirmar/",{},format='json')
        self.client.force_authenticate(user=self.otro)
        self.assertEqual(self.client.post('/api/reservas/',self.data,format='json').status_code,400)
        local=timezone.localtime(self.inicio)
        resultado=self.client.get(f'/api/calendario/?anio={local.year}&mes={local.month}')
        self.assertEqual(resultado.status_code,200)
        self.assertEqual(len(resultado.data),1)
        self.assertNotIn('usuario_id',resultado.data[0])
        self.assertNotIn('departamento_id',resultado.data[0])

    def test_cancelacion_y_aislamiento_residente(self):
        reserva=self.client.post('/api/reservas/',self.data,format='json').data
        self.client.force_authenticate(user=self.otro)
        self.assertEqual(self.client.get('/api/reservas/').data['count'],0)
        self.assertEqual(self.client.post(f"/api/reservas/{reserva['id']}/cancelar/",{},format='json').status_code,404)
        self.client.force_authenticate(user=self.residente)
        self.assertEqual(self.client.post(f"/api/reservas/{reserva['id']}/cancelar/",{},format='json').status_code,200)
        eventos=self.client.get(f"/api/reservas/{reserva['id']}/historial/")
        self.assertEqual([x['accion'] for x in eventos.data],['SOLICITAR','CANCELAR'])

    def test_administrador_rechaza(self):
        reserva=self.client.post('/api/reservas/',self.data,format='json').data
        self.assertEqual(self.client.post(f"/api/reservas/{reserva['id']}/rechazar/",{'motivo':'No'},format='json').status_code,403)
        self.client.force_authenticate(user=self.admin)
        self.assertEqual(self.client.post(f"/api/reservas/{reserva['id']}/rechazar/",{'motivo':'Mantenimiento'},format='json').data['estado'],'RECHAZADA')

    def test_finalizar_solo_confirmada_y_terminada(self):
        reserva=Reserva.objects.create(area=self.area,departamento_id=UUID(int=101),usuario_id=2,
            inicio=timezone.now()-timedelta(hours=3),fin=timezone.now()-timedelta(hours=2),
            motivo='Actividad',asistentes=2,estado='CONFIRMADA')
        self.assertEqual(self.client.post(f'/api/reservas/{reserva.id}/finalizar/',{},format='json').status_code,403)
        self.client.force_authenticate(user=self.admin)
        self.assertEqual(self.client.post(f'/api/reservas/{reserva.id}/finalizar/',{},format='json').data['estado'],'FINALIZADA')

    def test_aislamiento_edificios(self):
        area=AreaComun.objects.create(edificio_id=UUID(int=2),nombre='Otro',tipo='SALON',capacidad=10,apertura=time(9),cierre=time(20),duracion_maxima_minutos=120)
        self.assertEqual(self.client.get(f'/api/areas/{area.id}/').status_code,404)
        self.assertEqual(self.client.post('/api/reservas/',{**self.data,'area':str(area.id)},format='json').status_code,404)

    def test_duplicada_y_restriccion_de_base(self):
        from django.db import IntegrityError, transaction
        self.assertEqual(self.client.post('/api/reservas/',self.data,format='json').status_code,201)
        self.assertEqual(self.client.post('/api/reservas/',self.data,format='json').status_code,400)
        Reserva.objects.create(area=self.area,departamento_id=UUID(int=101),usuario_id=2,
            inicio=self.inicio+timedelta(hours=4),fin=self.inicio+timedelta(hours=5),motivo='Uno',asistentes=2,estado='CONFIRMADA')
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Reserva.objects.create(area=self.area,departamento_id=UUID(int=102),usuario_id=3,
                    inicio=self.inicio+timedelta(hours=4,minutes=30),fin=self.inicio+timedelta(hours=5,minutes=30),motivo='Dos',asistentes=2,estado='CONFIRMADA')

    def test_crear_area_y_validaciones(self):
        self.client.force_authenticate(user=self.admin)
        data={'nombre':'Parrilla','tipo':'PARRILLA','capacidad':5,'apertura':'09:00','cierre':'21:00','duracion_maxima_minutos':120}
        r=self.client.post('/api/areas/',data,format='json')
        self.assertEqual(r.status_code,201)
        self.assertEqual(self.client.patch(f"/api/areas/{r.data['id']}/",{'capacidad':0},format='json').status_code,400)
        self.assertEqual(self.client.patch(f"/api/areas/{r.data['id']}/",{'cierre':'08:00'},format='json').status_code,400)
        self.assertEqual(self.client.patch(f"/api/areas/{r.data['id']}/",{'capacidad':6},format='json').status_code,200)

    def test_publicacion_archivo_y_visibilidad(self):
        self.client.force_authenticate(user=self.admin)
        r=self.client.post('/api/comunicados/',{'titulo':'Reunión','contenido':'Información','categoria':'REUNION','prioridad':'NORMAL'},format='json')
        self.assertEqual(r.status_code,201)
        self.client.force_authenticate(user=self.residente)
        self.assertEqual(self.client.get('/api/comunicados/').data['count'],0)
        self.assertEqual(self.client.post(f"/api/comunicados/{r.data['id']}/publicar/",{},format='json').status_code,403)
        self.client.force_authenticate(user=self.admin)
        self.assertEqual(self.client.post(f"/api/comunicados/{r.data['id']}/publicar/",{},format='json').status_code,200)
        self.client.force_authenticate(user=self.residente)
        self.assertEqual(self.client.get('/api/comunicados/').data['count'],1)
        self.client.force_authenticate(user=self.admin)
        self.assertEqual(self.client.post(f"/api/comunicados/{r.data['id']}/archivar/",{},format='json').status_code,200)
        self.client.force_authenticate(user=self.residente)
        self.assertEqual(self.client.get('/api/comunicados/').data['count'],0)

    def test_comunicado_vencido_y_ajeno(self):
        for building,expiry in [(self.edificio,timezone.now()-timedelta(days=1)),(UUID(int=2),None)]:
            Comunicado.objects.create(edificio_id=building,titulo='Aviso',contenido='Texto',categoria='GENERAL',prioridad='NORMAL',estado='PUBLICADO',autor_id=1,publicado=timezone.now(),vigente_hasta=expiry)
        self.assertEqual(self.client.get('/api/comunicados/').data['count'],0)

    def test_demo_idempotente(self):
        call_command('crear_comunidad_demo',stdout=StringIO())
        counts=(AreaComun.objects.count(),Reserva.objects.count(),Comunicado.objects.count())
        call_command('crear_comunidad_demo',stdout=StringIO())
        self.assertEqual((AreaComun.objects.count(),Reserva.objects.count(),Comunicado.objects.count()),counts)

    def test_crear_servicios_fabre_es_idempotente_y_no_sobrescribe(self):
        brindizi = UUID(int=11)
        wabi = UUID(int=12)
        call_command('crear_servicios_fabre', '--brindizi', str(brindizi), '--wabi', str(wabi), stdout=StringIO())
        servicio = ServicioAdicional.objects.get(edificio_id=brindizi, nombre='Limpieza de departamento')
        servicio.tarifa = 99
        servicio.descripcion = 'Tarifa personalizada'
        servicio.save()

        salida = StringIO()
        call_command('crear_servicios_fabre', '--brindizi', str(brindizi), '--wabi', str(wabi), stdout=salida)

        servicio.refresh_from_db()
        self.assertEqual(ServicioAdicional.objects.filter(edificio_id=brindizi).count(), 2)
        self.assertEqual(ServicioAdicional.objects.filter(edificio_id=wabi).count(), 3)
        self.assertEqual(str(servicio.tarifa), '99.00')
        self.assertEqual(servicio.descripcion, 'Tarifa personalizada')
        self.assertIn('0 nuevos, 5 existentes sin cambios', salida.getvalue())


class ConcurrenciaReservasTests(TransactionTestCase):
    def test_dos_confirmaciones_no_solapan(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Barrier
        from django.db import close_old_connections
        from rest_framework.exceptions import ValidationError
        from .servicios import resolver_reserva
        ed=UUID(int=1);admin=Identidad(1,'ADMIN_EDIFICIO',ed,None)
        area=AreaComun.objects.create(edificio_id=ed,nombre='Área',tipo='SALON',capacidad=10,apertura=time(9),cierre=time(20),duracion_maxima_minutos=180)
        inicio=timezone.make_aware(datetime.combine(timezone.localdate()+timedelta(days=2),time(12)),timezone.get_current_timezone())
        rs=[Reserva.objects.create(area=area,departamento_id=UUID(int=100+i),usuario_id=i,inicio=inicio,fin=inicio+timedelta(hours=1),motivo='Prueba',asistentes=2) for i in (1,2)]
        barrier=Barrier(2)
        def confirmar(pk):
            close_old_connections()
            try:
                barrier.wait(timeout=5)
                try: resolver_reserva(admin,pk,'confirmar');return 'confirmada'
                except ValidationError: return 'rechazada'
            finally: close_old_connections()
        with ThreadPoolExecutor(max_workers=2) as executor:
            resultado=list(executor.map(confirmar,[r.id for r in rs]))
        self.assertCountEqual(resultado,['confirmada','rechazada'])
        self.assertEqual(Reserva.objects.filter(estado='CONFIRMADA').count(),1)
