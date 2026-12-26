from typing import Any

from pydantic import BaseModel


# ==========================================================
# CUSTOMER SIDE: PACKAGES / ITEMS SCHEMAS
# ==========================================================

class PackageVendor(BaseModel):
    id: int                            # vendor id (use in /services/vendor/{id})
    business_name: str | None = None
    owner_name: str
    service_areas: str | None = None
    business_address: str | None = None
    profile_image: str | None = None
    rating: float = 0.0
    review_count: int = 0


# One package card
# item = all columns of that category table
# Eg event hall: title, price, guest_capacity, seating_capacity, parking ...
class PackageCard(BaseModel):
    category_id: int
    category: str
    item: dict[str, Any]
    vendor: PackageVendor


# ---------- GET /services/category/{category_id}/items ----------

class PackageListResponse(BaseModel):
    category_id: int
    category: str
    item_label: str                    # Eg: "Event Halls", "Decoration Packages"
    page: int
    limit: int
    total: int
    total_pages: int
    items: list[PackageCard]


# ---------- GET /services/category/{category_id}/items/{item_id} ----------

class PackageContact(BaseModel):
    phone: str
    whatsapp_number: str | None = None
    email: str


class PackageDetailResponse(BaseModel):
    category_id: int
    category: str
    item: dict[str, Any]
    vendor: PackageVendor
    contact: PackageContact
    more_items: list[dict[str, Any]]   # other packages of the same vendor


# ---------- GET /services/vendor/{vendor_id}/items ----------

class VendorPackagesResponse(BaseModel):
    vendor_id: int
    business_name: str | None = None
    category_id: int | None = None
    category: str
    item_label: str
    total: int
    items: list[dict[str, Any]]