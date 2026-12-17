from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import RestaurantBranchViewSet

router = DefaultRouter()
router.register(r"", RestaurantBranchViewSet, basename="restaurant-branch")

urlpatterns = [
    path("", include(router.urls)),
]
