from datetime import date
from typing import Any

from pydantic import BaseModel

from app.schemas.booking import BookingResponse
from app.schemas.review import ReviewResponse
from app.schemas.notification import NotificationResponse


# ==========================================================
# VENDOR DASHBOARD  (Dashboard tab, one API for the whole screen)
# ==========================================================

class DashboardVendor(BaseModel):
    id: int
    owner_name: str
    business_name: str | None = None
    category_id: int | None = None
    service_category: str | None = None
    service_areas: str | None = None
    phone: str
    email: str
    description: str | None = None
    profile_image: str | None = None
    verification_status: str          # Eg: "Registered Business"
    rating: float
    review_count: int


class DashboardStats(BaseModel):
    total_bookings: int
    pending_requests: int             # New Request + Pending
    completed_events: int
    total_earnings: float             # Accepted + Completed
    monthly_earnings: float           # this month's events


class MetricTile(BaseModel):
    label: str                        # Eg: "Guest Capacity"
    value: str                        # Eg: "1,200 Guests"


class CategoryOverview(BaseModel):
    title: str                        # Eg: "Hall Capacity & Venue Facilities"
    item_label: str                   # Eg: "Halls"
    active_items: int                 # Eg: "3 Active Halls"
    total_items: int
    metrics: list[MetricTile]         # 4 tiles
    images: list[str]                 # item images (horizontal strip)
    blocked_dates_count: int


class DashboardResponse(BaseModel):
    vendor: DashboardVendor
    stats: DashboardStats
    category_overview: CategoryOverview
    profile_details: dict[str, str]   # "Event Hall Profile Details" card
    recent_requests: list[BookingResponse]
    upcoming_events: list[BookingResponse]
    items: list[dict[str, Any]]       # "My Halls" (latest 2)
    latest_review: ReviewResponse | None = None
    notifications: list[NotificationResponse]
    unread_notifications: int


# ==========================================================
# EARNINGS  (Earnings tab)
# ==========================================================

class EarningEntry(BaseModel):
    id: int                           # booking id
    title: str                        # service name
    customer_name: str
    date_label: str                   # Eg: "14 Feb 2027"
    event_date: date
    amount: float
    status: str                       # "Settled" (Completed) / "Pending" (Accepted)


class EarningsResponse(BaseModel):
    total_earnings: float
    monthly_earnings: float
    completed_earnings: float
    pending_earnings: float
    history: list[EarningEntry]