from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.models.notification import Notification
from app.schemas.notification import NotificationListResponse, NotificationActionResponse
from app.utils.notify import time_ago

# Works for both customers and vendors (same token, same users table)
router = APIRouter(prefix="/notifications", tags=["Notifications"])


def notification_to_dict(n: Notification):
    return {
        "id": n.id,
        "title": n.title,
        "message": n.message,
        "type": n.type,
        "booking_id": n.booking_id,
        "is_read": n.is_read,
        "time_ago": time_ago(n.created_at),
        "created_at": n.created_at
    }


def unread_count(user_id: int, db: Session) -> int:
    return db.query(Notification).filter(
        Notification.user_id == user_id, Notification.is_read.is_(False)
    ).count()


@router.get("", status_code=200, response_model=NotificationListResponse)
def get_notifications(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    rows = (
        db.query(Notification).filter(Notification.user_id == current_user.id)
        .order_by(Notification.id.desc()).limit(100).all()
    )
    return {
        "total": len(rows),
        "unread_count": unread_count(current_user.id, db),
        "notifications": [notification_to_dict(n) for n in rows]
    }


@router.put("/read-all", status_code=200, response_model=NotificationActionResponse)
def mark_all_read(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    db.query(Notification).filter(
        Notification.user_id == current_user.id, Notification.is_read.is_(False)
    ).update({"is_read": True})
    db.commit()
    return {"message": "All notifications marked as read", "unread_count": 0}


@router.put("/{notification_id}/read", status_code=200, response_model=NotificationActionResponse)
def mark_read(
    notification_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    row = db.query(Notification).filter(
        Notification.id == notification_id, Notification.user_id == current_user.id
    ).first()
    if not row:
        raise HTTPException(status_code=404, detail="Notification not found")

    row.is_read = True
    db.commit()
    return {"message": "Marked as read", "unread_count": unread_count(current_user.id, db)}