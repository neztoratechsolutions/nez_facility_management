from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.models.wishlist import Wishlist
from app.routers.services import active_vendors_query, build_vendor_cards
from app.schemas.wishlist import (
    WishlistListResponse,
    WishlistActionResponse,
    WishlistCheckResponse,
)

router = APIRouter(prefix="/wishlist", tags=["Wishlist (Customer)"])


def get_vendor_or_404(vendor_id: int, db: Session) -> User:
    vendor = active_vendors_query(db).filter(User.id == vendor_id).first()
    if not vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")
    return vendor


def wishlist_count(user_id: int, db: Session) -> int:
    return db.query(Wishlist).filter(Wishlist.user_id == user_id).count()


# ==========================================================
# GET MY WISHLIST  (Wishlist page, search box = ?search=)
# ==========================================================

@router.get("", status_code=200, response_model=WishlistListResponse)
def get_my_wishlist(
    search: str | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = (
        active_vendors_query(db)
        .join(Wishlist, Wishlist.vendor_id == User.id)
        .filter(Wishlist.user_id == current_user.id)
    )

    if search and search.strip():
        text = f"%{search.strip()}%"
        query = query.filter(
            or_(
                User.business_name.ilike(text),
                User.service_category.ilike(text),
                User.service_areas.ilike(text)
            )
        )

    vendors = query.order_by(Wishlist.id.desc()).all()

    return {
        "total": len(vendors),
        "vendors": build_vendor_cards(vendors, db)
    }


# ==========================================================
# CHECK ONE VENDOR  (detail page heart icon: filled or not)
# ==========================================================

@router.get("/check/{vendor_id}", status_code=200, response_model=WishlistCheckResponse)
def check_wishlist(
    vendor_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    exists = db.query(Wishlist).filter(
        Wishlist.user_id == current_user.id,
        Wishlist.vendor_id == vendor_id
    ).first()

    return {
        "vendor_id": vendor_id,
        "is_wishlisted": exists is not None
    }


# ==========================================================
# ADD TO WISHLIST  (heart icon tap)
# ==========================================================

@router.post("/{vendor_id}", status_code=201, response_model=WishlistActionResponse)
def add_to_wishlist(
    vendor_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    get_vendor_or_404(vendor_id, db)

    if vendor_id == current_user.id:
        raise HTTPException(status_code=400, detail="You cannot add your own business to wishlist")

    exists = db.query(Wishlist).filter(
        Wishlist.user_id == current_user.id,
        Wishlist.vendor_id == vendor_id
    ).first()

    if exists:
        raise HTTPException(status_code=409, detail="Already in your wishlist")

    db.add(Wishlist(user_id=current_user.id, vendor_id=vendor_id))
    db.commit()

    return {
        "message": "Added to wishlist",
        "vendor_id": vendor_id,
        "is_wishlisted": True,
        "total": wishlist_count(current_user.id, db)
    }


# ==========================================================
# REMOVE FROM WISHLIST  (heart icon tap again)
# ==========================================================

@router.delete("/{vendor_id}", status_code=200, response_model=WishlistActionResponse)
def remove_from_wishlist(
    vendor_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    item = db.query(Wishlist).filter(
        Wishlist.user_id == current_user.id,
        Wishlist.vendor_id == vendor_id
    ).first()

    if not item:
        raise HTTPException(status_code=404, detail="Not in your wishlist")

    db.delete(item)
    db.commit()

    return {
        "message": "Removed from wishlist",
        "vendor_id": vendor_id,
        "is_wishlisted": False,
        "total": wishlist_count(current_user.id, db)
    }