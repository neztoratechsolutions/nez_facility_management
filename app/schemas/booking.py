from datetime import date, datetime

from pydantic import BaseModel, Field


# ==========================================================
# BOOKING SCHEMAS
# ==========================================================

# Customer: vendor detail page -> "Book This Venue" -> "Confirm Booking Request"
class BookingCreateRequest(BaseModel):
    category_id: int                       # Eg: 1 (Event Hall)
    item_id: int                           # package id (Eg: hall id)
    event_date: date                       # "2027-02-14"
    event_time: str | None = "Full Day"    # Full Day / Morning / Evening
    guests: int | None = Field(None, ge=1)
    event_location: str | None = None
    notes: str | None = None


# Vendor: Accept / Reject / Mark as Completed
class BookingStatusRequest(BaseModel):
    status: str                            # Accepted / Pending / Completed / Cancelled


class BookingResponse(BaseModel):
    id: int
    customer_id: int
    customer_name: str
    customer_phone: str
    vendor_id: int
    category_id: int | None = None
    category: str
    item_id: int
    service_name: str
    event_date: date
    event_time: str | None = None
    event_location: str | None = None
    guests: int | None = None
    notes: str | None = None
    amount: float
    status: str
    created_at: datetime


class CustomerBooking(BookingResponse):
    business_name: str | None = None       # vendor business name
    can_review: bool = False               # Completed and not reviewed yet


class BookingActionResponse(BaseModel):
    message: str
    booking: BookingResponse


class CustomerBookingListResponse(BaseModel):
    total: int
    bookings: list[CustomerBooking]


# Vendor Bookings page: tabs with counts
class VendorBookingListResponse(BaseModel):
    status: str | None = None
    counts: dict[str, int]                 # {"All": 5, "New Request": 2, ...}
    total: int
    bookings: list[BookingResponse]


# Customer: event hall calendar (red = booked)
class AvailabilityDay(BaseModel):
    date: date
    slot: str                              # Full Day / Morning / Evening
    type: str                              # "booked" / "blocked"


class VendorAvailabilityResponse(BaseModel):
    vendor_id: int
    month: str                             # "2027-02"
    unavailable: list[AvailabilityDay]