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


def check_category(user: User, category: str):
    check_service_provider(user)

    if user.service_category != category:
        raise HTTPException(
            status_code=403,
            detail=f"Your service category is {user.service_category}. You cannot add {category} details."
        )


def apply_fields(row, request):
    # Only the fields sent in the request are saved / updated
    for key, value in request.model_dump(exclude_unset=True).items():
        if isinstance(value, str):
            value = clean_text(value)
        setattr(row, key, value)


def create_details(model, category: str, request, user: User, db: Session):
    """POST: add the category form details (first time only)."""

    check_category(user, category)

    existing = db.query(model).filter(model.user_id == user.id).first()
    if existing:
        raise HTTPException(
            status_code=409,
            detail=f"{category} details already added. Use PUT to update."
        )

    row = model(user_id=user.id)
    apply_fields(row, request)

    try:
        db.add(row)
        db.commit()
        db.refresh(row)
    except Exception as e:
        db.rollback()
        print("Create details error:", e)
        raise HTTPException(status_code=500, detail="Unable to save details")

    return {
        "message": f"{category} details added successfully",
        "details": details_response(row)
    }


def update_details(model, category: str, request, user: User, db: Session):
    """PUT: update the category form details (only the fields sent)."""

    check_category(user, category)

    row = db.query(model).filter(model.user_id == user.id).first()
    if not row:
        raise HTTPException(
            status_code=404,
            detail=f"{category} details not found. Use POST to add them first."
        )

    apply_fields(row, request)

    try:
        db.commit()
        db.refresh(row)
    except Exception as e:
        db.rollback()
        print("Update details error:", e)
        raise HTTPException(status_code=500, detail="Unable to update details")

    return {
        "message": f"{category} details updated successfully",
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
# STEP 2: CATEGORY FORM DETAILS  (needs token)
# POST /vendor/details/<category>  -> add (first time)
# PUT  /vendor/details/<category>  -> update
# ==========================================================

# ---------- Event Hall ----------

@router.post("/details/event-hall", status_code=201)
def create_event_hall_details(
    request: EventHallDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_details(EventHallDetails, "Event Hall", request, current_user, db)


@router.put("/details/event-hall", status_code=200)
def update_event_hall_details(
    request: EventHallDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_details(EventHallDetails, "Event Hall", request, current_user, db)


# ---------- Decoration ----------

@router.post("/details/decoration", status_code=201)
def create_decoration_details(
    request: DecorationDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_details(DecorationDetails, "Decoration", request, current_user, db)


@router.put("/details/decoration", status_code=200)
def update_decoration_details(
    request: DecorationDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_details(DecorationDetails, "Decoration", request, current_user, db)


# ---------- Wedding Dress ----------

@router.post("/details/wedding-dress", status_code=201)
def create_wedding_dress_details(
    request: WeddingDressDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_details(WeddingDressDetails, "Wedding Dress", request, current_user, db)


@router.put("/details/wedding-dress", status_code=200)
def update_wedding_dress_details(
    request: WeddingDressDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_details(WeddingDressDetails, "Wedding Dress", request, current_user, db)


# ---------- Photography ----------

@router.post("/details/photography", status_code=201)
def create_photography_details(
    request: PhotographyDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_details(PhotographyDetails, "Photography", request, current_user, db)


@router.put("/details/photography", status_code=200)
def update_photography_details(
    request: PhotographyDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_details(PhotographyDetails, "Photography", request, current_user, db)


# ---------- Tourism ----------

@router.post("/details/tourism", status_code=201)
def create_tourism_details(
    request: TourismDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_details(TourismDetails, "Tourism", request, current_user, db)


@router.put("/details/tourism", status_code=200)
def update_tourism_details(
    request: TourismDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_details(TourismDetails, "Tourism", request, current_user, db)


# ---------- DJ & Music ----------

@router.post("/details/dj-music", status_code=201)
def create_dj_music_details(
    request: DjMusicDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_details(DjMusicDetails, "DJ & Music", request, current_user, db)


@router.put("/details/dj-music", status_code=200)
def update_dj_music_details(
    request: DjMusicDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_details(DjMusicDetails, "DJ & Music", request, current_user, db)


# ---------- Priest ----------

@router.post("/details/priest", status_code=201)
def create_priest_details(
    request: PriestDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_details(PriestDetails, "Priest", request, current_user, db)


@router.put("/details/priest", status_code=200)
def update_priest_details(
    request: PriestDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_details(PriestDetails, "Priest", request, current_user, db)


# ---------- Bridal Makeup ----------

@router.post("/details/bridal-makeup", status_code=201)
def create_bridal_makeup_details(
    request: BridalMakeupDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_details(BridalMakeupDetails, "Bridal Makeup", request, current_user, db)


@router.put("/details/bridal-makeup", status_code=200)
def update_bridal_makeup_details(
    request: BridalMakeupDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_details(BridalMakeupDetails, "Bridal Makeup", request, current_user, db)


# ---------- Catering ----------

@router.post("/details/catering", status_code=201)
def create_catering_details(
    request: CateringDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_details(CateringDetails, "Catering", request, current_user, db)


@router.put("/details/catering", status_code=200)
def update_catering_details(
    request: CateringDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_details(CateringDetails, "Catering", request, current_user, db)


# ---------- Mehendi ----------

@router.post("/details/mehendi", status_code=201)
def create_mehendi_details(
    request: MehendiDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_details(MehendiDetails, "Mehendi", request, current_user, db)


@router.put("/details/mehendi", status_code=200)
def update_mehendi_details(
    request: MehendiDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_details(MehendiDetails, "Mehendi", request, current_user, db)


# ---------- Accommodation ----------

@router.post("/details/accommodation", status_code=201)
def create_accommodation_details(
    request: AccommodationDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_details(AccommodationDetails, "Accommodation", request, current_user, db)


@router.put("/details/accommodation", status_code=200)
def update_accommodation_details(
    request: AccommodationDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_details(AccommodationDetails, "Accommodation", request, current_user, db)


# ---------- Chef ----------

@router.post("/details/chef", status_code=201)
def create_chef_details(
    request: ChefDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_details(ChefDetails, "Chef", request, current_user, db)


@router.put("/details/chef", status_code=200)
def update_chef_details(
    request: ChefDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_details(ChefDetails, "Chef", request, current_user, db)


# ---------- Rental Jewells ----------

@router.post("/details/rental-jewells", status_code=201)
def create_rental_jewells_details(
    request: RentalJewellsDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_details(RentalJewellsDetails, "Rental Jewells", request, current_user, db)


@router.put("/details/rental-jewells", status_code=200)
def update_rental_jewells_details(
    request: RentalJewellsDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_details(RentalJewellsDetails, "Rental Jewells", request, current_user, db)


# ---------- Transports ----------

@router.post("/details/transports", status_code=201)
def create_transport_details(
    request: TransportDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_details(TransportDetails, "Transports", request, current_user, db)


@router.put("/details/transports", status_code=200)
def update_transport_details(
    request: TransportDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_details(TransportDetails, "Transports", request, current_user, db)


# ---------- Service Provider ----------

@router.post("/details/household-service", status_code=201)
def create_household_service_details(
    request: HouseholdServiceDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_details(HouseholdServiceDetails, "Service Provider", request, current_user, db)


@router.put("/details/household-service", status_code=200)
def update_household_service_details(
    request: HouseholdServiceDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_details(HouseholdServiceDetails, "Service Provider", request, current_user, db)


# ---------- Card Printing ----------

@router.post("/details/card-printing", status_code=201)
def create_card_printing_details(
    request: CardPrintingDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_details(CardPrintingDetails, "Card Printing", request, current_user, db)


@router.put("/details/card-printing", status_code=200)
def update_card_printing_details(
    request: CardPrintingDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_details(CardPrintingDetails, "Card Printing", request, current_user, db)


# ---------- Event Management ----------

@router.post("/details/event-management", status_code=201)
def create_event_management_details(
    request: EventManagementDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_details(EventManagementDetails, "Event Management", request, current_user, db)


@router.put("/details/event-management", status_code=200)
def update_event_management_details(
    request: EventManagementDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_details(EventManagementDetails, "Event Management", request, current_user, db)


# ---------- Boutiuqe ----------

@router.post("/details/boutique", status_code=201)
def create_boutique_details(
    request: BoutiqueDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_details(BoutiqueDetails, "Boutiuqe", request, current_user, db)


@router.put("/details/boutique", status_code=200)
def update_boutique_details(
    request: BoutiqueDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_details(BoutiqueDetails, "Boutiuqe", request, current_user, db)


# ---------- Hotels & Rooms ----------

@router.post("/details/hotels-rooms", status_code=201)
def create_hotel_details(
    request: HotelDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_details(HotelDetails, "Hotels & Rooms", request, current_user, db)


@router.put("/details/hotels-rooms", status_code=200)
def update_hotel_details(
    request: HotelDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_details(HotelDetails, "Hotels & Rooms", request, current_user, db)


# ---------- Wholesale ----------

@router.post("/details/wholesale", status_code=201)
def create_wholesale_details(
    request: WholesaleDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_details(WholesaleDetails, "Wholesale", request, current_user, db)


@router.put("/details/wholesale", status_code=200)
def update_wholesale_details(
    request: WholesaleDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_details(WholesaleDetails, "Wholesale", request, current_user, db)


# ---------- Return Gift ----------

@router.post("/details/return-gift", status_code=201)
def create_return_gift_details(
    request: ReturnGiftDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_details(ReturnGiftDetails, "Return Gift", request, current_user, db)


@router.put("/details/return-gift", status_code=200)
def update_return_gift_details(
    request: ReturnGiftDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_details(ReturnGiftDetails, "Return Gift", request, current_user, db)


# ---------- Food ----------

@router.post("/details/food", status_code=201)
def create_food_details(
    request: FoodDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_details(FoodDetails, "Food", request, current_user, db)


@router.put("/details/food", status_code=200)
def update_food_details(
    request: FoodDetailsRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_details(FoodDetails, "Food", request, current_user, db)

