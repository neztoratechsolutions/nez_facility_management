import os
import re
import smtplib
import secrets
import hashlib

from datetime import datetime, timedelta, timezone
from email.message import EmailMessage

from dotenv import load_dotenv
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from sqlalchemy import func
from jose import jwt

from app.database import get_db
from app.models.user import User
from app.models.token_blacklist import TokenBlacklist
from app.dependencies import get_current_user, security
from app.utils.categories import get_category_id
from app.utils.security import verify_password, get_password_hash

load_dotenv()

router = APIRouter(prefix="/auth", tags=["Authentication"])

SMTP_EMAIL = os.getenv("SMTP_EMAIL")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "change-this-secret-key")

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7
OTP_EXPIRY_MINUTES = 10
MAX_OTP_ATTEMPTS = 5
OTP_RESEND_SECONDS = 60


# ==========================================================
# SCHEMAS  (same fields as the Flutter screens)
# ==========================================================

# Register page: Account Type, Your Name, Phone Number, Email, Password
class RegisterRequest(BaseModel):
    name: str
    phone: str
    email: EmailStr
    password: str
    account_type: str = "Customer"


# Login page: Email Address, Password
class LoginRequest(BaseModel):
    email: EmailStr
    password: str


# Forgot Password page: Email
class ForgotPasswordRequest(BaseModel):
    email: EmailStr


# OTP screen: Email + 6 digit OTP
class VerifyOtpRequest(BaseModel):
    email: EmailStr
    otp: str


# New Password screen: Email + OTP + New Password
class ResetPasswordRequest(BaseModel):
    email: EmailStr
    otp: str
    new_password: str


# ==========================================================
# HELPERS
# ==========================================================

def normalize_email(email: str) -> str:
    return email.strip().lower()


def hash_value(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def check_password(password: str):
    # Same rule as Flutter validators.dart
    if len(password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters")

    if not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
        raise HTTPException(status_code=400, detail="Use at least one letter and one number")


def create_access_token(user: User) -> str:
    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(user.id),
        "email": user.email,
        "account_type": user.account_type,
        "iat": now,
        "jti": secrets.token_hex(8),     # unique id, every login gets a new token
        "exp": now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    }

    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def user_response(user: User):
    return {
        "id": user.id,
        "name": user.name,
        "phone": user.phone,
        "email": user.email,
        "account_type": user.account_type,          # "customer" / "service_provider"
        "category_id": get_category_id(user.service_category),  # vendor: app opens this dashboard
        "service_category": user.service_category,
        "business_name": user.business_name,
        "whatsapp_number": user.whatsapp_number,
        "business_address": user.business_address,
        "service_areas": user.service_areas,
        "description": user.description,
        "profile_image": user.profile_image
    }


def send_otp_email(email: str, name: str, otp: str):

    if not SMTP_EMAIL or not SMTP_PASSWORD:
        raise HTTPException(status_code=500, detail="Email SMTP configuration is missing")

    message = EmailMessage()
    message["Subject"] = "EventNezt - Password Reset OTP"
    message["From"] = SMTP_EMAIL
    message["To"] = email

    message.set_content(
        f"Hello {name},\n\n"
        f"Your EventNezt password reset OTP is: {otp}\n\n"
        f"This OTP expires in {OTP_EXPIRY_MINUTES} minutes.\n"
        f"Do not share this OTP with anyone.\n\n"
        f"If you did not request this, please ignore this email."
    )

    try:
        with smtplib.SMTP("smtp.gmail.com", 587, timeout=15) as server:
            server.starttls()
            server.login(SMTP_EMAIL, SMTP_PASSWORD)
            server.send_message(message)

    except Exception as e:
        print("Email send error:", e)
        raise HTTPException(status_code=502, detail="Unable to send OTP email. Please try again.")


def check_otp(user: User, otp: str, db: Session):
    """Checks the OTP. Raises an error if it is wrong / expired / too many attempts."""

    if not user or not user.reset_otp:
        raise HTTPException(status_code=400, detail="Invalid OTP. Please request a new OTP.")

    if datetime.utcnow() > user.reset_otp_expiry:
        user.reset_otp = None
        user.reset_otp_expiry = None
        db.commit()
        raise HTTPException(status_code=400, detail="OTP expired. Please request a new OTP.")

    if (user.reset_otp_attempts or 0) >= MAX_OTP_ATTEMPTS:
        user.reset_otp = None
        user.reset_otp_expiry = None
        db.commit()
        raise HTTPException(status_code=429, detail="Too many wrong attempts. Please request a new OTP.")

    if not secrets.compare_digest(hash_value(otp.strip()), user.reset_otp):
        user.reset_otp_attempts = (user.reset_otp_attempts or 0) + 1
        db.commit()
        raise HTTPException(status_code=400, detail="Invalid OTP")


# ==========================================================
# REGISTER  (Register page -> "Create Account")
# ==========================================================

@router.post("/register", status_code=201)
def register_user(request: RegisterRequest, db: Session = Depends(get_db)):

    # Dropdown values in the app: "Customer", "Service Provider (Owner)"
    account_type = request.account_type.strip().lower()

    if account_type.startswith("service provider"):
        raise HTTPException(
            status_code=400,
            detail="Service providers please register using /vendor/register"
        )

    if account_type != "customer":
        raise HTTPException(status_code=400, detail="Please select a valid account type")

    name = request.name.strip()
    email = normalize_email(str(request.email))
    phone = request.phone.replace(" ", "").replace("-", "")

    if len(name) < 2:
        raise HTTPException(status_code=400, detail="Please enter your name")

    if not re.fullmatch(r"\+?\d{10,15}", phone):
        raise HTTPException(status_code=400, detail="Enter a valid phone number")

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
        account_type="customer"
    )

    try:
        db.add(user)
        db.commit()
        db.refresh(user)
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Unable to create account")

    return {
        "message": "Registration successful",
        "access_token": create_access_token(user),
        "token_type": "bearer",
        "user": user_response(user)
    }


# ==========================================================
# LOGIN  (Login page -> "LOGIN")
# ==========================================================

@router.post("/login", status_code=200)
def login_user(request: LoginRequest, db: Session = Depends(get_db)):

    email = normalize_email(str(request.email))

    if not request.password:
        raise HTTPException(status_code=400, detail="Please enter your password")

    user = db.query(User).filter(func.lower(User.email) == email).first()

    if not user or not verify_password(request.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    if not user.is_active:
        raise HTTPException(status_code=403, detail="Your account is disabled")

    return {
        "message": "Login successful",
        "access_token": create_access_token(user),
        "token_type": "bearer",
        "user": user_response(user)
    }


# ==========================================================
# LOGOUT  (customer and service provider, same API)
# The token is saved in token_blacklist, so it cannot be used again.
# App should also delete the saved token.
# ==========================================================

@router.post("/logout", status_code=200)
def logout_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    token = credentials.credentials

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        expires_at = datetime.utcfromtimestamp(payload["exp"])
    except Exception:
        expires_at = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    # Remove old expired tokens (keeps the table small)
    db.query(TokenBlacklist).filter(TokenBlacklist.expires_at < datetime.utcnow()).delete()

    db.add(TokenBlacklist(token=token, user_id=current_user.id, expires_at=expires_at))
    db.commit()

    return {"message": "Logged out successfully"}


# ==========================================================
# FORGOT PASSWORD - SEND OTP  (Forgot Password page -> "Send OTP")
# ==========================================================

@router.post("/forgot-password", status_code=200)
def forgot_password(request: ForgotPasswordRequest, db: Session = Depends(get_db)):

    email = normalize_email(str(request.email))

    user = db.query(User).filter(func.lower(User.email) == email).first()

    if user:
        # Do not allow sending OTP again and again within 60 seconds
        if user.reset_otp and user.reset_otp_expiry:
            sent_at = user.reset_otp_expiry - timedelta(minutes=OTP_EXPIRY_MINUTES)
            seconds_passed = (datetime.utcnow() - sent_at).total_seconds()

            if seconds_passed < OTP_RESEND_SECONDS:
                wait = int(OTP_RESEND_SECONDS - seconds_passed) + 1
                raise HTTPException(
                    status_code=429,
                    detail=f"Please wait {wait} seconds before requesting a new OTP"
                )

        otp = f"{secrets.randbelow(1000000):06d}"

        send_otp_email(user.email, user.name, otp)

        # Save only the hash of the OTP
        user.reset_otp = hash_value(otp)
        user.reset_otp_expiry = datetime.utcnow() + timedelta(minutes=OTP_EXPIRY_MINUTES)
        user.reset_otp_attempts = 0
        db.commit()

    # Same message for all emails, so no one can check which emails are registered
    return {
        "message": "If this email is registered, an OTP has been sent.",
        "expires_in_minutes": OTP_EXPIRY_MINUTES
    }


# ==========================================================
# VERIFY OTP  (OTP screen -> "Verify")
# ==========================================================

@router.post("/verify-otp", status_code=200)
def verify_otp(request: VerifyOtpRequest, db: Session = Depends(get_db)):

    email = normalize_email(str(request.email))

    user = db.query(User).filter(func.lower(User.email) == email).first()

    check_otp(user, request.otp, db)

    return {
        "message": "OTP verified successfully",
        "email": user.email
    }


# ==========================================================
# RESET PASSWORD  (New Password screen -> "Reset Password")
# ==========================================================

@router.post("/reset-password", status_code=200)
def reset_password(request: ResetPasswordRequest, db: Session = Depends(get_db)):

    email = normalize_email(str(request.email))

    user = db.query(User).filter(func.lower(User.email) == email).first()

    check_otp(user, request.otp, db)

    check_password(request.new_password)

    user.password = get_password_hash(request.new_password)
    user.reset_otp = None
    user.reset_otp_expiry = None
    user.reset_otp_attempts = 0
    db.commit()

    return {
        "message": "Password reset successful. Please login."
    }