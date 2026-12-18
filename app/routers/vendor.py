import re

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.models.vendor_image import VendorImage
from app.models.vendor_details import (
    CATEGORY_MODELS,
    EventHallDetails,
    DecorationDetails,
    WeddingDressDetails,
    PhotographyDetails,
    TourismDetails,
    DjMusicDetails,
    PriestDetails,
    BridalMakeupDetails,
    CateringDetails,
    MehendiDetails,
    AccommodationDetails,
    ChefDetails,
    RentalJewellsDetails,
    TransportDetails,
    HouseholdServiceDetails,
    CardPrintingDetails,
    EventManagementDetails,
    BoutiqueDetails,
    HotelDetails,
    WholesaleDetails,
    ReturnGiftDetails,
    FoodDetails,
)
from app.schemas.vendor import (
    SERVICE_CATEGORIES,
    VendorRegisterRequest,
    VendorProfileUpdateRequest,
    EventHallDetailsRequest,
    DecorationDetailsRequest,
    WeddingDressDetailsRequest,
    PhotographyDetailsRequest,
    TourismDetailsRequest,
    DjMusicDetailsRequest,
    PriestDetailsRequest,
    BridalMakeupDetailsRequest,
    CateringDetailsRequest,
    MehendiDetailsRequest,
    AccommodationDetailsRequest,
    ChefDetailsRequest,
    RentalJewellsDetailsRequest,
    TransportDetailsRequest,
    HouseholdServiceDetailsRequest,
    CardPrintingDetailsRequest,
    EventManagementDetailsRequest,
    BoutiqueDetailsRequest,
    HotelDetailsRequest,
    WholesaleDetailsRequest,
    ReturnGiftDetailsRequest,
    FoodDetailsRequest,
)
from app.routers.auth import normalize_email, check_password, create_access_token
from app.utils.security import get_password_hash

router = APIRouter(prefix="/vendor", tags=["Service Provider"])


# ==========================================================
# HELPERS
# ==========================================================

def get_category_name(category: str):
    # Match "event hall", "Event Hall " etc. to "Event Hall"
    for name in SERVICE_CATEGORIES:
        if name.lower() == category.strip().lower():
            return name
    return None


def clean_text(value):
    if value is None:
        return None
    value = value.strip()
    return value or None


def vendor_user_response(user: User):
    return {
        "id": user.id,
        "name": user.name,
        "phone": user.phone,
        "whatsapp_number": user.whatsapp_number,
        "email": user.email,
        "account_type": user.account_type,
        "service_category": user.service_category,
        "business_name": user.business_name,
        "business_address": user.business_address,
        "service_areas": user.service_areas,
        "description": user.description
    }


def details_response(row):
    if not row:
        return None
    return {column.name: getattr(row, column.name) for column in row.__table__.columns}


def check_service_provider(user: User):
    if user.account_type != "service_provider":
        raise HTTPException(status_code=403, detail="Only service providers can access this")


def save_details(model, category: str, request, user: User, db: Session):
    """Create or update the category form details of the logged-in vendor."""

    check_service_provider(user)

    if user.service_category != category:
        raise HTTPException(
            status_code=403,
            detail=f"Your service category is {user.service_category}. You cannot save {category} details."
        )

    row = db.query(model).filter(model.user_id == user.id).first()

    if not row:
        row = model(user_id=user.id)
        db.add(row)

    # Only the fields sent in the request are saved / updated
    for key, value in request.model_dump(exclude_unset=True).items():
        if isinstance(value, str):
            value = clean_text(value)
        setattr(row, key, value)

    try:
        db.commit()
        db.refresh(row)
    except Exception as e:
        db.rollback()
        print("Save details error:", e)
        raise HTTPException(status_code=500, detail="Unable to save details")

    return {
        "message": f"{category} details saved successfully",
        "details": details_response(row)
    }


# ==========================================================
# GET SERVICE CATEGORIES  (category grid)
# ==========================================================

@router.get("/categories", status_code=200)
def get_service_categories():
    return {
        "total": len(SERVICE_CATEGORIES),
        "categories": SERVICE_CATEGORIES
    }


# ==========================================================
# STEP 1: SERVICE PROVIDER REGISTER  (common fields -> users table)
# ==========================================================

@router.post("/register", status_code=201)
def register_vendor(request: VendorRegisterRequest, db: Session = Depends(get_db)):

    category = get_category_name(request.service_category)
    if not category:
        raise HTTPException(status_code=400, detail="Please select a valid service category")

    name = request.name.strip()
    email = normalize_email(str(request.email))
    phone = request.phone.replace(" ", "").replace("-", "")
    business_name = request.business_name.strip()

    if len(name) < 2:
        raise HTTPException(status_code=400, detail="Please enter owner / contact person name")

    if not re.fullmatch(r"\+?\d{10,15}", phone):
        raise HTTPException(status_code=400, detail="Enter a valid phone number")

    if len(business_name) < 2:
        raise HTTPException(status_code=400, detail="Please enter your business name")

    check_password(request.password)

    email_exists = db.query(User).filter(func.lower(User.email) == email).first()
    if email_exists:
        raise HTTPException(status_code=409, detail="Email already registered. Please login.")

    phone_exists = db.query(User).filter(User.phone == phone).first()
    if phone_exists:
        raise HTTPException(status_code=409, detail="Phone number already registered")

    user = User(
        name=name,
        phone=phone,
        email=email,
        password=get_password_hash(request.password),
        account_type="service_provider",
        service_category=category,
        business_name=business_name,
        whatsapp_number=clean_text(request.whatsapp_number),
        business_address=clean_text(request.business_address),
        service_areas=clean_text(request.service_areas),
        description=clean_text(request.description)
    )

    try:
        db.add(user)
        db.commit()
        db.refresh(user)
    except Exception as e:
        db.rollback()
        print("Vendor register error:", e)
        raise HTTPException(status_code=500, detail="Unable to create service provider account")

    return {
        "message": "Service provider registered successfully",
        "access_token": create_access_token(user),
        "token_type": "bearer",
        "user": vendor_user_response(user)
    }


# ==========================================================
# MY FULL VENDOR PROFILE  (common + category details + images)
# ==========================================================

@router.get("/profile", status_code=200)
def get_vendor_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    check_service_provider(current_user)

    model = CATEGORY_MODELS.get(current_user.service_category)
    details = None
    if model:
        details = db.query(model).filter(model.user_id == current_user.id).first()

    images = (
        db.query(VendorImage)
        .filter(VendorImage.user_id == current_user.id)
        .order_by(VendorImage.id)
        .all()
    )

    return {
        "message": "Vendor profile fetched successfully",
        "user": vendor_user_response(current_user),
        "details": details_response(details),
        "images": [{"id": image.id, "image_url": image.image_url} for image in images]
    }


# ==========================================================
# UPDATE COMMON DETAILS  (users table)
# ==========================================================

@router.put("/profile", status_code=200)
def update_vendor_profile(
    request: VendorProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    check_service_provider(current_user)

    data = request.model_dump(exclude_unset=True)

    if "name" in data:
        if not data["name"] or len(data["name"].strip()) < 2:
            raise HTTPException(status_code=400, detail="Please enter owner / contact person name")
        current_user.name = data["name"].strip()

    if "phone" in data:
        phone = (data["phone"] or "").replace(" ", "").replace("-", "")
        if not re.fullmatch(r"\+?\d{10,15}", phone):
            raise HTTPException(status_code=400, detail="Enter a valid phone number")

        phone_exists = db.query(User).filter(User.phone == phone, User.id != current_user.id).first()
        if phone_exists:
            raise HTTPException(status_code=409, detail="Phone number already registered")

        current_user.phone = phone

    if "business_name" in data:
        if not data["business_name"] or len(data["business_name"].strip()) < 2:
            raise HTTPException(status_code=400, detail="Please enter your business name")
        current_user.business_name = data["business_name"].strip()

    for key in ["whatsapp_number", "business_address", "service_areas", "description"]:
        if key in data:
            setattr(current_user, key, clean_text(data[key]))

    db.commit()
    db.refresh(current_user)

    return {
        "message": "Profile updated successfully",
        "user": vendor_user_response(current_user)
    }


# ==========================================================
# STEP 2: SAVE CATEGORY FORM DETAILS  (one API per form, needs token)
# First call creates the record, next calls update it.
# ==========================================================

@router.put("/details/event-hall", status_code=200)
def save_event_hall_details(
    request: EventHallDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return save_details(EventHallDetails, "Event Hall", request, current_user, db)


@router.put("/details/decoration", status_code=200)
def save_decoration_details(
    request: DecorationDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return save_details(DecorationDetails, "Decoration", request, current_user, db)


@router.put("/details/wedding-dress", status_code=200)
def save_wedding_dress_details(
    request: WeddingDressDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return save_details(WeddingDressDetails, "Wedding Dress", request, current_user, db)


@router.put("/details/photography", status_code=200)
def save_photography_details(
    request: PhotographyDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return save_details(PhotographyDetails, "Photography", request, current_user, db)


@router.put("/details/tourism", status_code=200)
def save_tourism_details(
    request: TourismDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return save_details(TourismDetails, "Tourism", request, current_user, db)


@router.put("/details/dj-music", status_code=200)
def save_dj_music_details(
    request: DjMusicDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return save_details(DjMusicDetails, "DJ & Music", request, current_user, db)


@router.put("/details/priest", status_code=200)
def save_priest_details(
    request: PriestDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return save_details(PriestDetails, "Priest", request, current_user, db)


@router.put("/details/bridal-makeup", status_code=200)
def save_bridal_makeup_details(
    request: BridalMakeupDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return save_details(BridalMakeupDetails, "Bridal Makeup", request, current_user, db)


@router.put("/details/catering", status_code=200)
def save_catering_details(
    request: CateringDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return save_details(CateringDetails, "Catering", request, current_user, db)


@router.put("/details/mehendi", status_code=200)
def save_mehendi_details(
    request: MehendiDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return save_details(MehendiDetails, "Mehendi", request, current_user, db)


@router.put("/details/accommodation", status_code=200)
def save_accommodation_details(
    request: AccommodationDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return save_details(AccommodationDetails, "Accommodation", request, current_user, db)


@router.put("/details/chef", status_code=200)
def save_chef_details(
    request: ChefDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return save_details(ChefDetails, "Chef", request, current_user, db)


@router.put("/details/rental-jewells", status_code=200)
def save_rental_jewells_details(
    request: RentalJewellsDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return save_details(RentalJewellsDetails, "Rental Jewells", request, current_user, db)


@router.put("/details/transports", status_code=200)
def save_transport_details(
    request: TransportDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return save_details(TransportDetails, "Transports", request, current_user, db)


@router.put("/details/household-service", status_code=200)
def save_household_service_details(
    request: HouseholdServiceDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return save_details(HouseholdServiceDetails, "Service Provider", request, current_user, db)


@router.put("/details/card-printing", status_code=200)
def save_card_printing_details(
    request: CardPrintingDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return save_details(CardPrintingDetails, "Card Printing", request, current_user, db)


@router.put("/details/event-management", status_code=200)
def save_event_management_details(
    request: EventManagementDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return save_details(EventManagementDetails, "Event Management", request, current_user, db)


@router.put("/details/boutique", status_code=200)
def save_boutique_details(
    request: BoutiqueDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return save_details(BoutiqueDetails, "Boutiuqe", request, current_user, db)


@router.put("/details/hotels-rooms", status_code=200)
def save_hotel_details(
    request: HotelDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return save_details(HotelDetails, "Hotels & Rooms", request, current_user, db)


@router.put("/details/wholesale", status_code=200)
def save_wholesale_details(
    request: WholesaleDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return save_details(WholesaleDetails, "Wholesale", request, current_user, db)


@router.put("/details/return-gift", status_code=200)
def save_return_gift_details(
    request: ReturnGiftDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return save_details(ReturnGiftDetails, "Return Gift", request, current_user, db)


@router.put("/details/food", status_code=200)
def save_food_details(
    request: FoodDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return save_details(FoodDetails, "Food", request, current_user, db)