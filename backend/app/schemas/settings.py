from pydantic import BaseModel, Field


class UserSettingsOut(BaseModel):
    mode_preference: str
    frequency: str
    silent_mode: bool
    expo_push_token: str | None = None
    timezone: str


class UserSettingsUpdate(BaseModel):
    mode_preference: str | None = None
    frequency: str | None = Field(default=None, pattern="^(biweekly|monthly|quarterly)$")
    silent_mode: bool | None = None
    expo_push_token: str | None = None
    timezone: str | None = None

