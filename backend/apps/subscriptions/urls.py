from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import CustomerSubscriptionViewSet, SubscriptionPlanViewSet

router = DefaultRouter()
router.register(r"plans", SubscriptionPlanViewSet, basename="subscription-plan")
router.register(r"my", CustomerSubscriptionViewSet, basename="customer-subscription")

urlpatterns = [path("", include(router.urls))]
