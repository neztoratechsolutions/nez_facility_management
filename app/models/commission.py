from datetime import datetime

from sqlalchemy import (
    Column,
    Integer,
    String,
    Numeric,
    Boolean,
    DateTime,
    ForeignKey,
)
from app.database import Base


class CategoryCommission(Base):
    __tablename__ = "category_commissions"

    id = Column(Integer, primary_key=True, index=True)

    category_id = Column(
        Integer,
        ForeignKey("categories.id"),
        unique=True,
        nullable=False
    )

    rate = Column(Numeric(10, 2), default=0, nullable=False)

    percentage = Column(Numeric(5, 2), default=0, nullable=False)

    commission_type = Column(
        String(20),
        default="percentage",
        nullable=False
    )

    is_active = Column(Boolean, default=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )