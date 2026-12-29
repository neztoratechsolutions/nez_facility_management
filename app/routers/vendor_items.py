import os
import uuid

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.database import get_db
from app.utils.categories import get_category_id
from app.dependencies import get_current_user
from app.models.user import User
from app.models.cart import Cart
from app.models.vendor_items import (
    CATEGORY_ITEM_MODELS,
    ITEM_LABELS,
    EventHallItem,
    DecorationItem,
    WeddingDressItem,
    PhotographyItem,
    TourismItem,
    DjMusicItem,
    PriestItem,
    BridalMakeupItem,
    CateringItem,
    MehendiItem,
    AccommodationItem,
    ChefItem,
    RentalJewellsItem,
    TransportItem,
    HouseholdServiceItem,
    CardPrintingItem,
    EventManagementItem,
    BoutiqueItem,
    HotelItem,
    WholesaleItem,
    ReturnGiftItem,
    FoodItem,
)
from app.schemas.vendor_items import (
    ITEM_FIELDS,
    ItemAvailabilityRequest,
    ItemActionResponse,
    ItemListResponse,
    ItemFieldsResponse,
    MessageResponse,
    EventHallItemCreateRequest,
    EventHallItemUpdateRequest,
    DecorationItemCreateRequest,
    DecorationItemUpdateRequest,
    WeddingDressItemCreateRequest,
    WeddingDressItemUpdateRequest,
    PhotographyItemCreateRequest,
    PhotographyItemUpdateRequest,
    TourismItemCreateRequest,
    TourismItemUpdateRequest,
    DjMusicItemCreateRequest,
    DjMusicItemUpdateRequest,
    PriestItemCreateRequest,
    PriestItemUpdateRequest,
    BridalMakeupItemCreateRequest,
    BridalMakeupItemUpdateRequest,
    CateringItemCreateRequest,
    CateringItemUpdateRequest,
    MehendiItemCreateRequest,
    MehendiItemUpdateRequest,
    AccommodationItemCreateRequest,
    AccommodationItemUpdateRequest,
    ChefItemCreateRequest,
    ChefItemUpdateRequest,
    RentalJewellsItemCreateRequest,
    RentalJewellsItemUpdateRequest,
    TransportItemCreateRequest,
    TransportItemUpdateRequest,
    HouseholdServiceItemCreateRequest,
    HouseholdServiceItemUpdateRequest,
    CardPrintingItemCreateRequest,
    CardPrintingItemUpdateRequest,
    EventManagementItemCreateRequest,
    EventManagementItemUpdateRequest,
    BoutiqueItemCreateRequest,
    BoutiqueItemUpdateRequest,
    HotelItemCreateRequest,
    HotelItemUpdateRequest,
    WholesaleItemCreateRequest,
    WholesaleItemUpdateRequest,
    ReturnGiftItemCreateRequest,
    ReturnGiftItemUpdateRequest,
    FoodItemCreateRequest,
    FoodItemUpdateRequest,
)

router = APIRouter(prefix="/vendor/items")

ITEMS_TAG = "Service Provider Items (Packages / Products)"
EVENT_HALL_TAG = "Event Hall"

MAX_IMAGE_SIZE_MB = 5
ALLOWED_EXTENSIONS = [".jpg", ".jpeg", ".png", ".webp"]

UPLOAD_FOLDER = os.path.join("uploads", "item_images")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ==========================================================
# HELPERS
# ==========================================================

def check_service_provider(user: User):
    if user.account_type != "service_provider":
        raise HTTPException(status_code=403, detail="Only service providers can manage items")


def get_my_model(user: User):
    """Items table of the logged-in vendor's category."""
    check_service_provider(user)
    model = CATEGORY_ITEM_MODELS.get(user.service_category)
    if not model:
        raise HTTPException(status_code=400, detail="Your service category is not valid")
    return model


def check_category(user: User, category: str):
    check_service_provider(user)
    if user.service_category != category:
        raise HTTPException(
            status_code=403,
            detail=f"Your service category is {user.service_category}. You cannot add {category} items."
        )


def clean_text(value):
    if value is None:
        return None
    value = value.strip()
    return value or None


def item_to_dict(item):
    return {column.name: getattr(item, column.name) for column in item.__table__.columns}


def get_my_item(model, item_id: int, user: User, db: Session):
    item = db.query(model).filter(model.id == item_id, model.vendor_id == user.id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


def delete_uploaded_image(item):
    # Only delete files we saved (not web links)
    if item.image_url and item.image_url.startswith("/uploads/item_images/"):
        file_path = os.path.join(UPLOAD_FOLDER, os.path.basename(item.image_url))
        if os.path.exists(file_path):
            os.remove(file_path)


def create_item(model, category: str, request, user: User, db: Session):
    """POST: add a new item to the category table."""

    check_category(user, category)

    data = request.model_dump()
    title = (data.pop("title") or "").strip()
    if len(title) < 2:
        raise HTTPException(status_code=400, detail="Please enter a name")

    item = model(vendor_id=user.id, title=title)
    for key, value in data.items():
        setattr(item, key, clean_text(value) if isinstance(value, str) else value)

    db.add(item)
    db.commit()
    db.refresh(item)

    singular = ITEM_LABELS[category][0]
    return {"message": f"{singular} added successfully", "item": item_to_dict(item)}


def update_item(model, category: str, item_id: int, request, user: User, db: Session):
    """PUT: update an item (only the fields sent are updated)."""

    check_category(user, category)
    item = get_my_item(model, item_id, user, db)

    data = request.model_dump(exclude_unset=True)

    if "title" in data:
        title = (data.pop("title") or "").strip()
        if len(title) < 2:
            raise HTTPException(status_code=400, detail="Please enter a name")
        item.title = title

    if "price" in data and data["price"] is None:
        raise HTTPException(status_code=400, detail="Please enter a valid price")

    if "is_available" in data and data["is_available"] is None:
        data.pop("is_available")

    if "image_url" in data:
        new_url = clean_text(data["image_url"])
        if new_url != item.image_url:
            delete_uploaded_image(item)

    for key, value in data.items():
        setattr(item, key, clean_text(value) if isinstance(value, str) else value)

    db.commit()
    db.refresh(item)

    singular = ITEM_LABELS[category][0]
    return {"message": f"{singular} updated successfully", "item": item_to_dict(item)}


# ==========================================================
# ITEM FIELDS OF MY CATEGORY  (to build the Add Item form)
# ==========================================================

@router.get("/fields", status_code=200, response_model=ItemFieldsResponse, tags=[ITEMS_TAG, EVENT_HALL_TAG])
def get_item_fields(current_user: User = Depends(get_current_user)):
    get_my_model(current_user)
    info = ITEM_FIELDS[current_user.service_category]

    return {
        "category_id": get_category_id(current_user.service_category),
        "category": current_user.service_category,
        "item_label_singular": info["singular"],
        "item_label_plural": info["plural"],
        "default_price_unit": info["default_price_unit"],
        "fields": info["fields"]
    }


# ==========================================================
# GET MY ITEMS  (Products tab, ?search= & ?available=true/false)
# ==========================================================

@router.get("", status_code=200, response_model=ItemListResponse, tags=[ITEMS_TAG, EVENT_HALL_TAG])
def get_my_items(
    search: str | None = None,
    available: bool | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    model = get_my_model(current_user)

    query = db.query(model).filter(model.vendor_id == current_user.id)

    if search and search.strip():
        text = f"%{search.strip()}%"
        query = query.filter(or_(model.title.ilike(text), model.category_tag.ilike(text)))

    if available is not None:
        query = query.filter(model.is_available.is_(available))

    items = query.order_by(model.id.desc()).all()

    return {
        "category_id": get_category_id(current_user.service_category),
        "category": current_user.service_category,
        "item_label": ITEM_LABELS[current_user.service_category][1],
        "total": len(items),
        "items": [item_to_dict(item) for item in items]
    }


# ==========================================================
# GET ONE ITEM
# ==========================================================

@router.get("/{item_id:int}", status_code=200, tags=[ITEMS_TAG, EVENT_HALL_TAG])
def get_item(
    item_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    model = get_my_model(current_user)
    return item_to_dict(get_my_item(model, item_id, current_user, db))


# ==========================================================
# AVAILABLE ON / OFF  (switch in the item card)
# ==========================================================

@router.put("/{item_id:int}/availability", status_code=200, response_model=ItemActionResponse, tags=[ITEMS_TAG, EVENT_HALL_TAG])
def change_availability(
    item_id: int,
    request: ItemAvailabilityRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    model = get_my_model(current_user)
    item = get_my_item(model, item_id, current_user, db)

    item.is_available = request.is_available
    db.commit()
    db.refresh(item)

    status_text = "available" if item.is_available else "not available"
    return {"message": f"Item is now {status_text}", "item": item_to_dict(item)}


# ==========================================================
# UPLOAD / CHANGE ITEM IMAGE  ("Upload Image" button)
# ==========================================================

@router.post("/{item_id:int}/image", status_code=200, response_model=ItemActionResponse, tags=[ITEMS_TAG, EVENT_HALL_TAG])
async def upload_item_image(
    item_id: int,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    model = get_my_model(current_user)
    item = get_my_item(model, item_id, current_user, db)

    extension = os.path.splitext(file.filename or "")[1].lower()
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Only JPG, JPEG, PNG and WEBP images are allowed")

    content = await file.read()
    if len(content) == 0:
        raise HTTPException(status_code=400, detail="Image is empty")
    if len(content) > MAX_IMAGE_SIZE_MB * 1024 * 1024:
        raise HTTPException(status_code=400, detail=f"Image is too large. Maximum {MAX_IMAGE_SIZE_MB} MB")

    file_name = f"{current_user.id}_{item.id}_{uuid.uuid4().hex}{extension}"
    with open(os.path.join(UPLOAD_FOLDER, file_name), "wb") as f:
        f.write(content)

    delete_uploaded_image(item)
    item.image_url = f"/uploads/item_images/{file_name}"
    db.commit()
    db.refresh(item)

    return {"message": "Item image updated successfully", "item": item_to_dict(item)}


# ==========================================================
# DELETE ITEM  (also removes it from customers' carts)
# ==========================================================

@router.delete("/{item_id:int}", status_code=200, response_model=MessageResponse, tags=[ITEMS_TAG, EVENT_HALL_TAG])
def delete_item(
    item_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    model = get_my_model(current_user)
    item = get_my_item(model, item_id, current_user, db)

    db.query(Cart).filter(
        Cart.category_id == get_category_id(current_user.service_category),
        Cart.item_id == item.id
    ).delete()

    delete_uploaded_image(item)
    db.delete(item)
    db.commit()

    return {"message": "Item deleted successfully"}


# ==========================================================
# ADD / EDIT ITEM  (one API per category, needs token)
# POST /vendor/items/<category>            -> add
# PUT  /vendor/items/<category>/<item_id>  -> edit
# ==========================================================

# ---------- Event Hall: Event Halls ----------

@router.post("/event-hall", status_code=201, response_model=ItemActionResponse, tags=[EVENT_HALL_TAG])
def create_event_hall_item(
    request: EventHallItemCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_item(EventHallItem, "Event Hall", request, current_user, db)


@router.put("/event-hall/{item_id}", status_code=200, response_model=ItemActionResponse, tags=[EVENT_HALL_TAG])
def update_event_hall_item(
    item_id: int,
    request: EventHallItemUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_item(EventHallItem, "Event Hall", item_id, request, current_user, db)


# ---------- Decoration: Decoration Packages ----------

@router.post("/decoration", status_code=201, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def create_decoration_item(
    request: DecorationItemCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_item(DecorationItem, "Decoration", request, current_user, db)


@router.put("/decoration/{item_id}", status_code=200, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def update_decoration_item(
    item_id: int,
    request: DecorationItemUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_item(DecorationItem, "Decoration", item_id, request, current_user, db)


# ---------- Wedding Dress: Dresses & Bridal Wear ----------

@router.post("/wedding-dress", status_code=201, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def create_wedding_dress_item(
    request: WeddingDressItemCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_item(WeddingDressItem, "Wedding Dress", request, current_user, db)


@router.put("/wedding-dress/{item_id}", status_code=200, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def update_wedding_dress_item(
    item_id: int,
    request: WeddingDressItemUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_item(WeddingDressItem, "Wedding Dress", item_id, request, current_user, db)


# ---------- Photography: Photo & Video Packages ----------

@router.post("/photography", status_code=201, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def create_photography_item(
    request: PhotographyItemCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_item(PhotographyItem, "Photography", request, current_user, db)


@router.put("/photography/{item_id}", status_code=200, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def update_photography_item(
    item_id: int,
    request: PhotographyItemUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_item(PhotographyItem, "Photography", item_id, request, current_user, db)


# ---------- Tourism: Tour & Travel Packages ----------

@router.post("/tourism", status_code=201, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def create_tourism_item(
    request: TourismItemCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_item(TourismItem, "Tourism", request, current_user, db)


@router.put("/tourism/{item_id}", status_code=200, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def update_tourism_item(
    item_id: int,
    request: TourismItemUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_item(TourismItem, "Tourism", item_id, request, current_user, db)


# ---------- DJ & Music: DJ & Sound Packages ----------

@router.post("/dj-music", status_code=201, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def create_dj_music_item(
    request: DjMusicItemCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_item(DjMusicItem, "DJ & Music", request, current_user, db)


@router.put("/dj-music/{item_id}", status_code=200, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def update_dj_music_item(
    item_id: int,
    request: DjMusicItemUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_item(DjMusicItem, "DJ & Music", item_id, request, current_user, db)


# ---------- Priest: Ritual & Pooja Services ----------

@router.post("/priest", status_code=201, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def create_priest_item(
    request: PriestItemCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_item(PriestItem, "Priest", request, current_user, db)


@router.put("/priest/{item_id}", status_code=200, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def update_priest_item(
    item_id: int,
    request: PriestItemUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_item(PriestItem, "Priest", item_id, request, current_user, db)


# ---------- Bridal Makeup: Makeup Packages ----------

@router.post("/bridal-makeup", status_code=201, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def create_bridal_makeup_item(
    request: BridalMakeupItemCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_item(BridalMakeupItem, "Bridal Makeup", request, current_user, db)


@router.put("/bridal-makeup/{item_id}", status_code=200, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def update_bridal_makeup_item(
    item_id: int,
    request: BridalMakeupItemUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_item(BridalMakeupItem, "Bridal Makeup", item_id, request, current_user, db)


# ---------- Catering: Catering Menu Packages ----------

@router.post("/catering", status_code=201, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def create_catering_item(
    request: CateringItemCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_item(CateringItem, "Catering", request, current_user, db)


@router.put("/catering/{item_id}", status_code=200, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def update_catering_item(
    item_id: int,
    request: CateringItemUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_item(CateringItem, "Catering", item_id, request, current_user, db)


# ---------- Mehendi: Mehendi Designs & Packages ----------

@router.post("/mehendi", status_code=201, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def create_mehendi_item(
    request: MehendiItemCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_item(MehendiItem, "Mehendi", request, current_user, db)


@router.put("/mehendi/{item_id}", status_code=200, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def update_mehendi_item(
    item_id: int,
    request: MehendiItemUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_item(MehendiItem, "Mehendi", item_id, request, current_user, db)


# ---------- Accommodation: Rooms & Guest Stays ----------

@router.post("/accommodation", status_code=201, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def create_accommodation_item(
    request: AccommodationItemCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_item(AccommodationItem, "Accommodation", request, current_user, db)


@router.put("/accommodation/{item_id}", status_code=200, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def update_accommodation_item(
    item_id: int,
    request: AccommodationItemUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_item(AccommodationItem, "Accommodation", item_id, request, current_user, db)


# ---------- Chef: Chef Specializations ----------

@router.post("/chef", status_code=201, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def create_chef_item(
    request: ChefItemCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_item(ChefItem, "Chef", request, current_user, db)


@router.put("/chef/{item_id}", status_code=200, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def update_chef_item(
    item_id: int,
    request: ChefItemUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_item(ChefItem, "Chef", item_id, request, current_user, db)


# ---------- Rental Jewells: Jewellery Products ----------

@router.post("/rental-jewells", status_code=201, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def create_rental_jewells_item(
    request: RentalJewellsItemCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_item(RentalJewellsItem, "Rental Jewells", request, current_user, db)


@router.put("/rental-jewells/{item_id}", status_code=200, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def update_rental_jewells_item(
    item_id: int,
    request: RentalJewellsItemUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_item(RentalJewellsItem, "Rental Jewells", item_id, request, current_user, db)


# ---------- Transports: Vehicles & Fleet ----------

@router.post("/transports", status_code=201, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def create_transport_item(
    request: TransportItemCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_item(TransportItem, "Transports", request, current_user, db)


@router.put("/transports/{item_id}", status_code=200, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def update_transport_item(
    item_id: int,
    request: TransportItemUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_item(TransportItem, "Transports", item_id, request, current_user, db)


# ---------- Service Provider: Event & Home Services ----------

@router.post("/household-service", status_code=201, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def create_household_service_item(
    request: HouseholdServiceItemCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_item(HouseholdServiceItem, "Service Provider", request, current_user, db)


@router.put("/household-service/{item_id}", status_code=200, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def update_household_service_item(
    item_id: int,
    request: HouseholdServiceItemUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_item(HouseholdServiceItem, "Service Provider", item_id, request, current_user, db)


# ---------- Card Printing: Invitation Card Designs ----------

@router.post("/card-printing", status_code=201, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def create_card_printing_item(
    request: CardPrintingItemCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_item(CardPrintingItem, "Card Printing", request, current_user, db)


@router.put("/card-printing/{item_id}", status_code=200, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def update_card_printing_item(
    item_id: int,
    request: CardPrintingItemUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_item(CardPrintingItem, "Card Printing", item_id, request, current_user, db)


# ---------- Event Management: Event Planning Packages ----------

@router.post("/event-management", status_code=201, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def create_event_management_item(
    request: EventManagementItemCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_item(EventManagementItem, "Event Management", request, current_user, db)


@router.put("/event-management/{item_id}", status_code=200, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def update_event_management_item(
    item_id: int,
    request: EventManagementItemUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_item(EventManagementItem, "Event Management", item_id, request, current_user, db)


# ---------- Boutiuqe: Clothing Products ----------

@router.post("/boutique", status_code=201, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def create_boutique_item(
    request: BoutiqueItemCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_item(BoutiqueItem, "Boutiuqe", request, current_user, db)


@router.put("/boutique/{item_id}", status_code=200, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def update_boutique_item(
    item_id: int,
    request: BoutiqueItemUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_item(BoutiqueItem, "Boutiuqe", item_id, request, current_user, db)


# ---------- Hotels & Rooms: Hotel Rooms & Suites ----------

@router.post("/hotels-rooms", status_code=201, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def create_hotel_item(
    request: HotelItemCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_item(HotelItem, "Hotels & Rooms", request, current_user, db)


@router.put("/hotels-rooms/{item_id}", status_code=200, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def update_hotel_item(
    item_id: int,
    request: HotelItemUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_item(HotelItem, "Hotels & Rooms", item_id, request, current_user, db)


# ---------- Wholesale: Wholesale Products ----------

@router.post("/wholesale", status_code=201, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def create_wholesale_item(
    request: WholesaleItemCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_item(WholesaleItem, "Wholesale", request, current_user, db)


@router.put("/wholesale/{item_id}", status_code=200, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def update_wholesale_item(
    item_id: int,
    request: WholesaleItemUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_item(WholesaleItem, "Wholesale", item_id, request, current_user, db)


# ---------- Return Gift: Return Gift Collections ----------

@router.post("/return-gift", status_code=201, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def create_return_gift_item(
    request: ReturnGiftItemCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_item(ReturnGiftItem, "Return Gift", request, current_user, db)


@router.put("/return-gift/{item_id}", status_code=200, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def update_return_gift_item(
    item_id: int,
    request: ReturnGiftItemUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_item(ReturnGiftItem, "Return Gift", item_id, request, current_user, db)


# ---------- Food: Food Items & Packages ----------

@router.post("/food", status_code=201, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def create_food_item(
    request: FoodItemCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_item(FoodItem, "Food", request, current_user, db)


@router.put("/food/{item_id}", status_code=200, response_model=ItemActionResponse, tags=[ITEMS_TAG])
def update_food_item(
    item_id: int,
    request: FoodItemUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_item(FoodItem, "Food", item_id, request, current_user, db)