from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import DeliveryPartnerViewSet

router = DefaultRouter()
router.register(r"", DeliveryPartnerViewSet, basename="delivery-partner")

urlpatterns = [path("", include(router.urls))]
