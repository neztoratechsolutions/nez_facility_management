from typing import Any

from pydantic import BaseModel


# ==========================================================
# CUSTOMER SIDE: SERVICES / VENDOR LISTING SCHEMAS
# ==========================================================

# URL name -> category name (same as the app)
CATEGORY_SLUGS = {
    "event-hall": "Event Hall",
    "decoration": "Decoration",
    "wedding-dress": "Wedding Dress",
    "photography": "Photography",
    "tourism": "Tourism",
    "dj-music": "DJ & Music",
    "priest": "Priest",
    "bridal-makeup": "Bridal Makeup",
    "catering": "Catering",
    "mehendi": "Mehendi",
    "accommodation": "Accommodation",
    "chef": "Chef",
    "rental-jewells": "Rental Jewells",
    "transports": "Transports",
    "household-service": "Service Provider",
    "card-printing": "Card Printing",
    "event-management": "Event Management",
    "boutique": "Boutiuqe",
    "hotels-rooms": "Hotels & Rooms",
    "wholesale": "Wholesale",
    "return-gift": "Return Gift",
    "food": "Food",
}


# ---------- GET /services/categories ----------

class CategoryItem(BaseModel):
    category: str              # Eg: "Event Hall"
    slug: str                  # Eg: "event-hall"  (use in /services/{slug})
    total_vendors: int


class CategoryListResponse(BaseModel):
    total: int
    categories: list[CategoryItem]


# ---------- GET /services/{slug} ----------

class VendorCard(BaseModel):
    id: int                    # vendor id (use in /services/vendor/{id})
    business_name: str | None = None
    owner_name: str
    category: str
    service_areas: str | None = None
    business_address: str | None = None
    description: str | None = None
    profile_image: str | None = None
    starting_price: str | None = None  # lowest package price
    cover_image: str | None = None     # first package image


class VendorListResponse(BaseModel):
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
    category: str
    business_name: str | None = None
    business_address: str | None = None
    service_areas: str | None = None
    description: str | None = None
    profile_image: str | None = None
    starting_price: str | None = None  # lowest package price
    contact: VendorContact
    items: list[dict[str, Any]]      # packages / products (category fields included)