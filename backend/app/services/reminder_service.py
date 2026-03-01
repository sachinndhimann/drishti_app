from datetime import UTC, datetime, timedelta

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.core.logging import get_logger
from app.models.checkin import UserCheckIn
from app.models.user import User
from app.services.notification import send_expo_push_notification

logger = get_logger(service="reminder_service")

FREQUENCY_DAYS = {
    "biweekly": 14,
    "monthly": 30,
    "quarterly": 90,
}


def _latest_checkin_map(db: Session) -> dict[int, datetime]:
    statement: Select[tuple[int, datetime]] = (
        select(UserCheckIn.user_id, func.max(UserCheckIn.timestamp))
        .group_by(UserCheckIn.user_id)
    )
    rows = db.execute(statement).all()
    return {user_id: timestamp for user_id, timestamp in rows}


def _is_due(user: User, latest_checkin: datetime | None, now: datetime) -> bool:
    cadence_days = FREQUENCY_DAYS.get(user.frequency, 30)
    if latest_checkin is None:
        return True
    due_since = latest_checkin + timedelta(days=cadence_days)
    if now < due_since:
        return False
    if user.last_reminder_sent_at and user.last_reminder_sent_at.date() == now.date():
        return False
    return True


async def dispatch_due_reminders(db: Session) -> int:
    users = db.scalars(select(User)).all()
    now = datetime.now(UTC)
    latest = _latest_checkin_map(db)
    sent = 0

    for user in users:
        if user.silent_mode or not user.expo_push_token:
            continue
        if not _is_due(user, latest.get(user.id), now):
            continue

        did_send = await send_expo_push_notification(
            expo_push_token=user.expo_push_token,
            title="Drishti Check-In",
            body="Pause for reflection. Your scheduled inquiry is due.",
            data={"screen": "CheckIn"},
        )
        if did_send:
            user.last_reminder_sent_at = now
            sent += 1

    db.commit()
    logger.info("reminders_dispatched", count=sent)
    return sent

