from datetime import timedelta
from django.utils import timezone
from rest_framework import serializers
from .models import AreaComun, Comunicado, EventoReserva, Reserva

class AreaSerializer(serializers.ModelSerializer):
    class Meta:
        model = AreaComun
        fields = '__all__'
        read_only_fields = ['id', 'edificio_id', 'creado', 'modificado']
    def validate_nombre(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError('El nombre es obligatorio.')
        query = AreaComun.objects.filter(edificio_id=self.context['request'].user.edificio_id, nombre__iexact=value)
        if self.instance:
            query = query.exclude(pk=self.instance.pk)
        if query.exists():
            raise serializers.ValidationError('Ya existe un área con ese nombre.')
        return value
    def validate(self, attrs):
        apertura = attrs.get('apertura', self.instance.apertura if self.instance else None)
        cierre = attrs.get('cierre', self.instance.cierre if self.instance else None)
        if apertura and cierre and apertura >= cierre:
            raise serializers.ValidationError('La apertura debe ser anterior al cierre.')
        return attrs

class ReservaSerializer(serializers.ModelSerializer):
    area_nombre = serializers.CharField(source='area.nombre', read_only=True)
    class Meta:
        model = Reserva
        fields = '__all__'
        read_only_fields = ['id', 'departamento_id', 'usuario_id', 'estado', 'administrador_id', 'motivo_resolucion', 'creado', 'modificado', 'tarifa_aplicada']

def validar_reserva(area, inicio, fin, asistentes):
    if not area.activo:
        raise serializers.ValidationError('El área está inactiva.')
    if inicio <= timezone.now() or inicio >= fin:
        raise serializers.ValidationError('El horario debe ser futuro y el inicio anterior al fin.')
    inicio_local = timezone.localtime(inicio)
    fin_local = timezone.localtime(fin)
    if inicio_local.date() != fin_local.date() or inicio_local.time() < area.apertura or fin_local.time() > area.cierre:
        raise serializers.ValidationError('El horario debe estar dentro del horario de apertura del mismo día.')
    if fin - inicio > timedelta(minutes=area.duracion_maxima_minutos):
        raise serializers.ValidationError('La duración supera el máximo permitido.')
    if asistentes < 1 or asistentes > area.capacidad:
        raise serializers.ValidationError('La cantidad de asistentes supera la capacidad o es inválida.')

class ComunicadoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comunicado
        fields = '__all__'
        read_only_fields = ['id', 'edificio_id', 'estado', 'autor_id', 'creado', 'publicado', 'modificado']

class EventoReservaSerializer(serializers.ModelSerializer):
    class Meta:
        model = EventoReserva
        fields = ['accion', 'actor_id', 'rol', 'motivo', 'creado']
