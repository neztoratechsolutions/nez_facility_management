from datetime import datetime

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey

from app.database import Base


class VendorImage(Base):
    __tablename__ = "vendor_images"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)

    file_name = Column(String(255), nullable=False)    # saved file name in uploads folder
    image_url = Column(String(500), nullable=False)    # Eg: /uploads/vendor_images/abc.jpg

    created_at = Column(DateTime, default=datetime.utcnow)