from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import DeliveryPartnerRatingViewSet

router = DefaultRouter()
router.register(r"delivery-partners", DeliveryPartnerRatingViewSet, basename="partner-rating")

urlpatterns = [path("", include(router.urls))]
