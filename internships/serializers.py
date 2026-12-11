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

    def validate(self, data):
        # Challenge C: start_date must be strictly earlier than end_date.
        # On partial updates (PATCH) use the saved value for a field that was not sent.
        start = data.get('start_date', getattr(self.instance, 'start_date', None))
        end = data.get('end_date', getattr(self.instance, 'end_date', None))
        if start and end and start >= end:
            raise serializers.ValidationError(
                {'end_date': 'end_date must be later than start_date.'}
            )
        return data
