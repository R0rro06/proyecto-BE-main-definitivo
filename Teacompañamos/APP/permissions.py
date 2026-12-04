"""Permisos personalizados de la API REST."""

from rest_framework.permissions import BasePermission

from .accounts import is_primary_admin


class PrimaryAdminOnly(BasePermission):
    """Permite el acceso únicamente a la cuenta administradora principal."""

    def has_permission(self, request, view):
        return is_primary_admin(request.user)
