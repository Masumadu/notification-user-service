from loguru import logger

from app.celery_app import celery
from app.models import PlanSubscriptionModel


@celery.task(bind=True)
def disable_expired_plan_task(task):
    logger.info(f"Task [{task.request.get('id')}] received")
    PlanSubscriptionModel.disable_expired_plan()
    logger.info(f"Task [{task.request.get('id')}] end")
