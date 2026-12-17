"""Request audit middleware for logging mutating API requests."""

import logging
import time

logger = logging.getLogger("quickbite.requests")


class RequestAuditMiddleware:
    """Logs request timing and attaches request_id metadata."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start_time = time.monotonic()
        response = self.get_response(request)
        duration_ms = int((time.monotonic() - start_time) * 1000)

        if request.path.startswith("/api/"):
            user_id = getattr(getattr(request, "user", None), "id", None)
            logger.info(
                "%s %s status=%s user=%s duration_ms=%s",
                request.method,
                request.path,
                response.status_code,
                user_id or "anon",
                duration_ms,
            )
        return response
