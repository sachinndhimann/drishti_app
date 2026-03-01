from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.checkin import CheckInQuestion
from app.schemas.checkin import QuestionOut
from app.services.cache import get_cached_json, set_cached_json

router = APIRouter(tags=["questions"])


@router.get("/questions", response_model=list[QuestionOut])
def get_questions(db: Session = Depends(get_db)) -> list[CheckInQuestion] | list[dict]:
    cache_key = "questions:active:v1"
    cached = get_cached_json(cache_key)
    if cached:
        return cached

    statement = select(CheckInQuestion).where(CheckInQuestion.is_active.is_(True)).order_by(CheckInQuestion.id.asc())
    items = list(db.scalars(statement).all())
    set_cached_json(cache_key, [QuestionOut.model_validate(item).model_dump() for item in items], ttl_seconds=600)
    return items
