from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import OrderItemViewSet

router = DefaultRouter()
router.register(r"", OrderItemViewSet, basename="order-item")

urlpatterns = [path("", include(router.urls))]
