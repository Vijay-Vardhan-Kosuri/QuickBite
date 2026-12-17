from datetime import timedelta

from django.utils import timezone
from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated

from common.responses import success_response

from .models import CustomerSubscription, SubscriptionPlan


class SubscriptionPlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = SubscriptionPlan
        fields = ["id", "name", "slug", "price_monthly", "free_delivery_min_order", "priority_support", "is_active"]


class CustomerSubscriptionSerializer(serializers.ModelSerializer):
    plan_name = serializers.CharField(source="plan.name", read_only=True)

    class Meta:
        model = CustomerSubscription
        fields = ["id", "plan", "plan_name", "status", "starts_at", "expires_at"]


class SubscriptionPlanViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = SubscriptionPlan.objects.filter(is_active=True)
    serializer_class = SubscriptionPlanSerializer
    permission_classes = [AllowAny]


class CustomerSubscriptionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = CustomerSubscriptionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return CustomerSubscription.objects.select_related("plan").filter(user=self.request.user)

    @action(detail=False, methods=["post"], url_path="subscribe")
    def subscribe(self, request):
        plan = SubscriptionPlan.objects.get(id=request.data.get("plan_id"), is_active=True)
        now = timezone.now()
        sub = CustomerSubscription.objects.create(
            user=request.user,
            plan=plan,
            status=CustomerSubscription.Status.ACTIVE,
            starts_at=now,
            expires_at=now + timedelta(days=30),
        )
        return success_response(CustomerSubscriptionSerializer(sub).data, message="Subscribed successfully.")
