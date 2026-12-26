from datetime import datetime

from pydantic import BaseModel, Field


# ==========================================================
# REVIEWS
# ==========================================================

# Customer: after a Completed booking
class ReviewCreateRequest(BaseModel):
    booking_id: int
    rating: float = Field(..., ge=1, le=5)
    comment: str | None = None


# Vendor: Reviews tab -> Reply
class ReviewReplyRequest(BaseModel):
    reply: str


class ReviewResponse(BaseModel):
    id: int
    vendor_id: int
    booking_id: int
    customer_name: str
    service_name: str
    rating: float
    comment: str | None = None
    vendor_reply: str | None = None
    date_label: str                 # Eg: "14 Feb 2027"
    created_at: datetime


class ReviewListResponse(BaseModel):
    rating: float                   # average
    review_count: int
    reviews: list[ReviewResponse]


class ReviewActionResponse(BaseModel):
    message: str
    review: ReviewResponse