from pydantic import BaseModel, EmailStr


# ==========================================================
# PROFILE SCHEMAS  (Profile page -> Personal Information)
# ==========================================================

class ProfileUser(BaseModel):
    id: int
    name: str
    email: str
    phone: str
    account_type: str
    service_category: str | None = None
    area: str | None = None
    address_line: str | None = None
    city: str | None = None
    pincode: str | None = None
    profile_image: str | None = None


class ProfileResponse(BaseModel):
    message: str
    user: ProfileUser


# Only the fields sent are updated
class UpdateProfileRequest(BaseModel):
    name: str | None = None            # Full Name
    email: EmailStr | None = None
    phone: str | None = None
    area: str | None = None
    address_line: str | None = None
    city: str | None = None
    pincode: str | None = None


class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str


class MessageResponse(BaseModel):
    message: str