import csv

from django.http import HttpResponse
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from apps.authorization.permissions import HasRBACPermission
from apps.authorization.services import RBACService
from apps.orders.models import Order


class OrderExportCSVView(APIView):
    permission_classes = [IsAuthenticated, HasRBACPermission]
    required_permission = "report.read"

    def get(self, request):
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="quickbite_orders_report.csv"'
        writer = csv.writer(response)
        writer.writerow(
            [
                "Order Number",
                "Restaurant",
                "Customer",
                "Status",
                "Subtotal",
                "Discount",
                "Tax",
                "Grand Total",
                "Created At",
            ]
        )

        qs = Order.objects.select_related("restaurant", "customer").all()
        accessible_ids = RBACService.get_accessible_restaurant_ids(request.user)
        if accessible_ids is not None:
            qs = qs.filter(restaurant_id__in=accessible_ids)

        for o in qs[:500]:
            writer.writerow(
                [
                    o.order_number,
                    o.restaurant.name,
                    o.customer.email,
                    o.status,
                    o.subtotal,
                    o.discount_amount,
                    o.tax_amount,
                    o.grand_total,
                    o.created_at.isoformat(),
                ]
            )
        return response
