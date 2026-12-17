from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import CustomizationGroupViewSet, CustomizationOptionViewSet

router = DefaultRouter()
router.register(r"groups", CustomizationGroupViewSet, basename="customization-group")
router.register(r"options", CustomizationOptionViewSet, basename="customization-option")

urlpatterns = [path("", include(router.urls))]
