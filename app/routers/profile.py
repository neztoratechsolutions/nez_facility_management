import re

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.utils.security import verify_password, get_password_hash

router = APIRouter(prefix="/profile", tags=["Profile"])


class UpdateProfileRequest(BaseModel):
    name: str
    phone: str


class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str


def user_response(user: User):
    return {
        "id": user.id,
        "name": user.name,
        "phone": user.phone,
        "email": user.email,
        "account_type": user.account_type,
        "service_category": user.service_category
    }


# ==========================================================
# GET MY PROFILE  (needs access token)
# Header:  Authorization: Bearer <access_token>
# ==========================================================

@router.get("/me", status_code=200)
def get_my_profile(current_user: User = Depends(get_current_user)):
    return {
        "message": "Profile fetched successfully",
        "user": user_response(current_user)
    }


# ==========================================================
# UPDATE MY PROFILE  (needs access token)
# ==========================================================

@router.put("/me", status_code=200)
def update_my_profile(
    request: UpdateProfileRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    name = request.name.strip()
    phone = request.phone.replace(" ", "").replace("-", "")

    if len(name) < 2:
        raise HTTPException(status_code=400, detail="Please enter your name")

    if not re.fullmatch(r"\+?\d{10,15}", phone):
        raise HTTPException(status_code=400, detail="Enter a valid phone number")

    phone_exists = db.query(User).filter(User.phone == phone, User.id != current_user.id).first()
    if phone_exists:
        raise HTTPException(status_code=409, detail="Phone number already registered")

    current_user.name = name
    current_user.phone = phone
    db.commit()
    db.refresh(current_user)

    return {
        "message": "Profile updated successfully",
        "user": user_response(current_user)
    }


# ==========================================================
# CHANGE PASSWORD  (needs access token)
# ==========================================================

@router.put("/change-password", status_code=200)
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