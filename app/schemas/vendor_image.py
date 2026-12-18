from datetime import datetime

from pydantic import BaseModel, ConfigDict


# ==========================================================
# VENDOR IMAGE SCHEMAS
# Upload request is multipart/form-data (field name: "files"),
# so there is no JSON request schema. These are the responses.
# ==========================================================

class VendorImageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    image_url: str          # Eg: /uploads/vendor_images/5_ab12cd.jpg
    created_at: datetime


# GET /vendor/images
class VendorImageListResponse(BaseModel):
    total: int
    max_images: int
    remaining: int
    images: list[VendorImageResponse]


# POST /vendor/images
class VendorImageUploadResponse(BaseModel):
    message: str
    total: int
    remaining: int
    images: list[VendorImageResponse]


# DELETE /vendor/images/{image_id}
class VendorImageDeleteResponse(BaseModel):
    message: str
    total: int
    remaining: int