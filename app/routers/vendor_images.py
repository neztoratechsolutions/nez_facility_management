import os
import uuid

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.models.vendor_image import VendorImage
from app.schemas.vendor_image import (
    VendorImageListResponse,
    VendorImageUploadResponse,
    VendorImageDeleteResponse,
)

router = APIRouter(prefix="/vendor/images", tags=["Service Provider Images"])

MAX_IMAGES = 10
MAX_FILE_SIZE_MB = 5
ALLOWED_EXTENSIONS = [".jpg", ".jpeg", ".png", ".webp"]

UPLOAD_FOLDER = os.path.join("uploads", "vendor_images")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def check_service_provider(user: User):
    if user.account_type != "service_provider":
        raise HTTPException(status_code=403, detail="Only service providers can upload images")


def image_response(image: VendorImage):
    return {
        "id": image.id,
        "image_url": image.image_url,
        "created_at": image.created_at
    }


# ==========================================================
# GET MY IMAGES
# ==========================================================

@router.get("", status_code=200, response_model=VendorImageListResponse)
def get_my_images(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    check_service_provider(current_user)

    images = (
        db.query(VendorImage)
        .filter(VendorImage.user_id == current_user.id)
        .order_by(VendorImage.id)
        .all()
    )

    return {
        "total": len(images),
        "max_images": MAX_IMAGES,
        "remaining": MAX_IMAGES - len(images),
        "images": [image_response(image) for image in images]
    }


# ==========================================================
# UPLOAD IMAGES  (one or more, total max 10 per vendor)
# ==========================================================

@router.post("", status_code=201, response_model=VendorImageUploadResponse)
async def upload_images(
    files: list[UploadFile] = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    check_service_provider(current_user)

    existing_count = db.query(VendorImage).filter(VendorImage.user_id == current_user.id).count()
    remaining = MAX_IMAGES - existing_count

    if remaining <= 0:
        raise HTTPException(
            status_code=400,
            detail=f"You already have {MAX_IMAGES} images. Delete some images to upload new ones."
        )

    if len(files) > remaining:
        raise HTTPException(
            status_code=400,
            detail=f"You can upload only {remaining} more image(s). Maximum {MAX_IMAGES} images allowed."
        )

    # Check all files first, then save (so nothing is half saved)
    checked_files = []
    for file in files:
        extension = os.path.splitext(file.filename or "")[1].lower()

        if extension not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"{file.filename}: only JPG, JPEG, PNG and WEBP images are allowed"
            )

        content = await file.read()

        if len(content) == 0:
            raise HTTPException(status_code=400, detail=f"{file.filename} is empty")

        if len(content) > MAX_FILE_SIZE_MB * 1024 * 1024:
            raise HTTPException(
                status_code=400,
                detail=f"{file.filename} is too large. Maximum {MAX_FILE_SIZE_MB} MB per image"
            )

        checked_files.append((extension, content))

    saved_images = []
    saved_paths = []

    try:
        for extension, content in checked_files:
            file_name = f"{current_user.id}_{uuid.uuid4().hex}{extension}"
            file_path = os.path.join(UPLOAD_FOLDER, file_name)

            with open(file_path, "wb") as f:
                f.write(content)
            saved_paths.append(file_path)

            image = VendorImage(
                user_id=current_user.id,
                file_name=file_name,
                image_url=f"/uploads/vendor_images/{file_name}"
            )
            db.add(image)
            saved_images.append(image)

        db.commit()

    except Exception as e:
        db.rollback()
        for path in saved_paths:
            if os.path.exists(path):
                os.remove(path)
        print("Image upload error:", e)
        raise HTTPException(status_code=500, detail="Unable to upload images")

    total = existing_count + len(saved_images)

    return {
        "message": f"{len(saved_images)} image(s) uploaded successfully",
        "total": total,
        "remaining": MAX_IMAGES - total,
        "images": [image_response(image) for image in saved_images]
    }


# ==========================================================
# DELETE ONE IMAGE
# ==========================================================

@router.delete("/{image_id}", status_code=200, response_model=VendorImageDeleteResponse)
def delete_image(
    image_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    check_service_provider(current_user)

    image = (
        db.query(VendorImage)
        .filter(VendorImage.id == image_id, VendorImage.user_id == current_user.id)
        .first()
    )

    if not image:
        raise HTTPException(status_code=404, detail="Image not found")

    file_path = os.path.join(UPLOAD_FOLDER, image.file_name)

    db.delete(image)
    db.commit()

    if os.path.exists(file_path):
        os.remove(file_path)

    remaining_count = db.query(VendorImage).filter(VendorImage.user_id == current_user.id).count()

    return {
        "message": "Image deleted successfully",
        "total": remaining_count,
        "remaining": MAX_IMAGES - remaining_count
    }