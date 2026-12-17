from django.urls import path

from .views import OrderExportCSVView

urlpatterns = [
    path("orders/export/", OrderExportCSVView.as_view(), name="reports-orders-export"),
]
