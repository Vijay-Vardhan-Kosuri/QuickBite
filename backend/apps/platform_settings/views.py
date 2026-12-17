from rest_framework import serializers, viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated

from apps.authorization.permissions import HasRBACPermission

from .models import PlatformSetting


class PlatformSettingSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlatformSetting
        fields = ["id", "key", "value", "description", "is_public", "updated_at"]


class PlatformSettingViewSet(viewsets.ModelViewSet):
    serializer_class = PlatformSettingSerializer
    lookup_field = "key"

    def get_queryset(self):
        if self.request.user.is_authenticated:
            return PlatformSetting.objects.all()
        return PlatformSetting.objects.filter(is_public=True)

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [AllowAny()]
        return [IsAuthenticated(), HasRBACPermission()]

    required_permission = "settings.manage"
