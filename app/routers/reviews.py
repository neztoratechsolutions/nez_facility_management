from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.models.booking import Booking, COMPLETED
from app.models.review import Review
from app.schemas.review import (
    ReviewCreateRequest,
    ReviewReplyRequest,
    ReviewResponse,
    ReviewListResponse,
    ReviewActionResponse,
)
from app.utils.booking_helpers import get_rating
from app.utils.notify import add_notification

router = APIRouter(tags=["Reviews"])


def review_to_dict(review: Review):
    return {
        "id": review.id,
        "vendor_id": review.vendor_id,
        "booking_id": review.booking_id,
        "customer_name": review.customer_name,
        "service_name": review.service_name,
        "rating": review.rating,
        "comment": review.comment,
        "vendor_reply": review.vendor_reply,
        "date_label": review.created_at.strftime("%d %b %Y"),
        "created_at": review.created_at
    }


def reviews_response(vendor_id: int, db: Session):
    reviews = db.query(Review).filter(Review.vendor_id == vendor_id).order_by(Review.id.desc()).all()
    rating, count = get_rating(vendor_id, db)
    return {"rating": rating, "review_count": count, "reviews": [review_to_dict(r) for r in reviews]}


# ==========================================================
# CUSTOMER: WRITE A REVIEW  (only after the booking is Completed)
# ==========================================================

@router.post("/reviews", status_code=201, response_model=ReviewActionResponse)
def create_review(
    request: ReviewCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.account_type != "customer":
        raise HTTPException(status_code=403, detail="Only customers can write reviews")

    booking = db.query(Booking).filter(
        Booking.id == request.booking_id,
        Booking.customer_id == current_user.id
    ).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    if booking.status != COMPLETED:
        raise HTTPException(status_code=400, detail="You can review only after the event is completed")

    if db.query(Review).filter(Review.booking_id == booking.id).first():
        raise HTTPException(status_code=409, detail="You already reviewed this booking")

    review = Review(
        vendor_id=booking.vendor_id,
        customer_id=current_user.id,
        booking_id=booking.id,
        customer_name=current_user.name,
        service_name=booking.service_name,
        rating=round(request.rating, 1),
        comment=(request.comment or "").strip() or None
    )
    db.add(review)

    add_notification(
        db, booking.vendor_id,
        "New Review",
        f"{current_user.name} rated {booking.service_name} {review.rating} stars",
        "review", booking.id
    )

    db.commit()
    db.refresh(review)

    return {"message": "Thank you for your review", "review": review_to_dict(review)}


# ==========================================================
# PUBLIC: REVIEWS OF A VENDOR  (vendor detail page, no token)
# ==========================================================

@router.get("/reviews/vendor/{vendor_id}", status_code=200, response_model=ReviewListResponse)
def get_vendor_reviews_public(vendor_id: int, db: Session = Depends(get_db)):
    return reviews_response(vendor_id, db)


# ==========================================================
# VENDOR: MY REVIEWS  (Reviews tab)
# ==========================================================

@router.get("/vendor/reviews", status_code=200, response_model=ReviewListResponse)
def get_my_reviews(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.account_type != "service_provider":
        raise HTTPException(status_code=403, detail="Only service providers can access this")
    return reviews_response(current_user.id, db)


# ==========================================================
# VENDOR: REPLY / EDIT REPLY
# ==========================================================

@router.put("/vendor/reviews/{review_id}/reply", status_code=200, response_model=ReviewActionResponse)
def reply_to_review(
    review_id: int,
    request: ReviewReplyRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.account_type != "service_provider":
        raise HTTPException(status_code=403, detail="Only service providers can access this")

    review = db.query(Review).filter(Review.id == review_id, Review.vendor_id == current_user.id).first()
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")

    reply = request.reply.strip()
    if not reply:
        raise HTTPException(status_code=400, detail="Please enter a reply")

    review.vendor_reply = reply

    add_notification(
        db, review.customer_id,
        "Vendor Replied",
        f"{current_user.business_name} replied to your review",
        "review", review.booking_id
    )

    db.commit()
    db.refresh(review)

    return {"message": "Reply saved", "review": review_to_dict(review)}