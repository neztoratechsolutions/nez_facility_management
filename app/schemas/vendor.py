from pydantic import BaseModel, EmailStr


# ==========================================================
# SERVICE CATEGORIES  (Register page -> Service Category dropdown)
# ==========================================================

class CategoryItem(BaseModel):
    id: int                                # send this id in register / other APIs
    name: str                              # Eg: "Event Hall"


class CategoryListResponse(BaseModel):
    total: int
    categories: list[CategoryItem]


# ==========================================================
# VENDOR REGISTER  (Register page -> Service Provider (Owner))
# Saved in the users table with account_type = "service_provider"
# ==========================================================

class VendorRegisterRequest(BaseModel):
    name: str                              # Your Name
    phone: str                             # Phone Number
    email: EmailStr
    password: str
    category_id: int                       # Service Category dropdown id. Eg: 2 (Decoration)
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
    category_id: int | None = None         # app opens this category's dashboard
    service_category: str | None = None    # category name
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