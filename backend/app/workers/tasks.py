import asyncio

from app.core.logging import get_logger
from app.db.session import SessionLocal
from app.services.reminder_service import dispatch_due_reminders
from app.workers.celery_app import celery_app

logger = get_logger(worker="celery")


@celery_app.task(name="app.workers.tasks.dispatch_reminders")
def dispatch_reminders() -> dict[str, int]:
    with SessionLocal() as db:
        count = asyncio.run(dispatch_due_reminders(db))
    logger.info("dispatch_reminders_complete", count=count)
    return {"sent": count}

