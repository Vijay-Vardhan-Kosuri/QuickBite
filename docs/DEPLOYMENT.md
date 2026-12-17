# QuickBite Deployment Guide

## Production Environment Variables
Configure `.env` from `.env.example`:
- Set `DJANGO_DEBUG=False` and generate a strong `DJANGO_SECRET_KEY`.
- Set `DB_ENGINE=mysql` with MySQL 8.4 credentials.
- Set `USE_IN_MEMORY_CHANNEL_LAYER=False` and `CELERY_TASK_ALWAYS_EAGER=False` with Redis.
- Set a strong `PAYMENT_WEBHOOK_SECRET`.

## Docker Deployment
```bash
docker compose up -d --build
```
Services:
- `mysql` (port `3316`)
- `redis` (port `6390`)
- `backend` (Daphne ASGI on port `8190`)
- `celery_worker` & `celery_beat`
- `frontend` (Nginx serving built React bundle on port `5190`)
