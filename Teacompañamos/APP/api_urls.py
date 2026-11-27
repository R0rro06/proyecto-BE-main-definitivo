"""Rutas de la API REST."""
from django.urls import path

from . import views


urlpatterns = [
    path('modulos/', views.api_modulo_lista, name='api_modulo_lista'),
    path('modulos/<int:pk>/', views.api_modulo_detalle, name='api_modulo_detalle'),
]
