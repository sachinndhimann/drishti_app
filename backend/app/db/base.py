from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


# Keep model imports in this module so metadata is complete for table creation and Alembic.
from app.models import checkin, recommendation, user  # noqa: E402,F401
