from datetime import datetime

from sqlalchemy import Column, Integer, String, Date, DateTime, ForeignKey, UniqueConstraint

from app.database import Base


class VendorBlockedDate(Base):
    """Dates the vendor is not available (Availability page)."""

    __tablename__ = "vendor_blocked_dates"
    __table_args__ = (UniqueConstraint("vendor_id", "blocked_date", "slot", name="uq_vendor_blocked_slot"),)

    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)

    blocked_date = Column(Date, nullable=False, index=True)
    slot = Column(String(20), default="Full Day")      # Full Day / Morning / Evening
    reason = Column(String(255), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)