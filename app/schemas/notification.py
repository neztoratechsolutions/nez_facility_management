from datetime import datetime

from pydantic import BaseModel


class NotificationResponse(BaseModel):
    id: int
    title: str
    message: str
    type: str
    booking_id: int | None = None
    is_read: bool
    time_ago: str                   # Eg: "5 min ago"
    created_at: datetime


class NotificationListResponse(BaseModel):
    total: int
    unread_count: int
    notifications: list[NotificationResponse]


class NotificationActionResponse(BaseModel):
    message: str
    unread_count: int