from datetime import datetime

from sqlalchemy import (
    Column, Integer, String,
    ForeignKey, DateTime, Numeric
)

from app.database import Base


class ProviderSubscription(Base):
    __tablename__ = "provider_subscriptions"

    id = Column(Integer, primary_key=True, index=True)

    provider_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    plan_id = Column(
        Integer,
        ForeignKey("subscription_plans.id"),
        nullable=False
    )

    amount = Column(Numeric(10, 2), nullable=False)

    payment_status = Column(
        String(30),
        default="pending"
    )

    subscription_status = Column(
        String(30),
        default="pending"
    )

    payment_reference = Column(
        String(255),
        nullable=True
    )

    start_date = Column(DateTime, nullable=True)

    expiry_date = Column(DateTime, nullable=True)

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )