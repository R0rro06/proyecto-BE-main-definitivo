"""Serializers de la API REST."""
from rest_framework import serializers

from .models import Leccion, Modulo, Perfil, Rol, Usuario


class ModuloSerializer(serializers.ModelSerializer):
    class Meta:
        model = Modulo
        fields = ['id', 'titulo', 'descripcion', 'orden']
        read_only_fields = ['id']


class RolSerializer(serializers.ModelSerializer):
    class Meta:
        model = Rol
        fields = ['id', 'nombre', 'descripcion', 'codigo']
        read_only_fields = ['id', 'codigo']


class UsuarioSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        required=False,
        trim_whitespace=False,
    )

    class Meta:
        model = Usuario
        fields = ['id', 'username', 'email', 'password']
        read_only_fields = ['id']

    def validate_password(self, value):
        if not value:
            raise serializers.ValidationError('La contraseña no puede estar vacía.')
        return value


class PerfilSerializer(serializers.ModelSerializer):
    class Meta:
        model = Perfil
        fields = ['id', 'usuario', 'rol']
        read_only_fields = ['id']


class LeccionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Leccion
        fields = [
            'id',
            'pregunta',
            'es_verdad',
            'explicacion',
            'completada',
            'modulo',
            'palabra_pictograma',
        ]
        read_only_fields = ['id']
