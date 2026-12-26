from django.db import transaction
from rest_framework import serializers
from .models import StudentProfile, InternshipRequest


class StudentProfileSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source='user.get_full_name', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)

    class Meta:
        model = StudentProfile
        fields = ['id', 'student_id', 'full_name', 'email', 'gpa', 'major']

    def validate_gpa(self, value):
        if value < 2.00:
            raise serializers.ValidationError("GPA must be at least 2.00 to apply for an internship.")
        return value


class NestedStudentProfileSerializer(StudentProfileSerializer):
    """Writable version used inside InternshipRequestSerializer."""

    class Meta(StudentProfileSerializer.Meta):
        # The automatic unique check would reject a profile that keeps its own
        # student_id, so InternshipRequestSerializer.validate() checks it instead.
        extra_kwargs = {'student_id': {'validators': []}}


class InternshipRequestSerializer(serializers.ModelSerializer):
    # Challenge A: send "student" (an ID) or "student_detail" (nested data), not both.
    student_detail = NestedStudentProfileSerializer(source='student', required=False)

    class Meta:
        model = InternshipRequest
        fields = [
            'id', 'student', 'student_detail', 'company_name',
            'position', 'start_date', 'end_date', 'status', 'created_at'
        ]
        read_only_fields = ['status', 'created_at']
        extra_kwargs = {'student': {'required': False}}

    def _get_target_profile(self):
        """The profile that nested data changes (None if it must be created)."""
        if self.instance:
            return self.instance.student
        return StudentProfile.objects.filter(user=self.context['request'].user).first()

    def validate(self, data):
        # On PATCH, use the saved date when only one of the two dates is sent.
        start_date = data.get('start_date', getattr(self.instance, 'start_date', None))
        end_date = data.get('end_date', getattr(self.instance, 'end_date', None))

        if start_date and end_date and end_date <= start_date:
            raise serializers.ValidationError({
                "end_date": "End date must be strictly after the start date."
            })

        if 'student' in self.initial_data and 'student_detail' in self.initial_data:
            raise serializers.ValidationError({
                "student_detail": "Send either student or student_detail, not both."
            })
        if self.instance is None and 'student' not in data:
            raise serializers.ValidationError({
                "student": "Send a student ID, or student data in student_detail."
            })

        # Both fields use source 'student': nested data is a dict, an ID is a StudentProfile.
        nested = data.get('student')
        if isinstance(nested, dict) and 'student_id' in nested:
            others = StudentProfile.objects.filter(student_id=nested['student_id'])
            profile = self._get_target_profile()
            if profile:
                others = others.exclude(pk=profile.pk)
            if others.exists():
                raise serializers.ValidationError({
                    "student_detail": {"student_id": ["This student ID is already used."]}
                })
        return data

    def _save_profile(self, profile_data):
        """Update the student's profile, or create one for the logged-in user."""
        profile = self._get_target_profile()
        if profile is None:
            return StudentProfile.objects.create(user=self.context['request'].user, **profile_data)
        for field, value in profile_data.items():
            setattr(profile, field, value)
        profile.save()
        return profile

    @transaction.atomic
    def create(self, validated_data):
        if isinstance(validated_data['student'], dict):
            validated_data['student'] = self._save_profile(validated_data['student'])
        return super().create(validated_data)

    @transaction.atomic
    def update(self, instance, validated_data):
        if isinstance(validated_data.get('student'), dict):
            validated_data['student'] = self._save_profile(validated_data['student'])
        return super().update(instance, validated_data)
