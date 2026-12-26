import re

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.models.category import Category
from app.utils.categories import get_category_id, get_category_name
from app.schemas.vendor import (
    CategoryListResponse,
    VendorRegisterRequest,
    VendorAuthResponse,
    VendorProfileResponse,
    VendorProfileUpdateRequest,
)
from app.routers.auth import normalize_email, check_password, create_access_token
from app.utils.security import get_password_hash

router = APIRouter(prefix="/vendor", tags=["Service Provider"])


# ==========================================================
# HELPERS
# ==========================================================

def clean_text(value):
    if value is None:
        return None
    value = value.strip()
    return value or None


def clean_phone(value: str) -> str:
    return (value or "").replace(" ", "").replace("-", "")


def is_valid_phone(value: str) -> bool:
    return re.fullmatch(r"\+?\d{10,15}", value or "") is not None


def vendor_user_response(user: User):
    # service_category decides which dashboard the app opens
    return {
        "id": user.id,
        "name": user.name,
        "phone": user.phone,
        "email": user.email,
        "account_type": user.account_type,
        "category_id": get_category_id(user.service_category),
        "service_category": user.service_category,
        "business_name": user.business_name,
        "whatsapp_number": user.whatsapp_number,
        "business_address": user.business_address,
        "service_areas": user.service_areas,
        "description": user.description,
        "profile_image": user.profile_image
    }


def check_service_provider(user: User):
    if user.account_type != "service_provider":
        raise HTTPException(status_code=403, detail="Only service providers can access this")


# ==========================================================
# SERVICE CATEGORIES  (Register page -> Service Category dropdown)
# ==========================================================

# Eg: /vendor/categories?search=hall
@router.get("/categories", status_code=200, response_model=CategoryListResponse)
def get_service_categories(search: str | None = None, db: Session = Depends(get_db)):

    query = db.query(Category).filter(Category.is_active.is_(True))

    if search and search.strip():
        query = query.filter(Category.name.ilike(f"%{search.strip()}%"))

    categories = query.order_by(Category.id).all()

    return {
        "total": len(categories),
        "categories": [{"id": c.id, "name": c.name} for c in categories]
    }


# ==========================================================
# SERVICE PROVIDER REGISTER
# (Register page -> Service Provider (Owner) -> "Create Account")
# Saved in the users table. Login is the same /auth/login as customers.
# ==========================================================

@router.post("/register", status_code=201, response_model=VendorAuthResponse)
def register_vendor(request: VendorRegisterRequest, db: Session = Depends(get_db)):

    name = request.name.strip()
    email = normalize_email(str(request.email))
    phone = clean_phone(request.phone)
    business_name = (request.business_name or "").strip()

    if len(name) < 2:
        raise HTTPException(status_code=400, detail="Please enter your name")

    if not is_valid_phone(phone):
        raise HTTPException(status_code=400, detail="Enter a valid phone number")

    check_password(request.password)

    # 404 "Category not found" if the id is wrong
    category = get_category_name(request.category_id, db)

    if len(business_name) < 2:
        raise HTTPException(status_code=400, detail="Please enter your business name")

    whatsapp = clean_text(request.whatsapp_number)
    if whatsapp:
        whatsapp = clean_phone(whatsapp)
        if not is_valid_phone(whatsapp):
            raise HTTPException(status_code=400, detail="Enter a valid WhatsApp number")

    email_exists = db.query(User).filter(func.lower(User.email) == email).first()
    if email_exists:
        raise HTTPException(status_code=409, detail="Email already registered. Please login.")

    phone_exists = db.query(User).filter(User.phone == phone).first()
    if phone_exists:
        raise HTTPException(status_code=409, detail="Phone number already registered")

    user = User(
        name=name,
        phone=phone,
        email=email,
        password=get_password_hash(request.password),
        account_type="service_provider",
        service_category=category,
        business_name=business_name,
        whatsapp_number=whatsapp,
        business_address=clean_text(request.business_address),
        service_areas=clean_text(request.service_areas),
        description=clean_text(request.description)
    )

    try:
        db.add(user)
        db.commit()
        db.refresh(user)
    except Exception as e:
        db.rollback()
        print("Vendor register error:", e)
        raise HTTPException(status_code=500, detail="Unable to create service provider account")

    return {
        "message": "Service provider registered successfully",
        "access_token": create_access_token(user),
        "token_type": "bearer",
        "user": vendor_user_response(user)
    }


# ==========================================================
# MY VENDOR PROFILE  (needs vendor token)
# ==========================================================

@router.get("/profile", tags=["Event Hall"], status_code=200, response_model=VendorProfileResponse)
def get_vendor_profile(current_user: User = Depends(get_current_user)):
    check_service_provider(current_user)

    return {
        "message": "Vendor profile fetched successfully",
        "user": vendor_user_response(current_user)
    }


# ==========================================================
# UPDATE MY VENDOR PROFILE  (only the fields sent are updated)
# ==========================================================

@router.put("/profile", tags=["Event Hall"], status_code=200, response_model=VendorProfileResponse)
def update_vendor_profile(
    request: VendorProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    check_service_provider(current_user)

    data = request.model_dump(exclude_unset=True)

    if "name" in data:
        name = (data["name"] or "").strip()
        if len(name) < 2:
            raise HTTPException(status_code=400, detail="Please enter your name")
        current_user.name = name

    if "phone" in data:
        phone = clean_phone(data["phone"])
        if not is_valid_phone(phone):
            raise HTTPException(status_code=400, detail="Enter a valid phone number")

        phone_exists = db.query(User).filter(User.phone == phone, User.id != current_user.id).first()
        if phone_exists:
            raise HTTPException(status_code=409, detail="Phone number already registered")

        current_user.phone = phone

    if "business_name" in data:
        business_name = (data["business_name"] or "").strip()
        if len(business_name) < 2:
            raise HTTPException(status_code=400, detail="Please enter your business name")
        current_user.business_name = business_name

    if "whatsapp_number" in data:
        whatsapp = clean_text(data["whatsapp_number"])
        if whatsapp:
            whatsapp = clean_phone(whatsapp)
            if not is_valid_phone(whatsapp):
                raise HTTPException(status_code=400, detail="Enter a valid WhatsApp number")
        current_user.whatsapp_number = whatsapp

    for key in ["business_address", "service_areas", "description"]:
        if key in data:
            setattr(current_user, key, clean_text(data[key]))

    db.commit()
    db.refresh(current_user)

    return {
        "message": "Profile updated successfully",
        "user": vendor_user_response(current_user)
    }