"""Celery configuration for QuickBite asynchronous task processing."""

import os

from celery import Celery
from celery.schedules import crontab

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

app = Celery("quickbite")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.beat_schedule = {
    "reconcile-pending-payments-every-15-mins": {
        "task": "payments.tasks.reconcile_pending_payments",
        "schedule": crontab(minute="*/15"),
    },
    "check-low-stock-inventory-hourly": {
        "task": "inventory.tasks.check_low_stock_alerts",
        "schedule": crontab(minute=0),
    },
    "generate-daily-settlements": {
        "task": "settlements.tasks.generate_daily_settlements",
        "schedule": crontab(hour=2, minute=0),
    },
    "expire-promotions-daily": {
        "task": "promotions.tasks.deactivate_expired_promotions",
        "schedule": crontab(hour=0, minute=5),
    },
}
