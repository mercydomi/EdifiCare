from rest_framework import serializers
from .models import Departamento, Edificio

class EdificioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Edificio
        fields = '__all__'
        read_only_fields = ['id', 'creado', 'modificado']

class DepartamentoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Departamento
        fields = '__all__'
        read_only_fields = ['id', 'edificio', 'creado', 'modificado']

    def validate_numero(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError('El número es obligatorio.')
        edificio = self.context['request'].user.edificio_id
        query = Departamento.objects.filter(edificio_id=edificio, numero__iexact=value)
        if self.instance:
            query = query.exclude(pk=self.instance.pk)
        if query.exists():
            raise serializers.ValidationError('Ya existe un departamento con ese número.')
        return value

    def validate(self, attrs):
        edificio = Edificio.objects.filter(pk=self.context['request'].user.edificio_id, activo=True).first()
        if not edificio:
            raise serializers.ValidationError('El edificio autorizado no está disponible.')
        piso = attrs.get('piso', self.instance.piso if self.instance else None)
        if piso and piso > edificio.pisos:
            raise serializers.ValidationError({'piso': 'El piso supera los pisos del edificio.'})
        return attrs
