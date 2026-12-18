import re

from rest_framework import serializers
from taller.models import Cliente, CategoriaServicio, Vehiculo, OrdenTrabajo


class ClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cliente
        fields = '__all__'
        extra_kwargs = {
            'rut': {'validators': []},
            'correo': {'validators': []},
        }

    def validate_rut(self, value):
        if re.search(r'\s', value):
            raise serializers.ValidationError('El RUT no debe contener espacios.')

        rut = value.replace('.', '').upper()

        if not re.fullmatch(r'\d{7,8}-[0-9K]', rut):
            raise serializers.ValidationError(
                'Formato de RUT inválido. Use el formato 12345678-9 (con guion y dígito verificador).'
            )

        existe = Cliente.objects.filter(rut=rut)
        if self.instance:
            existe = existe.exclude(pk=self.instance.pk)
        if existe.exists():
            raise serializers.ValidationError('Ya existe un cliente con este RUT.')

        return rut

    def validate_correo(self, value):
        correo = value.strip().lower()
        existe = Cliente.objects.filter(correo=correo)
        if self.instance:
            existe = existe.exclude(pk=self.instance.pk)
        if existe.exists():
            raise serializers.ValidationError('Ya existe un cliente con este correo.')
        return correo


class CategoriaServicioSerializer(serializers.ModelSerializer):
    class Meta:
        model = CategoriaServicio
        fields = '__all__'


class VehiculoSerializer(serializers.ModelSerializer):
    propietario_nombre = serializers.CharField(source='propietario.nombre', read_only=True)
    propietario_rut = serializers.CharField(source='propietario.rut', read_only=True)

    class Meta:
        model = Vehiculo
        fields = [
            'id', 'patente', 'marca', 'modelo', 'anio',
            'propietario', 'propietario_nombre', 'propietario_rut',
        ]
        extra_kwargs = {
            'patente': {'validators': []},
        }

    def validate_patente(self, value):
        patente = value.upper().replace(' ', '').replace('-', '')

        if not patente.isalnum() or len(patente) < 6:
            raise serializers.ValidationError(
                'La patente debe tener al menos 6 caracteres alfanuméricos.'
            )

        existe = Vehiculo.objects.filter(patente=patente)
        if self.instance:
            existe = existe.exclude(pk=self.instance.pk)
        if existe.exists():
            raise serializers.ValidationError('Ya existe un vehículo con esta patente.')

        return patente

    def validate_anio(self, value):
        if value < 1960 or value > 2027:
            raise serializers.ValidationError('El año debe estar entre 1960 y 2027.')
        return value


class OrdenTrabajoSerializer(serializers.ModelSerializer):
    vehiculo_patente = serializers.CharField(source='vehiculo.patente', read_only=True)
    cliente_nombre = serializers.CharField(source='vehiculo.propietario.nombre', read_only=True)
    categoria_nombre = serializers.CharField(source='categoria.nombre', read_only=True)

    class Meta:
        model = OrdenTrabajo
        fields = [
            'id', 'folio',
            'vehiculo', 'vehiculo_patente', 'cliente_nombre',
            'categoria', 'categoria_nombre',
            'diagnostico', 'costo_total', 'estado', 'fecha_creacion',
        ]
        read_only_fields = ['fecha_creacion']

    def validate_costo_total(self, value):
        if value <= 0:
            raise serializers.ValidationError('El costo total debe ser mayor a 0.')
        return value

    def validate(self, data):
        categoria = data.get('categoria', self.instance.categoria if self.instance else None)
        estado = data.get('estado', self.instance.estado if self.instance else 'INGRESADA')
        diagnostico = data.get('diagnostico', self.instance.diagnostico if self.instance else '')

        if categoria is not None and not categoria.activa:
            raise serializers.ValidationError({
                'categoria': f'La categoría "{categoria.nombre}" está inactiva y no puede usarse en una orden.'
            })

        if estado == 'FINALIZADA' and len(diagnostico.strip()) < 15:
            raise serializers.ValidationError({
                'diagnostico': 'Para dejar la orden FINALIZADA el diagnóstico debe tener al menos 15 caracteres.'
            })

        return data
