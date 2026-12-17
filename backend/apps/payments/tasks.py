from datetime import timedelta

from celery import shared_task
from django.utils import timezone

from .models import Payment


@shared_task(name="payments.tasks.reconcile_pending_payments")
def reconcile_pending_payments():
    cutoff = timezone.now() - timedelta(minutes=30)
    stale = Payment.objects.filter(status=Payment.Status.PENDING, created_at__lt=cutoff)
    count = stale.update(status=Payment.Status.FAILED, failure_reason="Timed out during reconciliation")
    return {"reconciled_failed": count}
