from typing import Any

from pydantic import BaseModel, EmailStr


# ==========================================================
# SERVICE CATEGORIES  (same names as the app's category grid)
# ==========================================================

SERVICE_CATEGORIES = [
    "Event Hall",
    "Decoration",
    "Wedding Dress",
    "Photography",
    "Tourism",
    "DJ & Music",
    "Priest",
    "Bridal Makeup",
    "Catering",
    "Mehendi",
    "Accommodation",
    "Chef",
    "Rental Jewells",
    "Transports",
    "Service Provider",
    "Card Printing",
    "Event Management",
    "Boutiuqe",
    "Hotels & Rooms",
    "Wholesale",
    "Return Gift",
    "Food",
]


# ==========================================================
# REQUESTS
# ==========================================================

# Service Provider register: account details + category form details
class VendorRegisterRequest(BaseModel):
    # Account (login) details
    name: str                      # Owner / Contact Person Name
    phone: str                     # Contact Number
    email: EmailStr
    password: str

    # Selected category
    service_category: str          # Eg: "Event Hall"

    # Business details (common in all forms)
    business_name: str             # Eg: "Royal Grand Hall"
    address: str | None = None
    city: str | None = None
    description: str | None = None

    # Category form fields (different for each category)
    # Eg: {"hall_type": "AC", "seating_capacity": 500, "packages": [...]}
    details: dict[str, Any] = {}


# Vendor edits business details later (needs access token)
class VendorProfileUpdateRequest(BaseModel):
    business_name: str | None = None
    address: str | None = None
    city: str | None = None
    description: str | None = None
    details: dict[str, Any] | None = None