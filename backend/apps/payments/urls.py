from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import PaymentViewSet, PaymentWebhookView

router = DefaultRouter()
router.register(r"", PaymentViewSet, basename="payment")

urlpatterns = [
    path("webhook/", PaymentWebhookView.as_view(), name="payment-webhook"),
    path("", include(router.urls)),
]
