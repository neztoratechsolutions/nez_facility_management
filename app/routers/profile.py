import os
import re
import uuid

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.profile import (
    ProfileResponse,
    UpdateProfileRequest,
    ChangePasswordRequest,
    MessageResponse,
)
from app.utils.security import verify_password, get_password_hash

router = APIRouter(prefix="/profile", tags=["Profile"])

MAX_PHOTO_SIZE_MB = 5
ALLOWED_EXTENSIONS = [".jpg", ".jpeg", ".png", ".webp"]

UPLOAD_FOLDER = os.path.join("uploads", "profile_images")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def clean_text(value):
    if value is None:
        return None
    value = value.strip()
    return value or None


def user_response(user: User):
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "phone": user.phone,
        "account_type": user.account_type,
        "service_category": user.service_category,
        "area": user.area,
        "address_line": user.address_line,
        "city": user.city,
        "pincode": user.pincode,
        "profile_image": user.profile_image
    }


def delete_photo_file(user: User):
    if user.profile_image:
        file_path = os.path.join(UPLOAD_FOLDER, os.path.basename(user.profile_image))
        if os.path.exists(file_path):
            os.remove(file_path)


# ==========================================================
# GET MY PROFILE  (needs access token)
# ==========================================================

@router.get("/me", status_code=200, response_model=ProfileResponse)
def get_my_profile(current_user: User = Depends(get_current_user)):
    return {
        "message": "Profile fetched successfully",
        "user": user_response(current_user)
    }


# ==========================================================
# UPDATE MY PROFILE  (Personal Information -> Save)
# Only the fields sent are updated
# ==========================================================

@router.put("/me", status_code=200, response_model=ProfileResponse)
def update_my_profile(
    request: UpdateProfileRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    data = request.model_dump(exclude_unset=True)

    if "name" in data:
        name = (data["name"] or "").strip()
        if len(name) < 2:
            raise HTTPException(status_code=400, detail="Please enter your name")
        current_user.name = name

    if "email" in data:
        if not data["email"]:
            raise HTTPException(status_code=400, detail="Enter a valid email address")

        email = str(data["email"]).strip().lower()
        email_exists = db.query(User).filter(
            func.lower(User.email) == email,
            User.id != current_user.id
        ).first()
        if email_exists:
            raise HTTPException(status_code=409, detail="Email already registered")

        current_user.email = email

    if "phone" in data:
        phone = (data["phone"] or "").replace(" ", "").replace("-", "")
        if not re.fullmatch(r"\+?\d{10,15}", phone):
            raise HTTPException(status_code=400, detail="Enter a valid phone number")

        phone_exists = db.query(User).filter(User.phone == phone, User.id != current_user.id).first()
        if phone_exists:
            raise HTTPException(status_code=409, detail="Phone number already registered")

        current_user.phone = phone

    if "pincode" in data and data["pincode"]:
        if not re.fullmatch(r"\d{6}", data["pincode"].strip()):
            raise HTTPException(status_code=400, detail="Enter a valid 6-digit pincode")

    for key in ["area", "address_line", "city", "pincode"]:
        if key in data:
            setattr(current_user, key, clean_text(data[key]))

    db.commit()
    db.refresh(current_user)

    return {
        "message": "Profile updated successfully",
        "user": user_response(current_user)
    }


# ==========================================================
# UPLOAD / CHANGE PROFILE PHOTO  (Camera / Gallery)
# ==========================================================

@router.post("/photo", status_code=200, response_model=ProfileResponse)
async def upload_profile_photo(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    extension = os.path.splitext(file.filename or "")[1].lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Only JPG, JPEG, PNG and WEBP images are allowed")

    content = await file.read()

    if len(content) == 0:
        raise HTTPException(status_code=400, detail="Image is empty")

    if len(content) > MAX_PHOTO_SIZE_MB * 1024 * 1024:
        raise HTTPException(status_code=400, detail=f"Image is too large. Maximum {MAX_PHOTO_SIZE_MB} MB")

    file_name = f"{current_user.id}_{uuid.uuid4().hex}{extension}"
    with open(os.path.join(UPLOAD_FOLDER, file_name), "wb") as f:
        f.write(content)

    # Remove the old photo file
    delete_photo_file(current_user)

    current_user.profile_image = f"/uploads/profile_images/{file_name}"
    db.commit()
    db.refresh(current_user)

    return {
        "message": "Profile photo updated successfully",
        "user": user_response(current_user)
    }


# ==========================================================
# REMOVE PROFILE PHOTO
# ==========================================================

@router.delete("/photo", status_code=200, response_model=ProfileResponse)
def delete_profile_photo(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not current_user.profile_image:
        raise HTTPException(status_code=404, detail="No profile photo to remove")

    delete_photo_file(current_user)
    current_user.profile_image = None
    db.commit()
    db.refresh(current_user)

    return {
        "message": "Profile photo removed successfully",
        "user": user_response(current_user)
    }


# ==========================================================
# CHANGE PASSWORD  (needs access token)
# ==========================================================

@router.put("/change-password", status_code=200, response_model=MessageResponse)
def change_password(
    request: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not verify_password(request.old_password, current_user.password):
        raise HTTPException(status_code=400, detail="Old password is incorrect")

    if request.old_password == request.new_password:
        raise HTTPException(status_code=400, detail="New password must be different from old password")

    if len(request.new_password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters")

    if not re.search(r"[A-Za-z]", request.new_password) or not re.search(r"\d", request.new_password):
        raise HTTPException(status_code=400, detail="Use at least one letter and one number")

    current_user.password = get_password_hash(request.new_password)
    db.commit()

    return {"message": "Password changed successfully"}