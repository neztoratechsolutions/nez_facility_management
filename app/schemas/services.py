from typing import Any

from pydantic import BaseModel


# ==========================================================
# CUSTOMER SIDE: SERVICES / VENDOR LISTING SCHEMAS
# ==========================================================

# ---------- GET /services/categories ----------

class CategoryItem(BaseModel):
    id: int                    # use in /services/category/{category_id}
    category: str              # Eg: "Event Hall"
    total_vendors: int


class CategoryListResponse(BaseModel):
    total: int
    categories: list[CategoryItem]


# ---------- GET /services/category/{category_id} ----------

class VendorCard(BaseModel):
    id: int                    # vendor id (use in /services/vendor/{id})
    business_name: str | None = None
    owner_name: str
    category_id: int | None = None
    category: str
    service_areas: str | None = None
    business_address: str | None = None
    description: str | None = None
    profile_image: str | None = None
    starting_price: str | None = None  # lowest package price
    cover_image: str | None = None     # first package image
    rating: float = 0.0                # average review rating
    review_count: int = 0


class VendorListResponse(BaseModel):
    category_id: int
    category: str
    page: int
    limit: int
    total: int
    total_pages: int
    vendors: list[VendorCard]


# ---------- GET /services/search ----------

class SearchResponse(BaseModel):
    query: str
    page: int
    limit: int
    total: int
    total_pages: int
    vendors: list[VendorCard]


# ---------- GET /services/vendor/{vendor_id} ----------

class VendorContact(BaseModel):
    owner_name: str
    phone: str
    whatsapp_number: str | None = None
    email: str


class VendorDetailResponse(BaseModel):
    id: int
    category_id: int | None = None
    category: str
    business_name: str | None = None
    business_address: str | None = None
    service_areas: str | None = None
    description: str | None = None
    profile_image: str | None = None
    starting_price: str | None = None  # lowest package price
    rating: float = 0.0
    review_count: int = 0
    contact: VendorContact
    items: list[dict[str, Any]]      # packages / products (category fields included)