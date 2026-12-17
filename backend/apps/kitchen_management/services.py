"""Kitchen ticket creation, preparation workflow, and WebSocket broadcast."""

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.db import transaction
from django.utils import timezone

from apps.orders.models import Order
from apps.orders.services import OrderStateMachine
from apps.restaurants.services import RestaurantService

from .models import KitchenPrepTask, KitchenTicket


class KitchenService:
    @staticmethod
    def _broadcast_ticket(ticket: KitchenTicket) -> None:
        channel_layer = get_channel_layer()
        if not channel_layer:
            return
        async_to_sync(channel_layer.group_send)(
            f"kitchen_{ticket.restaurant_id}",
            {
                "type": "kitchen.ticket_update",
                "ticket_id": str(ticket.id),
                "ticket_number": ticket.ticket_number,
                "status": ticket.status,
                "order_id": str(ticket.order_id),
            },
        )

    @staticmethod
    @transaction.atomic
    def create_ticket_for_order(order: Order) -> KitchenTicket:
        existing = KitchenTicket.objects.filter(order=order).first()
        if existing:
            return existing
        ticket = KitchenTicket.objects.create(
            order=order,
            restaurant=order.restaurant,
            branch=order.branch,
            ticket_number=f"KOT-{order.order_number}",
            estimated_prep_minutes=order.restaurant.avg_prep_time_minutes,
        )
        for item in order.items.all():
            KitchenPrepTask.objects.create(
                ticket=ticket,
                order_item=item,
                food_item_name=item.food_item_name,
                quantity=item.quantity,
            )
        KitchenService._broadcast_ticket(ticket)
        return ticket

    @staticmethod
    @transaction.atomic
    def start_preparation(ticket: KitchenTicket, actor) -> KitchenTicket:
        RestaurantService.assert_restaurant_access(actor, ticket.restaurant)
        ticket.status = KitchenTicket.Status.PREPARING
        ticket.started_at = ticket.started_at or timezone.now()
        if not ticket.assigned_to:
            ticket.assigned_to = actor
        ticket.save(update_fields=["status", "started_at", "assigned_to", "updated_at"])
        ticket.tasks.filter(status=KitchenPrepTask.Status.PENDING).update(status=KitchenPrepTask.Status.IN_PROGRESS)
        if ticket.order.status == Order.Status.ACCEPTED:
            OrderStateMachine.transition(
                ticket.order, Order.Status.PREPARING, actor=actor, reason="Kitchen started prep"
            )
        KitchenService._broadcast_ticket(ticket)
        return ticket

    @staticmethod
    @transaction.atomic
    def complete_task(task: KitchenPrepTask, actor) -> KitchenPrepTask:
        RestaurantService.assert_restaurant_access(actor, task.ticket.restaurant)
        task.status = KitchenPrepTask.Status.DONE
        task.save(update_fields=["status", "updated_at"])
        return task

    @staticmethod
    @transaction.atomic
    def mark_ready(ticket: KitchenTicket, actor) -> KitchenTicket:
        RestaurantService.assert_restaurant_access(actor, ticket.restaurant)
        ticket.status = KitchenTicket.Status.READY
        ticket.completed_at = timezone.now()
        ticket.save(update_fields=["status", "completed_at", "updated_at"])
        ticket.tasks.update(status=KitchenPrepTask.Status.DONE)
        if ticket.order.status in (Order.Status.ACCEPTED, Order.Status.PREPARING):
            if ticket.order.status == Order.Status.ACCEPTED:
                OrderStateMachine.transition(ticket.order, Order.Status.PREPARING, actor=actor)
            OrderStateMachine.transition(
                ticket.order, Order.Status.READY_FOR_PICKUP, actor=actor, reason="Kitchen marked ready"
            )
        KitchenService._broadcast_ticket(ticket)
        return ticket
