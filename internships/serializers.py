from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import InternshipRequest

User = get_user_model()


class StudentNestedSerializer(serializers.ModelSerializer):
    """Shows the student's username, email and role instead of the raw ID."""
    role = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['username', 'email', 'role']

    def get_role(self, obj):
        roles = list(obj.groups.values_list('name', flat=True))
        if obj.is_superuser:
            roles.append('Superuser')
        return ', '.join(roles) if roles else 'No role assigned'


class InternshipRequestSerializer(serializers.ModelSerializer):
    student_username = serializers.ReadOnlyField(source='student.username')
    student = StudentNestedSerializer(read_only=True)

    class Meta:
        model = InternshipRequest
        fields = ['id', 'student', 'student_username', 'company_name', 'position',
                  'start_date', 'end_date', 'status', 'created_at']
        read_only_fields = ['id', 'student', 'status', 'created_at']
