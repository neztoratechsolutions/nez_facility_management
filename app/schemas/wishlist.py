from pydantic import BaseModel

from app.schemas.services import VendorCard


# ==========================================================
# WISHLIST SCHEMAS
# ==========================================================

class WishlistListResponse(BaseModel):
    total: int
    vendors: list[VendorCard]


class WishlistActionResponse(BaseModel):
    message: str
    vendor_id: int
    is_wishlisted: bool
    total: int


class WishlistCheckResponse(BaseModel):
    vendor_id: int
    is_wishlisted: bool