from datetime import date, datetime

from pydantic import BaseModel


# ==========================================================
# VENDOR AVAILABILITY  (Availability tab)
# ==========================================================

class BlockDateRequest(BaseModel):
    date: date                      # "2027-02-14"
    slot: str | None = "Full Day"   # Full Day / Morning / Evening
    reason: str | None = None


class BlockedDateResponse(BaseModel):
    id: int
    date: date
    slot: str
    reason: str | None = None
    created_at: datetime


class DayBooking(BaseModel):
    id: int
    customer_name: str
    service_name: str
    event_date: date
    event_time: str | None = None
    status: str


class AvailabilityListResponse(BaseModel):
    month: str | None = None
    total_blocked: int
    blocked_dates: list[BlockedDateResponse]
    bookings: list[DayBooking]      # accepted / completed bookings in that month


class BlockDateActionResponse(BaseModel):
    message: str
    blocked_date: BlockedDateResponse | None = None
    total_blocked: int