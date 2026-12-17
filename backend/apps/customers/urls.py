from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import CustomerAddressViewSet, CustomerProfileView, FavoriteViewSet

router = DefaultRouter()
router.register(r"addresses", CustomerAddressViewSet, basename="customer-address")
router.register(r"favorites", FavoriteViewSet, basename="customer-favorite")

urlpatterns = [
    path("profile/", CustomerProfileView.as_view(), name="customer-profile"),
    path("", include(router.urls)),
]
