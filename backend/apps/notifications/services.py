from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

from .models import Notification, NotificationPreference
from .tasks import dispatch_notification


class NotificationService:
    @staticmethod
    def create_notification(
        user, title: str, message: str, category: str = "SYSTEM", channel: str = "IN_APP", metadata: dict | None = None
    ):
        prefs, _ = NotificationPreference.objects.get_or_create(user=user)
        if category == "PROMO" and not prefs.promo_enabled:
            return None

        notif = Notification.objects.create(
            user=user,
            title=title,
            message=message,
            category=category,
            channel=channel,
            delivery_status=Notification.DeliveryStatus.PENDING,
            metadata=metadata or {},
        )
        dispatch_notification.delay(str(notif.id))

        channel_layer = get_channel_layer()
        if channel_layer:
            async_to_sync(channel_layer.group_send)(
                f"notifications_{user.id}",
                {
                    "type": "notification.message",
                    "id": str(notif.id),
                    "title": title,
                    "message": message,
                    "category": category,
                },
            )
        return notif

    @staticmethod
    def notify_order_status_change(order, new_status: str) -> None:
        NotificationService.create_notification(
            user=order.customer,
            title=f"Order {order.order_number} Update",
            message=f"Your order from {order.restaurant.name} is now {new_status.replace('_', ' ').title()}.",
            category="ORDER",
            metadata={"order_id": str(order.id), "status": new_status},
        )
