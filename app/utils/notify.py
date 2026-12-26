from datetime import datetime

from sqlalchemy.orm import Session

from app.models.notification import Notification


def add_notification(db: Session, user_id: int, title: str, message: str,
                     type: str = "general", booking_id: int | None = None):
    """Adds a notification. The caller commits."""
    db.add(Notification(
        user_id=user_id,
        title=title,
        message=message,
        type=type,
        booking_id=booking_id
    ))


def time_ago(created_at: datetime) -> str:
    """'Just now', '5 min ago', '2 hours ago', '3 days ago' (same style as the app)."""
    seconds = int((datetime.utcnow() - created_at).total_seconds())
    if seconds < 60:
        return "Just now"
    if seconds < 3600:
        return f"{seconds // 60} min ago"
    if seconds < 86400:
        hours = seconds // 3600
        return f"{hours} hour{'s' if hours > 1 else ''} ago"
    days = seconds // 86400
    return f"{days} day{'s' if days > 1 else ''} ago"