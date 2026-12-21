import math

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, or_

from app.database import get_db
from app.models.user import User
from app.models.vendor_image import VendorImage
from app.models.vendor_details import CATEGORY_MODELS
from app.schemas.services import (
    CATEGORY_SLUGS,
    CategoryListResponse,
    VendorListResponse,
    VendorDetailResponse,
)

router = APIRouter(prefix="/services", tags=["Services (Customer)"])


# Which form field to show as "starting price" in the vendor card.
# First field that has a value is used.
PRICE_FIELDS = {
    "Event Hall": ["packages"],
    "Decoration": ["mandapam_package_price", "flower_price", "plate_price"],
    "Wedding Dress": ["selling_price", "rental_price"],
    "Photography": ["package_price"],
    "Tourism": ["package_price", "honeymoon_price_per_couple", "domestic_price"],
    "DJ & Music": ["package_price"],
    "Priest": ["service_price"],
    "Bridal Makeup": ["package_price"],
    "Catering": ["charges_per_plate"],
    "Mehendi": ["packages"],
    "Accommodation": ["rooms"],
    "Chef": ["price_per_person", "pricing_per_person_range"],
    "Rental Jewells": ["rental_price"],
    "Transports": ["package_price"],
    "Service Provider": ["starting_price"],
    "Card Printing": ["pricing"],
    "Event Management": ["pricing_details"],
    "Boutiuqe": ["starting_price"],
    "Hotels & Rooms": ["price_per_night"],
    "Wholesale": ["selling_price", "wholesale_pricing"],
    "Return Gift": ["products"],
    "Food": ["veg_package_price", "nonveg_package_price", "snacks_price"],
}

HIDDEN_DETAIL_FIELDS = ["id", "user_id", "created_at", "updated_at"]


# ==========================================================
# HELPERS
# ==========================================================

def get_category_from_slug(slug: str) -> str:
    category = CATEGORY_SLUGS.get(slug.strip().lower())
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return category


def get_starting_price(category: str, details_row):
    if not details_row:
        return None

    for field in PRICE_FIELDS.get(category, []):
        value = getattr(details_row, field, None)

        # JSON list like packages / rooms / products -> take the first price
        if isinstance(value, list):
            for item in value:
                if isinstance(item, dict):
                    price = item.get("price") or item.get("price_per_piece")
                    if price:
                        return str(price)
            continue

        if value:
            return str(value)

    return None


def details_to_dict(row):
    if not row:
        return None
    return {
        column.name: getattr(row, column.name)
        for column in row.__table__.columns
        if column.name not in HIDDEN_DETAIL_FIELDS
    }


def active_vendors_query(db: Session):
    return db.query(User).filter(
        User.account_type == "service_provider",
        User.is_active.is_(True)
    )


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

    vendor_ids = [vendor.id for vendor in vendors]

    # Category form details of these vendors (one query)
    model = CATEGORY_MODELS.get(category)
    details_map = {}
    if model and vendor_ids:
        rows = db.query(model).filter(model.user_id.in_(vendor_ids)).all()
        details_map = {row.user_id: row for row in rows}

    # Images of these vendors (one query)
    images_map = {}
    if vendor_ids:
        images = (
            db.query(VendorImage)
            .filter(VendorImage.user_id.in_(vendor_ids))
            .order_by(VendorImage.id)
            .all()
        )
        for image in images:
            images_map.setdefault(image.user_id, []).append(image)

    result = []
    for vendor in vendors:
        vendor_images = images_map.get(vendor.id, [])

        result.append({
            "id": vendor.id,
            "business_name": vendor.business_name,
            "owner_name": vendor.name,
            "category": vendor.service_category,
            "service_areas": vendor.service_areas,
            "business_address": vendor.business_address,
            "description": vendor.description,
            "starting_price": get_starting_price(category, details_map.get(vendor.id)),
            "cover_image": vendor_images[0].image_url if vendor_images else None,
            "total_images": len(vendor_images)
        })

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

    model = CATEGORY_MODELS.get(vendor.service_category)
    details_row = None
    if model:
        details_row = db.query(model).filter(model.user_id == vendor.id).first()

    images = (
        db.query(VendorImage)
        .filter(VendorImage.user_id == vendor.id)
        .order_by(VendorImage.id)
        .all()
    )

    return {
        "id": vendor.id,
        "category": vendor.service_category,
        "business_name": vendor.business_name,
        "business_address": vendor.business_address,
        "service_areas": vendor.service_areas,
        "description": vendor.description,
        "starting_price": get_starting_price(vendor.service_category, details_row),
        "contact": {
            "owner_name": vendor.name,
            "phone": vendor.phone,
            "whatsapp_number": vendor.whatsapp_number,
            "email": vendor.email
        },
        "details": details_to_dict(details_row),
        "images": [{"id": image.id, "image_url": image.image_url} for image in images]
    }