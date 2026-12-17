from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import TrackingViewSet

router = DefaultRouter()
router.register(r"", TrackingViewSet, basename="tracking")

urlpatterns = [path("", include(router.urls))]
