from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.settings import UserSettingsOut, UserSettingsUpdate

router = APIRouter(prefix="/settings", tags=["settings"])


@router.get("/me", response_model=UserSettingsOut)
def get_settings_me(user: User = Depends(get_current_user)) -> UserSettingsOut:
    return UserSettingsOut(
        mode_preference=user.mode_preference,
        frequency=user.frequency,
        silent_mode=user.silent_mode,
        expo_push_token=user.expo_push_token,
        timezone=user.timezone,
    )


@router.patch("/me", response_model=UserSettingsOut)
def update_settings_me(
    payload: UserSettingsUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserSettingsOut:
    update_data = payload.model_dump(exclude_none=True)
    for field, value in update_data.items():
        setattr(user, field, value)

    db.add(user)
    db.commit()
    db.refresh(user)

    return UserSettingsOut(
        mode_preference=user.mode_preference,
        frequency=user.frequency,
        silent_mode=user.silent_mode,
        expo_push_token=user.expo_push_token,
        timezone=user.timezone,
    )

