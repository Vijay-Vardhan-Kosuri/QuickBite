from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import StaffShiftViewSet

router = DefaultRouter()
router.register(r"shifts", StaffShiftViewSet, basename="staff-shift")

urlpatterns = [
    path("", include(router.urls)),
]
