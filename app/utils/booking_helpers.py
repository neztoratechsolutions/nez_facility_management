from datetime import date

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.booking import Booking, ACCEPTED, COMPLETED, FULL_DAY, BOOKING_SLOTS
from app.models.availability import VendorBlockedDate
from app.models.review import Review
from app.utils.categories import category_name_by_id


# These categories are booked per item, not the whole vendor.
# Wedding Dress: one dress can be booked up to its stock_count on a day.
# Tourism: each tour package can be booked once per date (other packages stay open).
STOCK_CATEGORIES = ["Wedding Dress", "Tourism"]


# These categories are priced per guest (per plate).
# Booking amount = price x guests, guests must be within min / max guests.
PER_GUEST_CATEGORIES = ["Catering"]


def is_stock_category(category_id: int | None) -> bool:
    return category_name_by_id(category_id) in STOCK_CATEGORIES


def get_slot(value: str | None) -> str | None:
    # "morning" / "Morning Slot" -> "Morning"; empty -> "Full Day"
    if not value or not value.strip():
        return FULL_DAY
    text = value.strip().lower()
    for slot in BOOKING_SLOTS:
        if text.startswith(slot.lower().split()[0]):
            return slot
    return None


def slots_conflict(slot_a: str, slot_b: str) -> bool:
    # Full Day clashes with everything, Morning clashes with Morning ...
    return slot_a == FULL_DAY or slot_b == FULL_DAY or slot_a == slot_b


def check_date_free(vendor_id: int, event_date: date, slot: str, db: Session,
                    ignore_booking_id: int | None = None,
                    category_id: int | None = None, item_id: int | None = None,
                    stock: int | None = None) -> str | None:
    """Returns an error message if the vendor is not free on that date/slot, else None.
    For STOCK_CATEGORIES pass category_id, item_id and stock (item's stock_count)."""

    blocked = db.query(VendorBlockedDate).filter(
        VendorBlockedDate.vendor_id == vendor_id,
        VendorBlockedDate.blocked_date == event_date
    ).all()
    for row in blocked:
        if slots_conflict(row.slot, slot):
            return "Vendor is not available on this date"

    query = db.query(Booking).filter(
        Booking.vendor_id == vendor_id,
        Booking.event_date == event_date,
        Booking.status.in_([ACCEPTED, COMPLETED])
    )
    if ignore_booking_id:
        query = query.filter(Booking.id != ignore_booking_id)

    # Dress shop: only this item, allowed up to its stock
    if is_stock_category(category_id) and item_id:
        if stock is not None and stock <= 0:
            return "This item is out of stock"

        limit = stock if stock else 1
        booked = query.filter(
            Booking.category_id == category_id,
            Booking.item_id == item_id
        ).count()

        if booked >= limit:
            return "This item is fully booked on this date"
        return None

    for booking in query.all():
        if slots_conflict(booking.event_time or FULL_DAY, slot):
            return "This date is already booked"

    return None


def booking_to_dict(booking: Booking) -> dict:
    return {
        "id": booking.id,
        "customer_id": booking.customer_id,
        "customer_name": booking.customer_name,
        "customer_phone": booking.customer_phone,
        "vendor_id": booking.vendor_id,
        "category_id": booking.category_id,
        "category": category_name_by_id(booking.category_id),
        "item_id": booking.item_id,
        "service_name": booking.service_name,
        "event_date": booking.event_date,
        "event_time": booking.event_time,
        "event_location": booking.event_location,
        "guests": booking.guests,
        "notes": booking.notes,
        "amount": booking.amount,
        "status": booking.status,
        "created_at": booking.created_at
    }


def get_rating(vendor_id: int, db: Session) -> tuple[float, int]:
    """(average rating rounded to 1 decimal, review count)"""
    avg, count = db.query(func.avg(Review.rating), func.count(Review.id)).filter(
        Review.vendor_id == vendor_id
    ).first()
    return (round(float(avg), 1) if avg else 0.0), (count or 0)


def get_ratings(vendor_ids: list, db: Session) -> dict:
    """{vendor_id: (rating, count)} for many vendors (one query)."""
    if not vendor_ids:
        return {}
    rows = (
        db.query(Review.vendor_id, func.avg(Review.rating), func.count(Review.id))
        .filter(Review.vendor_id.in_(vendor_ids))
        .group_by(Review.vendor_id)
        .all()
    )
    return {vendor_id: (round(float(avg), 1), count) for vendor_id, avg, count in rows}