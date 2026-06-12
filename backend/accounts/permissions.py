from rest_framework.permissions import BasePermission

class IsOfficer(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == "OFFICER"


class IsSupervisor(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == "SUPERVISOR"


class IsUnitAdmin(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == "UNIT_ADMIN"


class IsSystemAdmin(BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and (request.user.role == "SYSTEM_ADMIN" or request.user.is_superuser)


class HasPoliceRole(BasePermission):
    """
    Allows access only to authenticated police users.
    """
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role in [
            "OFFICER", "SUPERVISOR", "UNIT_ADMIN", "SYSTEM_ADMIN"
        ]
