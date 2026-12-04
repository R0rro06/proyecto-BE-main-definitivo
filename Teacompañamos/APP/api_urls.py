"""Rutas de la API REST."""
from django.urls import path

from . import views


urlpatterns = [
    path('', views.api_raiz, name='api_raiz'),
    path('modulos/', views.api_modulo_lista, name='api_modulo_lista'),
    path('modulos/<int:pk>/', views.api_modulo_detalle, name='api_modulo_detalle'),
    path('roles/', views.api_rol_lista, name='api_rol_lista'),
    path('roles/<int:pk>/', views.api_rol_detalle, name='api_rol_detalle'),
    path('usuarios/', views.api_usuario_lista, name='api_usuario_lista'),
    path('usuarios/<int:pk>/', views.api_usuario_detalle, name='api_usuario_detalle'),
    path('perfiles/', views.api_perfil_lista, name='api_perfil_lista'),
    path('perfiles/<int:pk>/', views.api_perfil_detalle, name='api_perfil_detalle'),
    path('lecciones/', views.api_leccion_lista, name='api_leccion_lista'),
    path('lecciones/<int:pk>/', views.api_leccion_detalle, name='api_leccion_detalle'),
]
