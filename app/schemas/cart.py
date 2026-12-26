from typing import Any

from pydantic import BaseModel


# ==========================================================
# CART SCHEMAS  (one cart row = one package / product)
# ==========================================================

class CartVendor(BaseModel):
    id: int
    business_name: str | None = None
    category: str
    service_areas: str | None = None


class CartItem(BaseModel):
    cart_id: int                       # use in DELETE /cart/{cart_id}
    category_id: int | None = None
    category: str
    item_id: int
    title: str
    price: float
    price_unit: str | None = None
    image_url: str | None = None
    is_available: bool
    item: dict[str, Any]               # full item (category fields included)
    vendor: CartVendor


class CartListResponse(BaseModel):
    total_items: int
    estimated_total: float             # sum of available item prices
    items: list[CartItem]


class CartActionResponse(BaseModel):
    message: str
    cart_id: int | None = None
    total_items: int