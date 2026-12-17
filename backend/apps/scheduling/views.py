from rest_framework import serializers, viewsets
from rest_framework.permissions import IsAuthenticated

from apps.authorization.permissions import HasRBACPermission

from .models import StaffShift


class StaffShiftSerializer(serializers.ModelSerializer):
    staff_name = serializers.CharField(source="staff_user.full_name", read_only=True)

    class Meta:
        model = StaffShift
        fields = [
            "id",
            "restaurant",
            "branch",
            "staff_user",
            "staff_name",
            "shift_date",
            "start_time",
            "end_time",
            "role_type",
            "status",
            "notes",
            "created_at",
        ]


class StaffShiftViewSet(viewsets.ModelViewSet):
    queryset = StaffShift.objects.select_related("staff_user", "restaurant").all()
    serializer_class = StaffShiftSerializer
    permission_classes = [IsAuthenticated, HasRBACPermission]
    required_permission = "staff.manage"
    filterset_fields = ["restaurant", "staff_user", "shift_date", "role_type", "status"]
