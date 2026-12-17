from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated

from apps.authorization.permissions import HasRBACPermission
from apps.authorization.services import RBACService
from common.responses import success_response

from .models import DeliveryEarning, DeliveryPartnerProfile


class DeliveryPartnerProfileSerializer(serializers.ModelSerializer):
    partner_name = serializers.CharField(source="user.full_name", read_only=True)
    partner_email = serializers.EmailField(source="user.email", read_only=True)
    partner_phone = serializers.CharField(source="user.phone", read_only=True)

    class Meta:
        model = DeliveryPartnerProfile
        fields = [
            "id",
            "user",
            "partner_name",
            "partner_email",
            "partner_phone",
            "vehicle_type",
            "vehicle_number",
            "license_number",
            "verification_status",
            "is_online",
            "is_available",
            "current_latitude",
            "current_longitude",
            "total_deliveries",
            "total_earnings",
            "average_rating",
            "created_at",
        ]
        read_only_fields = ["id", "user", "verification_status", "total_deliveries", "total_earnings", "average_rating"]


class DeliveryEarningSerializer(serializers.ModelSerializer):
    order_number = serializers.CharField(source="order.order_number", read_only=True)

    class Meta:
        model = DeliveryEarning
        fields = [
            "id",
            "order",
            "order_number",
            "base_fee",
            "distance_bonus",
            "incentive_bonus",
            "total_earning",
            "created_at",
        ]


class DeliveryPartnerViewSet(viewsets.ModelViewSet):
    serializer_class = DeliveryPartnerProfileSerializer
    filterset_fields = ["verification_status", "is_online", "is_available", "vehicle_type"]

    def get_queryset(self):
        user = self.request.user
        qs = DeliveryPartnerProfile.objects.select_related("user").all()
        if user.is_superuser or RBACService.has_permission(user, "delivery.assign"):
            return qs
        return qs.filter(user=user)

    def get_permissions(self):
        if self.action in ("me", "toggle_online", "earnings"):
            return [IsAuthenticated()]
        if self.action == "verify":
            return [IsAuthenticated(), HasRBACPermission()]
        return [IsAuthenticated()]

    required_permission = "delivery.assign"

    @action(detail=False, methods=["get", "patch"], url_path="me")
    def me(self, request):
        profile, _ = DeliveryPartnerProfile.objects.get_or_create(user=request.user)
        if request.method == "PATCH":
            serializer = DeliveryPartnerProfileSerializer(profile, data=request.data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return success_response(serializer.data, message="Partner profile updated.")
        return success_response(DeliveryPartnerProfileSerializer(profile).data)

    @action(detail=False, methods=["post"], url_path="toggle-online")
    def toggle_online(self, request):
        profile, _ = DeliveryPartnerProfile.objects.get_or_create(user=request.user)
        profile.is_online = not profile.is_online
        profile.save(update_fields=["is_online", "updated_at"])
        return success_response(DeliveryPartnerProfileSerializer(profile).data)

    @action(detail=False, methods=["get"], url_path="earnings")
    def earnings(self, request):
        profile, _ = DeliveryPartnerProfile.objects.get_or_create(user=request.user)
        earnings = profile.earnings.select_related("order").all()
        return success_response(DeliveryEarningSerializer(earnings, many=True).data)

    @action(detail=True, methods=["post"], url_path="verify")
    def verify(self, request, pk=None):
        profile = self.get_object()
        profile.verification_status = request.data.get("status", DeliveryPartnerProfile.VerificationStatus.VERIFIED)
        profile.save(update_fields=["verification_status", "updated_at"])
        return success_response(DeliveryPartnerProfileSerializer(profile).data, message="Partner verification updated.")
