from rest_framework import permissions
from .models import StudentProfile


class IsStudentOrReadOnly(permissions.BasePermission):
    """Students can create and edit only their own data. Other logged-in users can only read."""
    message = "You can only create or edit your own internship requests."

    def has_permission(self, request, view):
        if not (request.user and request.user.is_authenticated):
            return False
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user.groups.filter(name='Student').exists()

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        profile = obj if isinstance(obj, StudentProfile) else obj.student
        return profile.user_id == request.user.id


class IsLecturerOrAdmin(permissions.BasePermission):
    """Only lecturers and admins can approve or reject requests."""
    message = "Only lecturers or admins can approve or reject requests."

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated):
            return False
        return user.is_superuser or user.groups.filter(name__in=['Lecturer', 'Admin']).exists()
