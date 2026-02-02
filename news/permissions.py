from rest_framework.permissions import BasePermission, SAFE_METHODS

def user_in_group(user, name: str) -> bool:
    return user and user.is_authenticated and user.groups.filter(name=name).exists()

class IsReporterOrAbove(BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return user_in_group(request.user, "Reporter") or user_in_group(request.user, "Editor") or request.user.is_staff

class IsEditorOrAbove(BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return user_in_group(request.user, "Editor") or request.user.is_staff
