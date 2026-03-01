from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class QuestionOut(BaseModel):
    id: int
    text: str
    category: str
    is_active: bool

    model_config = {"from_attributes": True}


class CheckInAnswerIn(BaseModel):
    question_id: int
    answer: str = Field(min_length=3)


class CheckInCreate(BaseModel):
    responses: list[CheckInAnswerIn] = Field(min_length=1, max_length=20)


class CheckInOut(BaseModel):
    id: int
    timestamp: datetime
    responses: list[dict[str, Any]]
    detected_themes: list[str]

    model_config = {"from_attributes": True}

