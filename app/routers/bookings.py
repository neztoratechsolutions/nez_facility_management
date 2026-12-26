from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.models.booking import (
    Booking, NEW_REQUEST, PENDING, ACCEPTED, COMPLETED, CANCELLED, FULL_DAY
)
from app.models.availability import VendorBlockedDate
from app.models.review import Review
from app.models.vendor_items import CATEGORY_ITEM_MODELS
from app.utils.categories import get_category_name
from app.schemas.booking import (
    BookingCreateRequest,
    BookingActionResponse,
    CustomerBookingListResponse,
    VendorAvailabilityResponse,
)
from app.utils.booking_helpers import get_slot, check_date_free, booking_to_dict
from app.utils.notify import add_notification

router = APIRouter(prefix="/bookings", tags=["Bookings (Customer)"])


def check_customer(user: User):
    if user.account_type != "customer":
        raise HTTPException(status_code=403, detail="Only customers can book services")


def month_range(month: str | None):
    """'2027-02' -> (2027-02-01, 2027-03-01). Default: this month."""
    try:
        if month:
            year, mon = [int(x) for x in month.split("-")]
            start = date(year, mon, 1)
        else:
            today = date.today()
            start = date(today.year, today.month, 1)
    except (ValueError, TypeError):
        raise HTTPException(status_code=400, detail="Month must be like 2027-02")

    end = date(start.year + 1, 1, 1) if start.month == 12 else date(start.year, start.month + 1, 1)
    return start, end


# ==========================================================
# VENDOR CALENDAR FOR CUSTOMERS  (detail page: red = booked)
# Eg: /bookings/availability/5?month=2027-02   (no token needed)
# ==========================================================

@router.get("/availability/{vendor_id}", status_code=200, response_model=VendorAvailabilityResponse)
def get_vendor_availability(vendor_id: int, month: str | None = None, db: Session = Depends(get_db)):

    vendor = db.query(User).filter(
        User.id == vendor_id,
        User.account_type == "service_provider",
        User.is_active.is_(True)
    ).first()
    if not vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")

    start, end = month_range(month)

    unavailable = []

    bookings = db.query(Booking).filter(
        Booking.vendor_id == vendor_id,
        Booking.event_date >= start,
        Booking.event_date < end,
        Booking.status.in_([ACCEPTED, COMPLETED])
    ).all()
    for booking in bookings:
        unavailable.append({"date": booking.event_date, "slot": booking.event_time or FULL_DAY, "type": "booked"})

    blocked = db.query(VendorBlockedDate).filter(
        VendorBlockedDate.vendor_id == vendor_id,
        VendorBlockedDate.blocked_date >= start,
        VendorBlockedDate.blocked_date < end
    ).all()
    for row in blocked:
        unavailable.append({"date": row.blocked_date, "slot": row.slot, "type": "blocked"})

    unavailable.sort(key=lambda x: x["date"])

    return {
        "vendor_id": vendor_id,
        "month": start.strftime("%Y-%m"),
        "unavailable": unavailable
    }


# ==========================================================
# BOOK A PACKAGE  ("Book This Venue" -> "Confirm Booking Request")
# ==========================================================

@router.post("", status_code=201, response_model=BookingActionResponse)
def create_booking(
    request: BookingCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    check_customer(current_user)

    category = get_category_name(request.category_id, db)
    model = CATEGORY_ITEM_MODELS[category]

    item = db.query(model).filter(model.id == request.item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    vendor = db.query(User).filter(User.id == item.vendor_id, User.is_active.is_(True)).first()
    if not vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")

    if not item.is_available:
        raise HTTPException(status_code=400, detail="This item is not available now")

    if request.event_date < date.today():
        raise HTTPException(status_code=400, detail="Please select a future date")

    slot = get_slot(request.event_time)
    if not slot:
        raise HTTPException(status_code=400, detail="Event time must be Full Day, Morning or Evening")

    error = check_date_free(vendor.id, request.event_date, slot, db)
    if error:
        raise HTTPException(status_code=409, detail=error)

    # Same customer, same package, same date & slot -> already requested
    duplicate = db.query(Booking).filter(
        Booking.customer_id == current_user.id,
        Booking.category == category,
        Booking.item_id == item.id,
        Booking.event_date == request.event_date,
        Booking.event_time == slot,
        Booking.status.in_([NEW_REQUEST, PENDING, ACCEPTED])
    ).first()
    if duplicate:
        raise HTTPException(status_code=409, detail="You already requested this booking")

    booking = Booking(
        customer_id=current_user.id,
        vendor_id=vendor.id,
        category=category,
        item_id=item.id,
        service_name=item.title,
        customer_name=current_user.name,
        customer_phone=current_user.phone,
        event_date=request.event_date,
        event_time=slot,
        event_location=(request.event_location or "").strip() or vendor.business_address,
        guests=request.guests,
        notes=(request.notes or "").strip() or None,
        amount=item.price,
        status=NEW_REQUEST
    )
    db.add(booking)
    db.flush()

    add_notification(
        db, vendor.id,
        "New Booking Request",
        f"{current_user.name} requested {item.title} on {request.event_date.strftime('%d %b %Y')} ({slot})",
        "booking", booking.id
    )

    db.commit()
    db.refresh(booking)

    return {"message": "Booking request sent successfully", "booking": booking_to_dict(booking)}


# ==========================================================
# MY BOOKINGS  (customer)
# ==========================================================

@router.get("/my", status_code=200, response_model=CustomerBookingListResponse)
def get_my_bookings(
    status: str | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    check_customer(current_user)

    query = db.query(Booking).filter(Booking.customer_id == current_user.id)
    if status and status.strip():
        query = query.filter(Booking.status == status.strip())

    bookings = query.order_by(Booking.event_date.desc(), Booking.id.desc()).all()

    vendor_ids = {b.vendor_id for b in bookings}
    names = {}
    if vendor_ids:
        names = {u.id: u.business_name for u in db.query(User).filter(User.id.in_(vendor_ids)).all()}

    reviewed = set()
    if bookings:
        reviewed = {r.booking_id for r in db.query(Review.booking_id).filter(
            Review.booking_id.in_([b.id for b in bookings])
        ).all()}

    result = []
    for booking in bookings:
        data = booking_to_dict(booking)
        data["business_name"] = names.get(booking.vendor_id)
        data["can_review"] = booking.status == COMPLETED and booking.id not in reviewed
        result.append(data)

    return {"total": len(result), "bookings": result}


# ==========================================================
# CANCEL MY BOOKING  (customer)
# ==========================================================

@router.put("/{booking_id}/cancel", status_code=200, response_model=BookingActionResponse)
def cancel_my_booking(
    booking_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    check_customer(current_user)

    booking = db.query(Booking).filter(Booking.id == booking_id, Booking.customer_id == current_user.id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    if booking.status not in [NEW_REQUEST, PENDING, ACCEPTED]:
        raise HTTPException(status_code=400, detail=f"A {booking.status} booking cannot be cancelled")

    booking.status = CANCELLED

    add_notification(
        db, booking.vendor_id,
        "Booking Cancelled",
        f"{booking.customer_name} cancelled {booking.service_name} on {booking.event_date.strftime('%d %b %Y')}",
        "booking", booking.id
    )

    db.commit()
    db.refresh(booking)

    return {"message": "Booking cancelled", "booking": booking_to_dict(booking)}