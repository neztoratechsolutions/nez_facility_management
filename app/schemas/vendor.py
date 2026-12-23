from pydantic import BaseModel, EmailStr


# ==========================================================
# SERVICE CATEGORIES  (same names as the app's Service Category dropdown)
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
# VENDOR REGISTER  (Register page -> Service Provider (Owner))
# Saved in the users table with account_type = "service_provider"
# ==========================================================

class VendorRegisterRequest(BaseModel):
    name: str                              # Your Name
    phone: str                             # Phone Number
    email: EmailStr
    password: str
    service_category: str                  # Service Category dropdown. Eg: "Decoration"
    business_name: str
    whatsapp_number: str | None = None
    business_address: str | None = None
    service_areas: str | None = None       # Eg: "Chennai, Coimbatore, Madurai"
    description: str | None = None


# ==========================================================
# VENDOR PROFILE  (Vendor app -> More -> Business Profile)
# ==========================================================

class VendorUser(BaseModel):
    id: int
    name: str
    phone: str
    email: str
    account_type: str                      # "service_provider"
    service_category: str | None = None    # app opens this category's dashboard
    business_name: str | None = None
    whatsapp_number: str | None = None
    business_address: str | None = None
    service_areas: str | None = None
    description: str | None = None
    profile_image: str | None = None


class VendorAuthResponse(BaseModel):
    message: str
    access_token: str
    token_type: str = "bearer"
    user: VendorUser


class VendorProfileResponse(BaseModel):
    message: str
    user: VendorUser


# Only the fields sent are updated (category cannot be changed)
class VendorProfileUpdateRequest(BaseModel):
    name: str | None = None
    phone: str | None = None
    business_name: str | None = None
    whatsapp_number: str | None = None
    business_address: str | None = None
    service_areas: str | None = None
    description: str | None = None