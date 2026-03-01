import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete

os.environ["DATABASE_URL"] = "sqlite:///./test_drishti.db"
os.environ["SECRET_KEY"] = "test-secret-key"
os.environ["USE_MOCK_AI"] = "true"
os.environ["REDIS_REQUIRED_FOR_READINESS"] = "false"

from app.db.base import Base  # noqa: E402
from app.db.session import SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.models.checkin import CheckInQuestion, UserCheckIn  # noqa: E402
from app.models.recommendation import Recommendation, RecommendationLog  # noqa: E402
from app.models.user import User  # noqa: E402

@pytest.fixture(autouse=True)
def reset_database() -> None:
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        db.execute(delete(RecommendationLog))
        db.execute(delete(UserCheckIn))
        db.execute(delete(Recommendation))
        db.execute(delete(CheckInQuestion))
        db.execute(delete(User))
        db.commit()

        questions = [
            CheckInQuestion(text="Prompt 1", category="general", is_active=True),
            CheckInQuestion(text="Prompt 2", category="general", is_active=True),
            CheckInQuestion(text="Prompt 3", category="general", is_active=True),
            CheckInQuestion(text="Prompt 4", category="general", is_active=True),
            CheckInQuestion(text="Prompt 5", category="general", is_active=True),
        ]
        db.add_all(questions)
        db.add_all(
            [
                Recommendation(theme="fear", type="quote", content="Face fear with clarity", is_active=True),
                Recommendation(theme="fear", type="action", content="Name one small brave step", is_active=True),
                Recommendation(theme="restlessness", type="teaching", content="Train attention daily", is_active=True),
                Recommendation(theme="restlessness", type="silent_practice", content="Sit 5 minutes silently", is_active=True),
            ]
        )
        db.commit()

    yield


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


@pytest.fixture
def auth_headers(client: TestClient) -> dict[str, str]:
    register_payload = {"email": "test@example.com", "password": "supersecure", "frequency": "monthly"}
    response = client.post("/api/v1/auth/register", json=register_payload)
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
