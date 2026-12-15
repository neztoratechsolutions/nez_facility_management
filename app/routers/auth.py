import os
import re
import smtplib
import secrets
import hashlib

from datetime import datetime, timedelta, timezone
from email.message import EmailMessage

from dotenv import load_dotenv
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from sqlalchemy import func
from jose import jwt

from app.database import get_db
from app.models.user import User
from app.utils.security import verify_password, get_password_hash

load_dotenv()

router = APIRouter(prefix="/auth", tags=["Authentication"])

SMTP_EMAIL = os.getenv("SMTP_EMAIL")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "change-this-secret-key")
# The page/screen that the email link opens. The Flutter team gives this URL (deep link).
RESET_PASSWORD_URL = os.getenv("RESET_PASSWORD_URL", "eventnezt://reset-password")

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7
RESET_LINK_EXPIRY_MINUTES = 30


# ==========================================================
# SCHEMAS 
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


# Reset Password screen in the app (opens from the email link)
class ResetPasswordRequest(BaseModel):
    token: str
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
        "exp": now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    }

    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def user_response(user: User):
    return {
        "id": user.id,
        "name": user.name,
        "phone": user.phone,
        "email": user.email,
        "account_type": user.account_type,
        "service_category": user.service_category
    }


def send_reset_link_email(email: str, name: str, link: str):

    if not SMTP_EMAIL or not SMTP_PASSWORD:
        raise HTTPException(status_code=500, detail="Email SMTP configuration is missing")

    message = EmailMessage()
    message["Subject"] = "EventNezt - Reset Your Password"
    message["From"] = SMTP_EMAIL
    message["To"] = email

    message.set_content(
        f"Hello {name},\n\n"
        f"Click the link below to reset your EventNezt password:\n\n"
        f"{link}\n\n"
        f"This link expires in {RESET_LINK_EXPIRY_MINUTES} minutes.\n\n"
        f"If you did not request this, please ignore this email."
    )

    try:
        with smtplib.SMTP("smtp.gmail.com", 587, timeout=15) as server:
            server.starttls()
            server.login(SMTP_EMAIL, SMTP_PASSWORD)
            server.send_message(message)

    except Exception as e:
        print("Email send error:", e)
        raise HTTPException(status_code=502, detail="Unable to send email. Please try again.")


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
# FORGOT PASSWORD  (Forgot Password page -> "Send Reset Link")
# ==========================================================

@router.post("/forgot-password", status_code=200)
def forgot_password(request: ForgotPasswordRequest, db: Session = Depends(get_db)):

    email = normalize_email(str(request.email))

    user = db.query(User).filter(func.lower(User.email) == email).first()

    if user:
        token = secrets.token_urlsafe(32)
        link = f"{RESET_PASSWORD_URL}?token={token}"

        send_reset_link_email(user.email, user.name, link)

        # Save only the hash of the token
        user.reset_token = hash_value(token)
        user.reset_token_expiry = datetime.utcnow() + timedelta(minutes=RESET_LINK_EXPIRY_MINUTES)
        db.commit()

    # Same message for all emails, so no one can check which emails are registered
    return {
        "message": "If this email is registered, a password reset link has been sent."
    }


# ==========================================================
# VERIFY RESET TOKEN  (app calls this when the reset link opens)
# ==========================================================

@router.get("/verify-reset-token", status_code=200)
def verify_reset_token(token: str, db: Session = Depends(get_db)):

    user = db.query(User).filter(User.reset_token == hash_value(token)).first()

    if not user or datetime.utcnow() > user.reset_token_expiry:
        raise HTTPException(
            status_code=400,
            detail="This reset link is invalid or expired. Please request a new one."
        )

    return {
        "message": "Reset link is valid",
        "email": user.email
    }


# ==========================================================
# RESET PASSWORD  (app Reset Password screen -> "Reset Password")
# ==========================================================

@router.post("/reset-password", status_code=200)
def reset_password(request: ResetPasswordRequest, db: Session = Depends(get_db)):

    user = db.query(User).filter(User.reset_token == hash_value(request.token)).first()

    if not user or datetime.utcnow() > user.reset_token_expiry:
        raise HTTPException(
            status_code=400,
            detail="This reset link is invalid or expired. Please request a new one."
        )

    check_password(request.new_password)

    user.password = get_password_hash(request.new_password)
    user.reset_token = None
    user.reset_token_expiry = None
    db.commit()

    return {
        "message": "Password reset successful. Please login."
    }