from datetime import datetime

from pydantic import BaseModel


class ThemeTrendPoint(BaseModel):
    theme: str
    count: int


class RecentCheckIn(BaseModel):
    id: int
    timestamp: datetime
    detected_themes: list[str]


class DashboardThemeTrendResponse(BaseModel):
    items: list[ThemeTrendPoint]


class DashboardRecentCheckInsResponse(BaseModel):
    items: list[RecentCheckIn]

