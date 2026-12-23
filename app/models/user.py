from datetime import datetime

from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)          # Customer name / Owner name
    phone = Column(String(20), unique=True, nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password = Column(String(255), nullable=False)

    # customer / service_provider
    account_type = Column(String(50), default="customer")
    service_category = Column(String(100), nullable=True)

    # Service provider common details (same in all 22 forms)
    business_name = Column(String(200), nullable=True)
    whatsapp_number = Column(String(20), nullable=True)
    business_address = Column(Text, nullable=True)
    service_areas = Column(Text, nullable=True)
    description = Column(Text, nullable=True)

    # Customer address & photo (Profile page)
    area = Column(String(150), nullable=True)
    address_line = Column(Text, nullable=True)
    city = Column(String(100), nullable=True)
    pincode = Column(String(10), nullable=True)
    profile_image = Column(String(500), nullable=True)   # Eg: /uploads/profile_images/abc.jpg

    is_active = Column(Boolean, default=True)

    # forgot password OTP
    reset_otp = Column(String(255), nullable=True)
    reset_otp_expiry = Column(DateTime, nullable=True)
    reset_otp_attempts = Column(Integer, default=0)

    created_at = Column(DateTime, default=datetime.utcnow)