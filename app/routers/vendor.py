import re

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.models.vendor import VendorProfile
from app.schemas.vendor import (
    SERVICE_CATEGORIES,
    VendorRegisterRequest,
    VendorProfileUpdateRequest,
)
from app.routers.auth import (
    normalize_email,
    check_password,
    create_access_token,
    user_response,
)
from app.utils.security import get_password_hash

router = APIRouter(prefix="/vendor", tags=["Service Provider"])


# ==========================================================
# HELPERS
# ==========================================================

def get_category_name(category: str):
    # Match "event hall", "Event Hall " etc. to "Event Hall"
    for name in SERVICE_CATEGORIES:
        if name.lower() == category.strip().lower():
            return name
    return None


def vendor_response(vendor: VendorProfile):
    return {
        "id": vendor.id,
        "category": vendor.category,
        "business_name": vendor.business_name,
        "address": vendor.address,
        "city": vendor.city,
        "description": vendor.description,
        "details": vendor.details or {},
        "status": vendor.status,
        "created_at": vendor.created_at,
        "updated_at": vendor.updated_at
    }


def get_my_vendor_profile(user: User, db: Session) -> VendorProfile:
    if user.account_type != "service_provider":
        raise HTTPException(status_code=403, detail="Only service providers can access this")

    vendor = db.query(VendorProfile).filter(VendorProfile.user_id == user.id).first()

    if not vendor:
        raise HTTPException(status_code=404, detail="Vendor profile not found")

    return vendor


# ==========================================================
# GET SERVICE CATEGORIES  (category grid)
# ==========================================================

@router.get("/categories", status_code=200)
def get_service_categories():
    return {
        "total": len(SERVICE_CATEGORIES),
        "categories": SERVICE_CATEGORIES
    }


# ==========================================================
# SERVICE PROVIDER REGISTER
# (Select category -> fill category form -> "Submit")
# ==========================================================

@router.post("/register", status_code=201)
def register_vendor(request: VendorRegisterRequest, db: Session = Depends(get_db)):

    category = get_category_name(request.service_category)
    if not category:
        raise HTTPException(status_code=400, detail="Please select a valid service category")

    name = request.name.strip()
    email = normalize_email(str(request.email))
    phone = request.phone.replace(" ", "").replace("-", "")
    business_name = request.business_name.strip()

    if len(name) < 2:
        raise HTTPException(status_code=400, detail="Please enter owner / contact person name")

    if not re.fullmatch(r"\+?\d{10,15}", phone):
        raise HTTPException(status_code=400, detail="Enter a valid phone number")

    if len(business_name) < 2:
        raise HTTPException(status_code=400, detail="Please enter your business name")

    check_password(request.password)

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
        service_category=category
    )

    try:
        db.add(user)
        db.flush()  # gets user.id before saving vendor profile

        vendor = VendorProfile(
            user_id=user.id,
            category=category,
            business_name=business_name,
            address=request.address.strip() if request.address else None,
            city=request.city.strip() if request.city else None,
            description=request.description.strip() if request.description else None,
            details=request.details,
            status="pending"
        )
        db.add(vendor)

        db.commit()
        db.refresh(user)
        db.refresh(vendor)

    except Exception as e:
        db.rollback()
        print("Vendor register error:", e)
        raise HTTPException(status_code=500, detail="Unable to create service provider account")

    return {
        "message": "Service provider registered successfully",
        "access_token": create_access_token(user),
        "token_type": "bearer",
        "user": user_response(user),
        "vendor": vendor_response(vendor)
    }


# ==========================================================
# GET MY VENDOR PROFILE  (needs access token)
# ==========================================================

@router.get("/profile", status_code=200)
def get_vendor_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    vendor = get_my_vendor_profile(current_user, db)

    return {
        "message": "Vendor profile fetched successfully",
        "user": user_response(current_user),
        "vendor": vendor_response(vendor)
    }


# ==========================================================
# UPDATE MY VENDOR PROFILE  (needs access token)
# Only the fields sent are updated
# ==========================================================

@router.put("/profile", status_code=200)
def update_vendor_profile(
    request: VendorProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    vendor = get_my_vendor_profile(current_user, db)

    if request.business_name is not None:
        if len(request.business_name.strip()) < 2:
            raise HTTPException(status_code=400, detail="Please enter your business name")
        vendor.business_name = request.business_name.strip()

    if request.address is not None:
        vendor.address = request.address.strip()

    if request.city is not None:
        vendor.city = request.city.strip()

    if request.description is not None:
        vendor.description = request.description.strip()

    if request.details is not None:
        vendor.details = request.details

    db.commit()
    db.refresh(vendor)

    return {
        "message": "Vendor profile updated successfully",
        "vendor": vendor_response(vendor)
    }