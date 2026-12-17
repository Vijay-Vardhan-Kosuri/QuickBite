"""ASGI config for QuickBite project with Django Channels WebSocket routing."""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django_asgi_app = get_asgi_application()

from channels.routing import ProtocolTypeRouter, URLRouter

from apps.kitchen_management.routing import websocket_urlpatterns as kitchen_ws
from apps.notifications.routing import websocket_urlpatterns as notification_ws
from apps.tracking.middleware import JwtAuthMiddlewareStack
from apps.tracking.routing import websocket_urlpatterns as tracking_ws

application = ProtocolTypeRouter(
    {
        "http": django_asgi_app,
        "websocket": JwtAuthMiddlewareStack(URLRouter(tracking_ws + kitchen_ws + notification_ws)),
    }
)
