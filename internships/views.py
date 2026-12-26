from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from .models import StudentProfile, InternshipRequest
from .permissions import IsLecturerOrAdmin, IsStudentOrReadOnly
from .serializers import StudentProfileSerializer, InternshipRequestSerializer


class StudentProfileViewSet(viewsets.ModelViewSet):
    queryset = StudentProfile.objects.select_related('user').all()
    serializer_class = StudentProfileSerializer
    permission_classes = [IsStudentOrReadOnly]

    def perform_create(self, serializer):
        # The new profile belongs to the logged-in user (one profile per user).
        if StudentProfile.objects.filter(user=self.request.user).exists():
            raise serializers.ValidationError({"user": "This user already has a student profile."})
        serializer.save(user=self.request.user)


class InternshipRequestViewSet(viewsets.ModelViewSet):
    queryset = InternshipRequest.objects.select_related('student__user').all()
    serializer_class = InternshipRequestSerializer
    permission_classes = [IsStudentOrReadOnly]  # Challenge C
    # Challenge B: ?status=APPROVED filters by status, ?search=TechCorp searches company names.
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['status']
    search_fields = ['company_name']

    def _check_student_is_me(self, serializer):
        # Stop a student from using another student's ID in the "student" field.
        student = serializer.validated_data.get('student')
        if isinstance(student, StudentProfile) and student.user_id != self.request.user.id:
            raise PermissionDenied("You can only create or edit your own internship requests.")

    def perform_create(self, serializer):
        self._check_student_is_me(serializer)
        serializer.save()

    def perform_update(self, serializer):
        self._check_student_is_me(serializer)
        serializer.save()

    @action(detail=True, methods=['post'], url_path='approve',
            permission_classes=[IsLecturerOrAdmin])
    def approve_request(self, request, pk=None):
        internship_req = self.get_object()
        internship_req.status = 'APPROVED'
        internship_req.save()
        serializer = self.get_serializer(internship_req)
        return Response({
            "message": "Internship request successfully approved.",
            "data": serializer.data
        }, status=status.HTTP_200_OK)

    @action(detail=True, methods=['post'], url_path='reject',
            permission_classes=[IsLecturerOrAdmin])
    def reject_request(self, request, pk=None):
        internship_req = self.get_object()
        internship_req.status = 'REJECTED'
        internship_req.save()
        serializer = self.get_serializer(internship_req)
        return Response({
            "message": "Internship request successfully rejected.",
            "data": serializer.data
        }, status=status.HTTP_200_OK)
