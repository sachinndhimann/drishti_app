from pydantic import BaseModel


class RecommendationOut(BaseModel):
    id: int
    theme: str
    type: str
    content: str

    model_config = {"from_attributes": True}

