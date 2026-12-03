import logging

from app.worker.celery_app import celery_app

log = logging.getLogger(__name__)


@celery_app.task(name="notify_task_created", bind=True, max_retries=3, default_retry_delay=5)
def notify_task_created(self, task_id: int, title: str, owner_email: str) -> str:
    """Имитация отправки уведомления владельцу проекта (в проде — SMTP/Telegram/etc.)."""
    message = f"Notification to {owner_email}: task #{task_id} '{title}' created"
    log.info(message)
    return message
