from datetime import datetime

from sqlalchemy import Column, Integer, String, Text, Float, Date, DateTime, ForeignKey

from app.database import Base


# Booking status values (same as the vendor app tabs)
NEW_REQUEST = "New Request"
ACCEPTED = "Accepted"
PENDING = "Pending"
COMPLETED = "Completed"
CANCELLED = "Cancelled"
BOOKING_STATUSES = [NEW_REQUEST, ACCEPTED, PENDING, COMPLETED, CANCELLED]

# Time slots (Availability page: Morning / Evening, or the full day)
FULL_DAY = "Full Day"
MORNING = "Morning"
EVENING = "Evening"
BOOKING_SLOTS = [FULL_DAY, MORNING, EVENING]


class Booking(Base):
    """Customer booking request for a vendor package (Eg: an event hall)."""

    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    vendor_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)

    # Which package was booked (category_id + id in that category's items table)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)   # Eg: 1 (Event Hall)
    item_id = Column(Integer, nullable=False)
    service_name = Column(String(200), nullable=False)       # item title at booking time

    # Copied from the customer at booking time
    customer_name = Column(String(150), nullable=False)
    customer_phone = Column(String(20), nullable=False)

    event_date = Column(Date, nullable=False, index=True)
    event_time = Column(String(20), default=FULL_DAY)       # Full Day / Morning / Evening
    event_location = Column(Text, nullable=True)
    guests = Column(Integer, nullable=True)
    notes = Column(Text, nullable=True)

    amount = Column(Float, nullable=False, default=0)        # item price at booking time
    status = Column(String(30), default=NEW_REQUEST, index=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)