from datetime import datetime, time, timedelta
from uuid import UUID, uuid5, NAMESPACE_URL
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from comunidad.models import AreaComun, Comunicado, EventoReserva, Reserva

def ident(nombre):
    return uuid5(NAMESPACE_URL, 'edificare-demo-comunidad:' + nombre)

class Command(BaseCommand):
    help = 'Crea datos ficticios sin alterar registros existentes.'

    def add_arguments(self, parser):
        parser.add_argument('--admin-id', type=int, default=1)
        parser.add_argument('--residente1-id', type=int, default=2)
        parser.add_argument('--residente2-id', type=int, default=3)

    @transaction.atomic
    def handle(self, *args, **options):
        areas = [('salon','Salón de reuniones','SALON',30), ('parrilla1','Zona de parrillas 1','PARRILLA',10),
                 ('parrilla2','Zona de parrillas 2','PARRILLA',10), ('jardin','Jardín comunitario','JARDIN',20)]
        for key,nombre,tipo,capacidad in areas:
            AreaComun.objects.get_or_create(id=ident(key), defaults={'edificio_id':UUID(int=1),'nombre':nombre,'tipo':tipo,
                'descripcion':'Espacio comunitario de demostración.','capacidad':capacidad,'apertura':time(9),
                'cierre':time(21),'duracion_maxima_minutos':240,'reglamento':'Respetar el aforo y dejar limpio el espacio.'})
        AreaComun.objects.get_or_create(id=ident('otro-edificio'), defaults={'edificio_id':UUID(int=2),'nombre':'Salón del Mantaro',
            'tipo':'SALON','capacidad':15,'apertura':time(9),'cierre':time(20),'duracion_maxima_minutos':180})
        inicio = timezone.make_aware(datetime.combine(timezone.localdate()+timedelta(days=3),time(10)),timezone.get_current_timezone())
        for key,area,user,dep,offset,estado in [('reserva1','salon',options['residente1_id'],101,0,'CONFIRMADA'),('reserva2','parrilla1',options['residente2_id'],102,120,'PENDIENTE')]:
            desde = inicio + timedelta(minutes=offset)
            reserva, creada = Reserva.objects.get_or_create(id=ident(key), defaults={'area_id':ident(area),'usuario_id':user,'departamento_id':UUID(int=dep),
                'inicio':desde,'fin':desde+timedelta(hours=2),'motivo':'Reunión familiar ficticia','asistentes':5,
                'estado':estado,'administrador_id':options['admin_id'] if estado=='CONFIRMADA' else None})
            if creada:
                EventoReserva.objects.create(reserva=reserva, accion='SOLICITAR', actor_id=user, rol='RESIDENTE')
                if estado == 'CONFIRMADA':
                    EventoReserva.objects.create(reserva=reserva, accion='CONFIRMAR', actor_id=options['admin_id'], rol='ADMIN_EDIFICIO')
        noticias = [
            ('mantenimiento','Mantenimiento preventivo','Se programará una revisión preventiva de las instalaciones.','MANTENIMIENTO'),
            ('seguridad','Recomendaciones de seguridad','Recordamos mantener cerrados los accesos comunes.','SEGURIDAD'),
            ('reunion','Reunión de vecinos','La administración comunicará oportunamente la próxima reunión.','REUNION'),
            ('servicios','Uso responsable del agua','Agradecemos informar oportunamente cualquier fuga.','SERVICIOS')]
        for key,titulo,contenido,categoria in noticias:
            Comunicado.objects.get_or_create(id=ident('comunicado-'+key), defaults={'edificio_id':UUID(int=1),'titulo':titulo,
                'contenido':contenido,'categoria':categoria,'prioridad':'NORMAL','estado':'PUBLICADO','autor_id':options['admin_id'],'publicado':timezone.now()})
        self.stdout.write('Datos de comunidad comprobados; registros existentes conservados.')
