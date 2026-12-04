"""Permisos personalizados de la API REST."""

from rest_framework.permissions import DjangoModelPermissions

from .accounts import is_primary_admin


class PrimaryAdminDjangoModelPermissions(DjangoModelPermissions):
    """Exige la cuenta administradora principal además de permisos por modelo."""

    def has_permission(self, request, view):
        return (
            is_primary_admin(request.user)
            and super().has_permission(request, view)
        )
