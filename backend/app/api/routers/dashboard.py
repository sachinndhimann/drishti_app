from collections import Counter
from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.checkin import UserCheckIn
from app.models.user import User
from app.schemas.dashboard import (
    DashboardRecentCheckInsResponse,
    DashboardThemeTrendResponse,
    RecentCheckIn,
    ThemeTrendPoint,
)

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/themes-trend", response_model=DashboardThemeTrendResponse)
def themes_trend(
    days: int = Query(default=180, ge=30, le=730),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DashboardThemeTrendResponse:
    cutoff = datetime.now(UTC) - timedelta(days=days)
    statement = select(UserCheckIn).where(UserCheckIn.user_id == user.id, UserCheckIn.timestamp >= cutoff)
    checkins = db.scalars(statement).all()

    counter: Counter[str] = Counter()
    for checkin in checkins:
        for theme in checkin.detected_themes:
            counter[theme] += 1

    items = [ThemeTrendPoint(theme=theme, count=count) for theme, count in counter.most_common()]
    return DashboardThemeTrendResponse(items=items)


@router.get("/recent-checkins", response_model=DashboardRecentCheckInsResponse)
def recent_checkins(
    limit: int = Query(default=10, ge=1, le=50),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DashboardRecentCheckInsResponse:
    statement = (
        select(UserCheckIn)
        .where(UserCheckIn.user_id == user.id)
        .order_by(desc(UserCheckIn.timestamp))
        .limit(limit)
    )
    checkins = db.scalars(statement).all()
    items = [
        RecentCheckIn(id=checkin.id, timestamp=checkin.timestamp, detected_themes=checkin.detected_themes)
        for checkin in checkins
    ]
    return DashboardRecentCheckInsResponse(items=items)

