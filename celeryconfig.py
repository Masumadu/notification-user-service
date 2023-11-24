from celery.schedules import crontab

from config import settings

broker_url = (
    f"redis://:{settings.redis_password}@{settings.redis_server}:{settings.redis_port}"
)
result_backend = (
    f"redis://:{settings.redis_password}@{settings.redis_server}:{settings.redis_port}"
)
beat_schedule = {
    "disable_expired_plan": {
        "task": "app.tasks.plan_subscription_task.disable_expired_plan_task",
        "schedule": crontab(minute="0", hour="0,6,12,18"),
    }
}
