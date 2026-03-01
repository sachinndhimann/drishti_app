from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.checkin import UserCheckIn
from app.models.recommendation import Recommendation, RecommendationLog
from app.models.user import User
from app.schemas.recommendation import RecommendationOut
from app.services.recommendation_engine import pick_recommendations

router = APIRouter(tags=["recommendations"])


@router.get("/recommendations", response_model=list[RecommendationOut])
def get_recommendations(
    checkin_id: int | None = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[Recommendation]:
    selected_checkin: UserCheckIn | None

    if checkin_id:
        selected_checkin = db.scalar(
            select(UserCheckIn).where(UserCheckIn.id == checkin_id, UserCheckIn.user_id == user.id)
        )
        if not selected_checkin:
            raise HTTPException(status_code=404, detail="Check-in not found")
    else:
        selected_checkin = db.scalar(
            select(UserCheckIn)
            .where(UserCheckIn.user_id == user.id)
            .order_by(desc(UserCheckIn.timestamp))
        )
        if not selected_checkin:
            return []

    logs = db.scalars(
        select(RecommendationLog).where(RecommendationLog.user_checkin_id == selected_checkin.id)
    ).all()
    if logs:
        recommendation_ids = [log.recommendation_id for log in logs]
        return list(db.scalars(select(Recommendation).where(Recommendation.id.in_(recommendation_ids))).all())

    return pick_recommendations(db, selected_checkin.detected_themes)

