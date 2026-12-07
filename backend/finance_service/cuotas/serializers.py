from rest_framework import serializers
from .models import Cuota, Gasto, PeriodoMensual

class PeriodoSerializer(serializers.ModelSerializer):
    class Meta:
        model = PeriodoMensual
        fields = '__all__'
        read_only_fields = ['id', 'edificio', 'estado', 'creado', 'generado', 'administrador_id']

class GastoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Gasto
        fields = '__all__'
        read_only_fields = ['id', 'periodo', 'registrado', 'responsable_id']

class CuotaSerializer(serializers.ModelSerializer):
    numero_departamento = serializers.CharField(source='departamento.numero', read_only=True)
    anio = serializers.IntegerField(source='periodo.anio', read_only=True)
    mes = serializers.IntegerField(source='periodo.mes', read_only=True)
    class Meta:
        model = Cuota
        fields = ['id', 'recibo', 'numero_departamento', 'anio', 'mes', 'coeficiente_aplicado', 'monto', 'emitido', 'vencimiento', 'estado']
        read_only_fields = fields
