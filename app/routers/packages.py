import math

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.database import get_db
from app.models.user import User
from app.models.vendor_items import CATEGORY_ITEM_MODELS, ITEM_LABELS
from app.routers.services import item_to_dict, active_vendors_query
from app.utils.categories import get_category_id, get_category_name
from app.schemas.packages import (
    PackageListResponse,
    PackageDetailResponse,
    VendorPackagesResponse,
)
from app.utils.booking_helpers import get_rating, get_ratings

router = APIRouter(prefix="/services", tags=["Packages (Customer)"])

SORT_OPTIONS = ["newest", "price_low", "price_high"]


# ==========================================================
# HELPERS
# ==========================================================

def item_label(category: str) -> str:
    return ITEM_LABELS.get(category, ("Item", "Items"))[1]


def sort_items(query, model, sort: str):
    if sort not in SORT_OPTIONS:
        raise HTTPException(status_code=400, detail=f"Sort must be one of: {', '.join(SORT_OPTIONS)}")
    if sort == "price_low":
        return query.order_by(model.price.asc(), model.id.desc())
    if sort == "price_high":
        return query.order_by(model.price.desc(), model.id.desc())
    return query.order_by(model.id.desc())


def vendor_to_dict(vendor: User, rating: tuple) -> dict:
    return {
        "id": vendor.id,
        "business_name": vendor.business_name,
        "owner_name": vendor.name,
        "service_areas": vendor.service_areas,
        "business_address": vendor.business_address,
        "profile_image": vendor.profile_image,
        "rating": rating[0],
        "review_count": rating[1]
    }


# ==========================================================
# ALL PACKAGES OF ONE CATEGORY  (all vendors)
# Eg: /services/category/1/items?search=royal&city=madurai&min_price=10000&sort=price_low
# ==========================================================

@router.get("/category/{category_id}/items", status_code=200, response_model=PackageListResponse)
def get_category_items(
    category_id: int,
    search: str | None = None,
    city: str | None = None,
    min_price: float | None = Query(None, ge=0),
    max_price: float | None = Query(None, ge=0),
    sort: str = "newest",
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=50),
    db: Session = Depends(get_db)
):
    category = get_category_name(category_id, db)
    model = CATEGORY_ITEM_MODELS[category]

    # Only available items of active vendors of this category
    query = (
        db.query(model, User)
        .join(User, User.id == model.vendor_id)
        .filter(
            model.is_available.is_(True),
            User.account_type == "service_provider",
            User.is_active.is_(True),
            User.service_category == category
        )
    )

    if search and search.strip():
        text = f"%{search.strip()}%"
        query = query.filter(
            or_(
                model.title.ilike(text),
                model.category_tag.ilike(text),
                model.description.ilike(text),
                User.business_name.ilike(text)
            )
        )

    if city and city.strip():
        text = f"%{city.strip()}%"
        query = query.filter(
            or_(
                User.service_areas.ilike(text),
                User.business_address.ilike(text)
            )
        )

    if min_price is not None:
        query = query.filter(model.price >= min_price)

    if max_price is not None:
        query = query.filter(model.price <= max_price)

    total = query.count()

    rows = (
        sort_items(query, model, sort)
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )

    ratings = get_ratings(list({vendor.id for _, vendor in rows}), db)

    items = []
    for item, vendor in rows:
        items.append({
            "category_id": category_id,
            "category": category,
            "item": item_to_dict(item),
            "vendor": vendor_to_dict(vendor, ratings.get(vendor.id, (0.0, 0)))
        })

    return {
        "category_id": category_id,
        "category": category,
        "item_label": item_label(category),
        "page": page,
        "limit": limit,
        "total": total,
        "total_pages": math.ceil(total / limit) if total else 0,
        "items": items
    }


# ==========================================================
# ONE PACKAGE DETAIL  (package detail page -> Add to cart / Book)
# Eg: /services/category/1/items/3
# ==========================================================

@router.get("/category/{category_id}/items/{item_id}", status_code=200, response_model=PackageDetailResponse)
def get_item_detail(category_id: int, item_id: int, db: Session = Depends(get_db)):

    category = get_category_name(category_id, db)
    model = CATEGORY_ITEM_MODELS[category]

    item = db.query(model).filter(model.id == item_id, model.is_available.is_(True)).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    vendor = active_vendors_query(db).filter(User.id == item.vendor_id).first()
    if not vendor:
        raise HTTPException(status_code=404, detail="Item not found")

    # Other packages of the same vendor (max 5)
    more_items = (
        db.query(model)
        .filter(model.vendor_id == vendor.id, model.is_available.is_(True), model.id != item.id)
        .order_by(model.price)
        .limit(5)
        .all()
    )

    return {
        "category_id": category_id,
        "category": category,
        "item": item_to_dict(item),
        "vendor": vendor_to_dict(vendor, get_rating(vendor.id, db)),
        "contact": {
            "phone": vendor.phone,
            "whatsapp_number": vendor.whatsapp_number,
            "email": vendor.email
        },
        "more_items": [item_to_dict(i) for i in more_items]
    }


# ==========================================================
# ALL PACKAGES OF ONE VENDOR
# Eg: /services/vendor/5/items?sort=price_low
# ==========================================================

@router.get("/vendor/{vendor_id}/items", status_code=200, response_model=VendorPackagesResponse)
def get_vendor_items(vendor_id: int, sort: str = "price_low", db: Session = Depends(get_db)):

    vendor = active_vendors_query(db).filter(User.id == vendor_id).first()
    if not vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")

    model = CATEGORY_ITEM_MODELS.get(vendor.service_category)
    items = []
    if model:
        query = db.query(model).filter(model.vendor_id == vendor.id, model.is_available.is_(True))
        items = sort_items(query, model, sort).all()

    return {
        "vendor_id": vendor.id,
        "business_name": vendor.business_name,
        "category_id": get_category_id(vendor.service_category),
        "category": vendor.service_category,
        "item_label": item_label(vendor.service_category),
        "total": len(items),
        "items": [item_to_dict(i) for i in items]
    }