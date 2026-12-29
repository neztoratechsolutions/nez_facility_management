from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.models.booking import (
    Booking, BOOKING_STATUSES, NEW_REQUEST, PENDING, ACCEPTED, COMPLETED, CANCELLED, FULL_DAY
)
from app.models.availability import VendorBlockedDate
from app.models.review import Review
from app.models.notification import Notification
from app.models.vendor_items import CATEGORY_ITEM_MODELS, ITEM_LABELS
from app.routers.bookings import month_range
from app.routers.reviews import review_to_dict
from app.routers.notifications import notification_to_dict
from app.schemas.booking import BookingStatusRequest, BookingActionResponse, VendorBookingListResponse
from app.schemas.availability import (
    BlockDateRequest,
    AvailabilityListResponse,
    BlockDateActionResponse,
)
from app.schemas.vendor_dashboard import DashboardResponse, EarningsResponse
from app.dashboards import get_category_overview
from app.utils.booking_helpers import get_slot, check_date_free, booking_to_dict, get_rating
from app.utils.notify import add_notification
from app.utils.categories import get_category_id

router = APIRouter(prefix="/vendor", tags=["Event Hall"])

# Which status can change to which (vendor side)
ALLOWED_CHANGES = {
    NEW_REQUEST: [ACCEPTED, PENDING, CANCELLED],
    PENDING: [ACCEPTED, CANCELLED],
    ACCEPTED: [COMPLETED, CANCELLED],
    COMPLETED: [],
    CANCELLED: [],
}


# ==========================================================
# HELPERS
# ==========================================================

def check_service_provider(user: User):
    if user.account_type != "service_provider":
        raise HTTPException(status_code=403, detail="Only service providers can access this")


def format_date(value: date) -> str:
    return value.strftime("%d %b %Y")


def item_to_dict(item):
    return {column.name: getattr(item, column.name) for column in item.__table__.columns}


def is_this_month(value: date) -> bool:
    today = date.today()
    return value.year == today.year and value.month == today.month


# ==========================================================
# DASHBOARD  (one API for the whole Dashboard tab)
# ==========================================================

@router.get("/dashboard", status_code=200, response_model=DashboardResponse)
def get_dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    check_service_provider(current_user)
    category = current_user.service_category
    today = date.today()

    # ---------- bookings & stats ----------
    bookings = db.query(Booking).filter(Booking.vendor_id == current_user.id).all()
    earning_bookings = [b for b in bookings if b.status in [ACCEPTED, COMPLETED]]

    stats = {
        "total_bookings": len(bookings),
        "pending_requests": len([b for b in bookings if b.status in [NEW_REQUEST, PENDING]]),
        "completed_events": len([b for b in bookings if b.status == COMPLETED]),
        "total_earnings": sum(b.amount for b in earning_bookings),
        "monthly_earnings": sum(b.amount for b in earning_bookings if is_this_month(b.event_date)),
    }

    recent_requests = sorted(
        [b for b in bookings if b.status in [NEW_REQUEST, PENDING]],
        key=lambda b: b.created_at, reverse=True
    )[:5]

    upcoming_events = sorted(
        [b for b in bookings if b.status == ACCEPTED and b.event_date >= today],
        key=lambda b: b.event_date
    )[:5]

    # ---------- items (halls / packages ...) ----------
    items = []
    model = CATEGORY_ITEM_MODELS.get(category)
    if model:
        items = db.query(model).filter(model.vendor_id == current_user.id).order_by(model.id.desc()).all()

    # Category panel (app/dashboards/event_hall.py, decoration.py, ...)
    title, metrics, details = get_category_overview(current_user, items)

    blocked_count = db.query(VendorBlockedDate).filter(
        VendorBlockedDate.vendor_id == current_user.id,
        VendorBlockedDate.blocked_date >= today
    ).count()

    # ---------- reviews & notifications ----------
    rating, review_count = get_rating(current_user.id, db)

    latest_review = (
        db.query(Review).filter(Review.vendor_id == current_user.id)
        .order_by(Review.id.desc()).first()
    )

    notifications = (
        db.query(Notification).filter(Notification.user_id == current_user.id)
        .order_by(Notification.id.desc()).limit(2).all()
    )
    unread = db.query(Notification).filter(
        Notification.user_id == current_user.id, Notification.is_read.is_(False)
    ).count()

    return {
        "vendor": {
            "id": current_user.id,
            "owner_name": current_user.name,
            "business_name": current_user.business_name,
            "category_id": get_category_id(category),
            "service_category": category,
            "service_areas": current_user.service_areas,
            "phone": current_user.phone,
            "email": current_user.email,
            "description": current_user.description,
            "profile_image": current_user.profile_image,
            "verification_status": "Registered Business",
            "rating": rating,
            "review_count": review_count
        },
        "stats": stats,
        "category_overview": {
            "title": title,
            "item_label": ITEM_LABELS.get(category, ("Item", "Items"))[1],
            "active_items": len([i for i in items if i.is_available]),
            "total_items": len(items),
            "metrics": metrics,
            "images": [i.image_url for i in items if i.image_url][:6],
            "blocked_dates_count": blocked_count
        },
        "profile_details": details,
        "recent_requests": [booking_to_dict(b) for b in recent_requests],
        "upcoming_events": [booking_to_dict(b) for b in upcoming_events],
        "items": [item_to_dict(i) for i in items[:2]],
        "latest_review": review_to_dict(latest_review) if latest_review else None,
        "notifications": [notification_to_dict(n) for n in notifications],
        "unread_notifications": unread
    }


# ==========================================================
# BOOKINGS TAB  (?status=New Request / Accepted / Pending / Completed / Cancelled)
# ==========================================================

@router.get("/bookings", status_code=200, response_model=VendorBookingListResponse)
def get_vendor_bookings(
    status: str | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    check_service_provider(current_user)

    bookings = (
        db.query(Booking).filter(Booking.vendor_id == current_user.id)
        .order_by(Booking.event_date.asc(), Booking.id.desc()).all()
    )

    counts = {"All": len(bookings)}
    for s in BOOKING_STATUSES:
        counts[s] = len([b for b in bookings if b.status == s])

    if status and status.strip() and status.strip() != "All":
        if status.strip() not in BOOKING_STATUSES:
            raise HTTPException(status_code=400, detail=f"Status must be one of: {', '.join(BOOKING_STATUSES)}")
        bookings = [b for b in bookings if b.status == status.strip()]

    return {
        "status": status,
        "counts": counts,
        "total": len(bookings),
        "bookings": [booking_to_dict(b) for b in bookings]
    }


# ==========================================================
# ACCEPT / REJECT / MARK AS COMPLETED
# ==========================================================

@router.put("/bookings/{booking_id}/status", status_code=200, response_model=BookingActionResponse)
def update_booking_status(
    booking_id: int,
    request: BookingStatusRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    check_service_provider(current_user)

    booking = db.query(Booking).filter(Booking.id == booking_id, Booking.vendor_id == current_user.id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    new_status = request.status.strip()
    if new_status not in BOOKING_STATUSES:
        raise HTTPException(status_code=400, detail=f"Status must be one of: {', '.join(BOOKING_STATUSES)}")

    if new_status == booking.status:
        raise HTTPException(status_code=400, detail=f"Booking is already {new_status}")

    if new_status not in ALLOWED_CHANGES[booking.status]:
        raise HTTPException(status_code=400, detail=f"A {booking.status} booking cannot be changed to {new_status}")

    if new_status == COMPLETED and booking.event_date > date.today():
        raise HTTPException(status_code=400, detail="You can mark as completed only on or after the event date")

    if new_status == ACCEPTED:
        # Dress shop: check that item's stock (other categories: whole vendor)
        stock = None
        model = CATEGORY_ITEM_MODELS.get(current_user.service_category)
        if model:
            item = db.query(model).filter(model.id == booking.item_id).first()
            stock = getattr(item, "stock_count", None) if item else None

        error = check_date_free(
            current_user.id, booking.event_date, booking.event_time or FULL_DAY, db, booking.id,
            category_id=booking.category_id, item_id=booking.item_id, stock=stock
        )
        if error:
            raise HTTPException(status_code=409, detail=f"{error}. Cancel or reschedule the other booking first.")

    booking.status = new_status

    messages = {
        ACCEPTED: ("Booking Accepted", f"{current_user.business_name} accepted your booking for {booking.service_name} on {format_date(booking.event_date)}"),
        PENDING: ("Booking Pending", f"{current_user.business_name} will confirm your booking for {booking.service_name} soon"),
        COMPLETED: ("Event Completed", f"Hope you enjoyed {booking.service_name}! Please rate {current_user.business_name}"),
        CANCELLED: ("Booking Cancelled", f"{current_user.business_name} could not accept your booking for {booking.service_name} on {format_date(booking.event_date)}"),
    }
    title, message = messages[new_status]
    add_notification(db, booking.customer_id, title, message, "booking", booking.id)

    db.commit()
    db.refresh(booking)

    return {"message": f"Booking {new_status.lower()}", "booking": booking_to_dict(booking)}


# ==========================================================
# AVAILABILITY TAB  (?month=2027-02)
# ==========================================================

@router.get("/availability", status_code=200, response_model=AvailabilityListResponse)
def get_vendor_availability(
    month: str | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    check_service_provider(current_user)

    query = db.query(VendorBlockedDate).filter(VendorBlockedDate.vendor_id == current_user.id)
    bookings_query = db.query(Booking).filter(
        Booking.vendor_id == current_user.id,
        Booking.status.in_([ACCEPTED, COMPLETED])
    )

    if month:
        start, end = month_range(month)
        query = query.filter(VendorBlockedDate.blocked_date >= start, VendorBlockedDate.blocked_date < end)
        bookings_query = bookings_query.filter(Booking.event_date >= start, Booking.event_date < end)
    else:
        today = date.today()
        query = query.filter(VendorBlockedDate.blocked_date >= today)
        bookings_query = bookings_query.filter(Booking.event_date >= today)

    blocked = query.order_by(VendorBlockedDate.blocked_date).all()
    bookings = bookings_query.order_by(Booking.event_date).all()

    return {
        "month": month,
        "total_blocked": len(blocked),
        "blocked_dates": [
            {"id": b.id, "date": b.blocked_date, "slot": b.slot, "reason": b.reason, "created_at": b.created_at}
            for b in blocked
        ],
        "bookings": [
            {"id": b.id, "customer_name": b.customer_name, "service_name": b.service_name,
             "event_date": b.event_date, "event_time": b.event_time, "status": b.status}
            for b in bookings
        ]
    }


@router.post("/availability", status_code=201, response_model=BlockDateActionResponse)
def block_date(
    request: BlockDateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    check_service_provider(current_user)

    if request.date < date.today():
        raise HTTPException(status_code=400, detail="You cannot block a past date")

    slot = get_slot(request.slot)
    if not slot:
        raise HTTPException(status_code=400, detail="Slot must be Full Day, Morning or Evening")

    existing = db.query(VendorBlockedDate).filter(
        VendorBlockedDate.vendor_id == current_user.id,
        VendorBlockedDate.blocked_date == request.date
    ).all()
    for row in existing:
        if row.slot == slot or row.slot == FULL_DAY:
            raise HTTPException(status_code=409, detail="This date is already blocked")

    # Blocking the full day replaces Morning / Evening blocks of that date
    if slot == FULL_DAY:
        for row in existing:
            db.delete(row)

    accepted = db.query(Booking).filter(
        Booking.vendor_id == current_user.id,
        Booking.event_date == request.date,
        Booking.status == ACCEPTED
    ).all()
    for booking in accepted:
        if slot == FULL_DAY or (booking.event_time or FULL_DAY) in [FULL_DAY, slot]:
            raise HTTPException(status_code=409, detail="You have an accepted booking on this date")

    row = VendorBlockedDate(
        vendor_id=current_user.id,
        blocked_date=request.date,
        slot=slot,
        reason=(request.reason or "").strip() or None
    )
    db.add(row)
    db.commit()
    db.refresh(row)

    total = db.query(VendorBlockedDate).filter(
        VendorBlockedDate.vendor_id == current_user.id,
        VendorBlockedDate.blocked_date >= date.today()
    ).count()

    return {
        "message": f"{format_date(row.blocked_date)} ({slot}) blocked",
        "blocked_date": {"id": row.id, "date": row.blocked_date, "slot": row.slot,
                         "reason": row.reason, "created_at": row.created_at},
        "total_blocked": total
    }


@router.delete("/availability/{blocked_id}", status_code=200, response_model=BlockDateActionResponse)
def unblock_date(
    blocked_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    check_service_provider(current_user)

    row = db.query(VendorBlockedDate).filter(
        VendorBlockedDate.id == blocked_id,
        VendorBlockedDate.vendor_id == current_user.id
    ).first()
    if not row:
        raise HTTPException(status_code=404, detail="Blocked date not found")

    label = f"{format_date(row.blocked_date)} ({row.slot})"
    db.delete(row)
    db.commit()

    total = db.query(VendorBlockedDate).filter(
        VendorBlockedDate.vendor_id == current_user.id,
        VendorBlockedDate.blocked_date >= date.today()
    ).count()

    return {"message": f"{label} is available again", "blocked_date": None, "total_blocked": total}


# ==========================================================
# EARNINGS TAB
# ==========================================================

@router.get("/earnings", status_code=200, response_model=EarningsResponse)
def get_earnings(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    check_service_provider(current_user)

    bookings = (
        db.query(Booking)
        .filter(Booking.vendor_id == current_user.id, Booking.status.in_([ACCEPTED, COMPLETED]))
        .order_by(Booking.event_date.desc())
        .all()
    )

    completed = sum(b.amount for b in bookings if b.status == COMPLETED)
    pending = sum(b.amount for b in bookings if b.status == ACCEPTED)

    return {
        "total_earnings": completed + pending,
        "monthly_earnings": sum(b.amount for b in bookings if is_this_month(b.event_date)),
        "completed_earnings": completed,
        "pending_earnings": pending,
        "history": [
            {
                "id": b.id,
                "title": b.service_name,
                "customer_name": b.customer_name,
                "date_label": format_date(b.event_date),
                "event_date": b.event_date,
                "amount": b.amount,
                "status": "Settled" if b.status == COMPLETED else "Pending"
            }
            for b in bookings
        ]
    }