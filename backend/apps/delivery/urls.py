from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import DeliveryAssignmentViewSet

router = DefaultRouter()
router.register(r"assignments", DeliveryAssignmentViewSet, basename="delivery-assignment")

urlpatterns = [path("", include(router.urls))]
