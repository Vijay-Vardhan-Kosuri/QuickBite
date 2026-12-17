from decimal import Decimal

from django.db import transaction
from django.db.models import Avg, Count
from rest_framework import serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from apps.orders.models import Order
from apps.restaurants.services import RestaurantService
from common.exceptions import BusinessRuleViolation, ResourceOwnershipError
from common.responses import success_response

from .models import Review


class ReviewSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source="customer.full_name", read_only=True)
    restaurant_name = serializers.CharField(source="restaurant.name", read_only=True)

    class Meta:
        model = Review
        fields = [
            "id",
            "customer",
            "customer_name",
            "restaurant",
            "restaurant_name",
            "order",
            "rating",
            "title",
            "comment",
            "restaurant_reply",
            "created_at",
        ]
        read_only_fields = ["id", "customer", "restaurant", "restaurant_reply", "created_at"]


class ReviewViewSet(viewsets.ModelViewSet):
    serializer_class = ReviewSerializer
    filterset_fields = ["restaurant", "rating"]

    def get_queryset(self):
        return Review.objects.select_related("customer", "restaurant", "order").all()

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [AllowAny()]
        return [IsAuthenticated()]

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        order_id = request.data.get("order")
        order = Order.objects.select_related("restaurant").filter(id=order_id, customer=request.user).first()
        if not order:
            raise ResourceOwnershipError("You can only review your own delivered orders.")
        if order.status != Order.Status.DELIVERED:
            raise BusinessRuleViolation("You can only review an order after it is delivered.")
        if Review.objects.filter(order=order).exists():
            raise BusinessRuleViolation("You have already reviewed this order.")

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        review = serializer.save(customer=request.user, restaurant=order.restaurant, order=order)

        agg = Review.objects.filter(restaurant=order.restaurant).aggregate(avg=Avg("rating"), cnt=Count("id"))
        order.restaurant.average_rating = Decimal(str(round(agg["avg"] or 0, 2)))
        order.restaurant.total_reviews = agg["cnt"] or 0
        order.restaurant.save(update_fields=["average_rating", "total_reviews", "updated_at"])

        return Response({"success": True, "data": ReviewSerializer(review).data}, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], url_path="reply")
    def reply(self, request, pk=None):
        review = self.get_object()
        RestaurantService.assert_restaurant_access(request.user, review.restaurant)
        review.restaurant_reply = request.data.get("reply", "")
        review.save(update_fields=["restaurant_reply", "updated_at"])
        return success_response(ReviewSerializer(review).data, message="Reply posted.")
