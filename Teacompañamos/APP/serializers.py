"""Serializers de la API REST."""
from rest_framework import serializers

from .models import Modulo


class ModuloSerializer(serializers.ModelSerializer):
    class Meta:
        model = Modulo
        fields = ['id', 'titulo', 'descripcion', 'orden']
        read_only_fields = ['id']
