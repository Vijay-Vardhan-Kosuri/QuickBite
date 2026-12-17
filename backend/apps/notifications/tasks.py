from celery import shared_task
from django.core.mail import send_mail

from .models import Notification


@shared_task(name="notifications.tasks.dispatch_notification")
def dispatch_notification(notification_id: str):
    notif = Notification.objects.select_related("user").filter(id=notification_id).first()
    if not notif:
        return {"status": "missing"}
    if notif.channel == Notification.Channel.EMAIL and notif.user.email:
        send_mail(
            subject=notif.title,
            message=notif.message,
            from_email="noreply@quickbite.local",
            recipient_list=[notif.user.email],
            fail_silently=True,
        )
    notif.delivery_status = Notification.DeliveryStatus.SENT
    notif.save(update_fields=["delivery_status", "updated_at"])
    return {"status": "sent", "id": str(notif.id)}
