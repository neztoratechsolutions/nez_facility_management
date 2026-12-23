import math

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, or_

from app.database import get_db
from app.models.user import User
from app.models.vendor_items import CATEGORY_ITEM_MODELS
from app.schemas.services import (
    CATEGORY_SLUGS,
    CategoryListResponse,
    VendorListResponse,
    VendorDetailResponse,
    SearchResponse,
)

router = APIRouter(prefix="/services", tags=["Services (Customer)"])


# ==========================================================
# HELPERS
# ==========================================================

def get_category_from_slug(slug: str) -> str:
    value = slug.strip().lower()

    # 1. slug: "card-printing"
    category = CATEGORY_SLUGS.get(value)
    if category:
        return category

    # 2. category name: "Card Printing", "card printing"
    for name in CATEGORY_SLUGS.values():
        if name.lower() == value:
            return name

    raise HTTPException(status_code=404, detail="Category not found")


def format_price(value: float) -> str:
    # 45000.0 -> "45000", 99.5 -> "99.5"
    return str(int(value)) if float(value).is_integer() else str(value)


def get_min_item_prices(vendors: list, db: Session) -> dict:
    """Lowest available package / product price of each vendor (one query per category)."""
    result = {}
    categories = {vendor.service_category for vendor in vendors}
    for category in categories:
        model = CATEGORY_ITEM_MODELS.get(category)
        ids = [vendor.id for vendor in vendors if vendor.service_category == category]
        if not model or not ids:
            continue
        rows = (
            db.query(model.vendor_id, func.min(model.price))
            .filter(model.vendor_id.in_(ids), model.is_available.is_(True))
            .group_by(model.vendor_id)
            .all()
        )
        for vendor_id, price in rows:
            result[vendor_id] = price
    return result


def get_cover_images(vendors: list, db: Session) -> dict:
    """First package image of each vendor (shown on the vendor card)."""
    result = {}
    for category in {vendor.service_category for vendor in vendors}:
        model = CATEGORY_ITEM_MODELS.get(category)
        ids = [vendor.id for vendor in vendors if vendor.service_category == category]
        if not model or not ids:
            continue
        rows = (
            db.query(model.vendor_id, model.image_url)
            .filter(model.vendor_id.in_(ids), model.is_available.is_(True), model.image_url.isnot(None))
            .order_by(model.id)
            .all()
        )
        for vendor_id, image_url in rows:
            if image_url and vendor_id not in result:
                result[vendor_id] = image_url
    return result


def item_to_dict(item):
    return {
        column.name: getattr(item, column.name)
        for column in item.__table__.columns
        if column.name not in ["vendor_id", "created_at", "updated_at"]
    }


def active_vendors_query(db: Session):
    return db.query(User).filter(
        User.account_type == "service_provider",
        User.is_active.is_(True)
    )


def build_vendor_cards(vendors: list, db: Session) -> list:
    """Vendor card data (business name, area, starting price, cover image).
    Used by category list, search, wishlist and cart."""

    vendor_ids = [vendor.id for vendor in vendors]
    if not vendor_ids:
        return []

    # Lowest package price + first package image of each vendor
    min_prices = get_min_item_prices(vendors, db)
    cover_images = get_cover_images(vendors, db)

    cards = []
    for vendor in vendors:
        # Starting price = lowest available package price
        starting_price = format_price(min_prices[vendor.id]) if vendor.id in min_prices else None

        cards.append({
            "id": vendor.id,
            "business_name": vendor.business_name,
            "owner_name": vendor.name,
            "category": vendor.service_category,
            "service_areas": vendor.service_areas,
            "business_address": vendor.business_address,
            "description": vendor.description,
            "profile_image": vendor.profile_image,
            "starting_price": starting_price,
            "cover_image": cover_images.get(vendor.id, vendor.profile_image)
        })

    return cards


# ==========================================================
# GET ALL CATEGORIES WITH VENDOR COUNT  (Home page categories)
# ==========================================================

@router.get("/categories", status_code=200, response_model=CategoryListResponse)
def get_categories(db: Session = Depends(get_db)):

    counts = dict(
        active_vendors_query(db)
        .with_entities(User.service_category, func.count(User.id))
        .group_by(User.service_category)
        .all()
    )

    categories = [
        {
            "category": category,
            "slug": slug,
            "total_vendors": counts.get(category, 0)
        }
        for slug, category in CATEGORY_SLUGS.items()
    ]

    return {
        "total": len(categories),
        "categories": categories
    }


# ==========================================================
# SEARCH ALL CATEGORIES  (Search page)
# Eg: /services/search?q=hall&city=nagercoil
# ==========================================================

@router.get("/search", status_code=200, response_model=SearchResponse)
def search_vendors(
    q: str = Query(..., min_length=1),
    city: str | None = None,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=50),
    db: Session = Depends(get_db)
):
    text = f"%{q.strip()}%"

    query = active_vendors_query(db).filter(
        or_(
            User.business_name.ilike(text),
            User.name.ilike(text),
            User.service_category.ilike(text),
            User.description.ilike(text),
            User.service_areas.ilike(text)
        )
    )

    if city and city.strip():
        city_text = f"%{city.strip()}%"
        query = query.filter(
            or_(
                User.service_areas.ilike(city_text),
                User.business_address.ilike(city_text)
            )
        )

    total = query.count()

    vendors = (
        query
        .order_by(User.id.desc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )

    return {
        "query": q.strip(),
        "page": page,
        "limit": limit,
        "total": total,
        "total_pages": math.ceil(total / limit) if total else 0,
        "vendors": build_vendor_cards(vendors, db)
    }


# ==========================================================
# GET VENDORS OF ONE CATEGORY  (Category "All" page)
# Eg: /services/event-hall?search=royal&city=chennai&page=1&limit=20
# ==========================================================

@router.get("/{slug}", status_code=200, response_model=VendorListResponse)
def get_vendors_by_category(
    slug: str,
    search: str | None = None,
    city: str | None = None,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=50),
    db: Session = Depends(get_db)
):
    category = get_category_from_slug(slug)

    query = active_vendors_query(db).filter(User.service_category == category)

    if search and search.strip():
        text = f"%{search.strip()}%"
        query = query.filter(
            or_(
                User.business_name.ilike(text),
                User.name.ilike(text),
                User.description.ilike(text),
                User.service_areas.ilike(text)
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

    total = query.count()

    vendors = (
        query
        .order_by(User.id.desc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )

    result = build_vendor_cards(vendors, db)

    return {
        "category": category,
        "page": page,
        "limit": limit,
        "total": total,
        "total_pages": math.ceil(total / limit) if total else 0,
        "vendors": result
    }


# ==========================================================
# GET ONE VENDOR FULL DETAILS  (Vendor detail page)
# ==========================================================

@router.get("/vendor/{vendor_id}", status_code=200, response_model=VendorDetailResponse)
def get_vendor_details(vendor_id: int, db: Session = Depends(get_db)):

    vendor = active_vendors_query(db).filter(User.id == vendor_id).first()

    if not vendor:
        raise HTTPException(status_code=404, detail="Vendor not found")

    # Packages / products customers can add to cart (available only)
    items = []
    item_model = CATEGORY_ITEM_MODELS.get(vendor.service_category)
    if item_model:
        items = (
            db.query(item_model)
            .filter(item_model.vendor_id == vendor.id, item_model.is_available.is_(True))
            .order_by(item_model.price)
            .all()
        )

    starting_price = format_price(items[0].price) if items else None

    return {
        "id": vendor.id,
        "category": vendor.service_category,
        "business_name": vendor.business_name,
        "business_address": vendor.business_address,
        "service_areas": vendor.service_areas,
        "description": vendor.description,
        "profile_image": vendor.profile_image,
        "starting_price": starting_price,
        "contact": {
            "owner_name": vendor.name,
            "phone": vendor.phone,
            "whatsapp_number": vendor.whatsapp_number,
            "email": vendor.email
        },
        "items": [item_to_dict(item) for item in items]
    }