from rest_framework import serializers
from .models import Pago

class PagoSerializer(serializers.ModelSerializer):
    departamento = serializers.CharField(source='cuota.departamento.numero', read_only=True)
    periodo = serializers.UUIDField(source='cuota.periodo_id', read_only=True)
    recibo = serializers.UUIDField(source='cuota.recibo', read_only=True)
    class Meta:
        model = Pago
        fields = ['id','cuota','departamento','periodo','recibo','monto','fecha_pago','medio','codigo_operacion','entidad','comprobante',
                  'estado','registrado_por','validado_por','validado_en','motivo_rechazo','creado','modificado']
        read_only_fields = ['id','estado','registrado_por','validado_por','validado_en','motivo_rechazo','creado','modificado']
    def validate_codigo_operacion(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError('Ingrese un código de operación.')
        return value
