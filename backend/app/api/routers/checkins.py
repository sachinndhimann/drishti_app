from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, limiter
from app.db.session import get_db
from app.models.checkin import CheckInQuestion, UserCheckIn
from app.models.recommendation import RecommendationLog
from app.models.user import User
from app.schemas.checkin import CheckInCreate, CheckInOut
from app.schemas.recommendation import RecommendationOut
from app.services.ai import ThemeDetectorService
from app.services.recommendation_engine import pick_recommendations

router = APIRouter(tags=["checkin"])
theme_detector = ThemeDetectorService()


@router.post("/checkin")
@limiter.limit("30/minute")
async def submit_checkin(
    request: Request,
    payload: CheckInCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    questions = db.scalars(select(CheckInQuestion)).all()
    question_by_id = {question.id: question for question in questions}

    response_payload = []
    assembled_text_chunks = []
    for response in payload.responses:
        question = question_by_id.get(response.question_id)
        if not question:
            raise HTTPException(status_code=400, detail=f"Unknown question_id: {response.question_id}")
        question_text = question.text
        response_payload.append(
            {
                "question_id": response.question_id,
                "question_text": question_text,
                "answer": response.answer,
            }
        )
        assembled_text_chunks.append(f"Q: {question_text}\nA: {response.answer}")

    themes = list(dict.fromkeys(await theme_detector.detect_themes("\n\n".join(assembled_text_chunks))))
    checkin = UserCheckIn(user_id=user.id, responses=response_payload, detected_themes=themes)
    db.add(checkin)
    db.flush()

    recommendations = pick_recommendations(db, themes)
    for rec in recommendations:
        db.add(RecommendationLog(user_checkin_id=checkin.id, recommendation_id=rec.id))

    db.commit()
    db.refresh(checkin)

    return {
        "checkin": CheckInOut.model_validate(checkin).model_dump(),
        "recommendations": [RecommendationOut.model_validate(rec).model_dump() for rec in recommendations],
    }


@router.get("/checkin/history", response_model=list[CheckInOut])
def get_history(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[UserCheckIn]:
    statement = (
        select(UserCheckIn)
        .where(UserCheckIn.user_id == user.id)
        .order_by(desc(UserCheckIn.timestamp))
        .limit(100)
    )
    return list(db.scalars(statement).all())
