"""Real database analytics queries for platform, restaurant, delivery, and finance."""

from decimal import Decimal

from django.db.models import Avg, Count, Sum
from django.db.models.functions import TruncDate
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView

from apps.accounts.models import User
from apps.authorization.permissions import HasRBACPermission
from apps.authorization.services import RBACService
from apps.commissions.models import Commission
from apps.delivery.models import DeliveryAssignment
from apps.delivery_partners.models import DeliveryEarning, DeliveryPartnerProfile
from apps.kitchen_management.models import KitchenTicket
from apps.order_items.models import OrderItem
from apps.orders.models import Order
from apps.payments.models import Payment
from apps.refunds.models import Refund
from apps.restaurants.models import Restaurant
from apps.settlements.models import RestaurantSettlement
from common.responses import success_response


class PlatformAnalyticsView(APIView):
    permission_classes = [IsAuthenticated, HasRBACPermission]
    required_permission = "report.read"

    def get(self, request):
        total_customers = (
            User.objects.filter(user_roles__role__slug="customer", user_roles__is_active=True).distinct().count()
        )
        active_restaurants = Restaurant.objects.filter(verification_status="VERIFIED", is_active=True).count()
        orders = Order.objects.all()
        total_orders = orders.count()
        completed_orders = orders.filter(status=Order.Status.DELIVERED).count()
        cancelled_orders = orders.filter(status__in=[Order.Status.CANCELLED, Order.Status.REJECTED]).count()
        gross_order_value = orders.exclude(status__in=[Order.Status.CART, Order.Status.CANCELLED]).aggregate(
            s=Sum("grand_total")
        )["s"] or Decimal("0.00")
        platform_commission = Commission.objects.aggregate(s=Sum("commission_amount"))["s"] or Decimal("0.00")

        daily_trend = list(
            orders.annotate(day=TruncDate("created_at"))
            .values("day")
            .annotate(orders=Count("id"), revenue=Sum("grand_total"))
            .order_by("day")[:30]
        )

        return success_response(
            {
                "total_customers": total_customers,
                "active_restaurants": active_restaurants,
                "total_orders": total_orders,
                "completed_orders": completed_orders,
                "cancelled_orders": cancelled_orders,
                "gross_order_value": str(gross_order_value),
                "platform_commission": str(platform_commission),
                "daily_trend": [
                    {"date": str(d["day"]), "orders": d["orders"], "revenue": str(d["revenue"] or 0)}
                    for d in daily_trend
                ],
            }
        )


class RestaurantAnalyticsView(APIView):
    permission_classes = [IsAuthenticated, HasRBACPermission]
    required_permission = "report.read"

    def get(self, request):
        restaurant_id = request.query_params.get("restaurant_id")
        accessible_ids = RBACService.get_accessible_restaurant_ids(request.user)
        orders = Order.objects.all()
        if restaurant_id:
            orders = orders.filter(restaurant_id=restaurant_id)
        elif accessible_ids is not None:
            orders = orders.filter(restaurant_id__in=accessible_ids)

        total_orders = orders.count()
        delivered = orders.filter(status=Order.Status.DELIVERED)
        cancelled = orders.filter(status__in=[Order.Status.CANCELLED, Order.Status.REJECTED]).count()
        revenue = delivered.aggregate(s=Sum("grand_total"))["s"] or Decimal("0.00")
        aov = delivered.aggregate(a=Avg("grand_total"))["a"] or Decimal("0.00")
        cancellation_rate = round((cancelled / total_orders * 100), 2) if total_orders else 0.0

        best_sellers = list(
            OrderItem.objects.filter(order__in=orders)
            .values("food_item_name")
            .annotate(total_qty=Sum("quantity"), total_sales=Sum("line_total"))
            .order_by("-total_qty")[:5]
        )
        avg_prep = KitchenTicket.objects.filter(order__in=orders).aggregate(a=Avg("estimated_prep_minutes"))["a"] or 20

        return success_response(
            {
                "total_orders": total_orders,
                "completed_orders": delivered.count(),
                "revenue": str(Decimal(str(revenue)).quantize(Decimal("0.01"))),
                "average_order_value": str(Decimal(str(round(aov, 2)))),
                "cancellation_rate": cancellation_rate,
                "avg_prep_time_minutes": round(avg_prep, 1),
                "best_selling_items": [
                    {"name": b["food_item_name"], "quantity": b["total_qty"], "sales": str(b["total_sales"] or 0)}
                    for b in best_sellers
                ],
            }
        )


class DeliveryAnalyticsView(APIView):
    permission_classes = [IsAuthenticated, HasRBACPermission]
    required_permission = "report.read"

    def get(self, request):
        assignments = DeliveryAssignment.objects.all()
        total = assignments.count()
        accepted = assignments.exclude(status=DeliveryAssignment.Status.REJECTED).count()
        completed = assignments.filter(status=DeliveryAssignment.Status.DELIVERED).count()
        total_earnings = DeliveryEarning.objects.aggregate(s=Sum("total_earning"))["s"] or Decimal("0.00")
        online_partners = DeliveryPartnerProfile.objects.filter(is_online=True).count()
        return success_response(
            {
                "total_assignments": total,
                "completed_deliveries": completed,
                "acceptance_rate": round((accepted / total * 100), 2) if total else 100.0,
                "total_partner_earnings": str(total_earnings),
                "online_partners": online_partners,
            }
        )


class FinanceAnalyticsView(APIView):
    permission_classes = [IsAuthenticated, HasRBACPermission]
    required_permission = "report.read"

    def get(self, request):
        collected = Payment.objects.filter(status=Payment.Status.SUCCESS).aggregate(s=Sum("amount"))["s"] or Decimal(
            "0.00"
        )
        refunded = Refund.objects.filter(status=Refund.Status.COMPLETED).aggregate(s=Sum("amount"))["s"] or Decimal(
            "0.00"
        )
        commissions = Commission.objects.aggregate(s=Sum("commission_amount"))["s"] or Decimal("0.00")
        paid_settlements = RestaurantSettlement.objects.filter(status=RestaurantSettlement.Status.PAID).aggregate(
            s=Sum("net_payout_amount")
        )["s"] or Decimal("0.00")
        pending_settlements = RestaurantSettlement.objects.filter(status=RestaurantSettlement.Status.PENDING).aggregate(
            s=Sum("net_payout_amount")
        )["s"] or Decimal("0.00")
        return success_response(
            {
                "payment_collection": str(collected),
                "total_refunds": str(refunded),
                "platform_commissions": str(commissions),
                "paid_settlements": str(paid_settlements),
                "pending_settlements": str(pending_settlements),
            }
        )
