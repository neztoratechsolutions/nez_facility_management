from datetime import datetime

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, UniqueConstraint

from app.database import Base


class Cart(Base):
    """Customer cart. One row = one package / product.
    Items are in 22 category tables, so category + item_id together find the item."""

    __tablename__ = "carts"
    __table_args__ = (UniqueConstraint("user_id", "category", "item_id", name="uq_cart_user_item"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)    # customer
    vendor_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)  # service provider

    category = Column(String(100), nullable=False)    # Eg: "Decoration"  -> decoration_items table
    item_id = Column(Integer, nullable=False)          # id in that table

    created_at = Column(DateTime, default=datetime.utcnow)