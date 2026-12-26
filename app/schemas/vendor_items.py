from typing import Any, Literal

from pydantic import BaseModel, Field


# ==========================================================
# VENDOR ITEMS SCHEMAS  (Add / Edit item dialog in the vendor app)
# Dropdown fields only accept the same options as the app.
# ==========================================================

class ItemAvailabilityRequest(BaseModel):
    is_available: bool


class ItemActionResponse(BaseModel):
    message: str
    item: dict[str, Any]


class ItemListResponse(BaseModel):
    category_id: int | None = None
    category: str
    item_label: str            # Eg: "Event Halls"
    total: int
    items: list[dict[str, Any]]


class ItemFieldInfo(BaseModel):
    key: str                   # JSON key to send. Eg: "guest_capacity"
    label: str                 # Eg: "Guest Capacity"
    hint: str
    type: str                  # "text" / "number" / "dropdown"
    options: list[str] | None = None


class ItemFieldsResponse(BaseModel):
    category_id: int | None = None
    category: str
    item_label_singular: str
    item_label_plural: str
    default_price_unit: str
    fields: list[ItemFieldInfo]


class MessageResponse(BaseModel):
    message: str


# ---------- Event Hall: Hall ----------
class EventHallItemCreateRequest(BaseModel):
    title: str                                  # Hall name
    category_tag: str | None = None
    description: str | None = None
    price: float = Field(..., ge=0)
    price_unit: str | None = "per event"
    image_url: str | None = None
    is_available: bool = True
    guest_capacity: int | None = Field(None, ge=0)  # Guest Capacity
    seating_capacity: int | None = Field(None, ge=0)  # Seating Capacity
    dining_capacity: int | None = Field(None, ge=0)  # Dining Capacity
    parking: str | None = None  # Parking Capacity
    ac_facility: Literal["Central AC", "Split AC", "Non-AC"] | None = None  # AC Facilities


class EventHallItemUpdateRequest(BaseModel):
    title: str | None = None
    category_tag: str | None = None
    description: str | None = None
    price: float | None = Field(None, ge=0)
    price_unit: str | None = None
    image_url: str | None = None
    is_available: bool | None = None
    guest_capacity: int | None = Field(None, ge=0)  # Guest Capacity
    seating_capacity: int | None = Field(None, ge=0)  # Seating Capacity
    dining_capacity: int | None = Field(None, ge=0)  # Dining Capacity
    parking: str | None = None  # Parking Capacity
    ac_facility: Literal["Central AC", "Split AC", "Non-AC"] | None = None  # AC Facilities


# ---------- Decoration: Package ----------
class DecorationItemCreateRequest(BaseModel):
    title: str                                  # Package name
    category_tag: str | None = None
    description: str | None = None
    price: float = Field(..., ge=0)
    price_unit: str | None = "per event"
    image_url: str | None = None
    is_available: bool = True
    decor_category: Literal["Stage Decoration", "Wedding Decoration", "Birthday Decoration", "Custom Package"] | None = None  # Decoration Category
    flower_type: str | None = None  # Floral / Material Style
    stage_size: str | None = None  # Stage Dimensions
    customizable: Literal["Customizable", "Fixed Package"] | None = None  # Custom Package Option


class DecorationItemUpdateRequest(BaseModel):
    title: str | None = None
    category_tag: str | None = None
    description: str | None = None
    price: float | None = Field(None, ge=0)
    price_unit: str | None = None
    image_url: str | None = None
    is_available: bool | None = None
    decor_category: Literal["Stage Decoration", "Wedding Decoration", "Birthday Decoration", "Custom Package"] | None = None  # Decoration Category
    flower_type: str | None = None  # Floral / Material Style
    stage_size: str | None = None  # Stage Dimensions
    customizable: Literal["Customizable", "Fixed Package"] | None = None  # Custom Package Option


# ---------- Wedding Dress: Dress ----------
class WeddingDressItemCreateRequest(BaseModel):
    title: str                                  # Dress name
    category_tag: str | None = None
    description: str | None = None
    price: float = Field(..., ge=0)
    price_unit: str | None = "rental / 3 days"
    image_url: str | None = None
    is_available: bool = True
    dress_category: Literal["Bridal Lehenga", "Wedding Saree", "Groom Sherwani", "Reception Gown"] | None = None  # Dress Category
    listing_type: Literal["Rental", "Purchase", "Rental & Purchase"] | None = None  # Rental / Purchase
    sizes: str | None = None  # Available Sizes
    stock_count: int | None = Field(None, ge=0)  # Stock Availability


class WeddingDressItemUpdateRequest(BaseModel):
    title: str | None = None
    category_tag: str | None = None
    description: str | None = None
    price: float | None = Field(None, ge=0)
    price_unit: str | None = None
    image_url: str | None = None
    is_available: bool | None = None
    dress_category: Literal["Bridal Lehenga", "Wedding Saree", "Groom Sherwani", "Reception Gown"] | None = None  # Dress Category
    listing_type: Literal["Rental", "Purchase", "Rental & Purchase"] | None = None  # Rental / Purchase
    sizes: str | None = None  # Available Sizes
    stock_count: int | None = Field(None, ge=0)  # Stock Availability


# ---------- Photography: Package ----------
class PhotographyItemCreateRequest(BaseModel):
    title: str                                  # Package name
    category_tag: str | None = None
    description: str | None = None
    price: float = Field(..., ge=0)
    price_unit: str | None = "per event"
    image_url: str | None = None
    is_available: bool = True
    package_type: Literal["Wedding Photography", "Pre-Wedding Photography", "Album Package", "Video & Drone Package"] | None = None  # Package Type
    crew_size: str | None = None  # Crew Members
    deliverables: str | None = None  # Deliverables


class PhotographyItemUpdateRequest(BaseModel):
    title: str | None = None
    category_tag: str | None = None
    description: str | None = None
    price: float | None = Field(None, ge=0)
    price_unit: str | None = None
    image_url: str | None = None
    is_available: bool | None = None
    package_type: Literal["Wedding Photography", "Pre-Wedding Photography", "Album Package", "Video & Drone Package"] | None = None  # Package Type
    crew_size: str | None = None  # Crew Members
    deliverables: str | None = None  # Deliverables


# ---------- Tourism: Tour Package ----------
class TourismItemCreateRequest(BaseModel):
    title: str                                  # Tour Package name
    category_tag: str | None = None
    description: str | None = None
    price: float = Field(..., ge=0)
    price_unit: str | None = "per event"
    image_url: str | None = None
    is_available: bool = True
    destination: str | None = None  # Destination
    days_count: str | None = None  # Number of Days
    travel_included: str | None = None  # Travel & Stay Included


class TourismItemUpdateRequest(BaseModel):
    title: str | None = None
    category_tag: str | None = None
    description: str | None = None
    price: float | None = Field(None, ge=0)
    price_unit: str | None = None
    image_url: str | None = None
    is_available: bool | None = None
    destination: str | None = None  # Destination
    days_count: str | None = None  # Number of Days
    travel_included: str | None = None  # Travel & Stay Included


# ---------- DJ & Music: Package ----------
class DjMusicItemCreateRequest(BaseModel):
    title: str                                  # Package name
    category_tag: str | None = None
    description: str | None = None
    price: float = Field(..., ge=0)
    price_unit: str | None = "per event"
    image_url: str | None = None
    is_available: bool = True
    sound_power: str | None = None  # Sound System Specs
    lighting: str | None = None  # Lighting Setup
    event_types: str | None = None  # Event Types


class DjMusicItemUpdateRequest(BaseModel):
    title: str | None = None
    category_tag: str | None = None
    description: str | None = None
    price: float | None = Field(None, ge=0)
    price_unit: str | None = None
    image_url: str | None = None
    is_available: bool | None = None
    sound_power: str | None = None  # Sound System Specs
    lighting: str | None = None  # Lighting Setup
    event_types: str | None = None  # Event Types


# ---------- Priest: Ritual Service ----------
class PriestItemCreateRequest(BaseModel):
    title: str                                  # Ritual Service name
    category_tag: str | None = None
    description: str | None = None
    price: float = Field(..., ge=0)
    price_unit: str | None = "per event"
    image_url: str | None = None
    is_available: bool = True
    pooja_type: Literal["Wedding Ritual", "Engagement Ceremony", "Homam & Pooja", "Grihapravesam"] | None = None  # Pooja / Ritual Type
    service_locations: str | None = None  # Service Locations
    duration: str | None = None  # Ritual Duration


class PriestItemUpdateRequest(BaseModel):
    title: str | None = None
    category_tag: str | None = None
    description: str | None = None
    price: float | None = Field(None, ge=0)
    price_unit: str | None = None
    image_url: str | None = None
    is_available: bool | None = None
    pooja_type: Literal["Wedding Ritual", "Engagement Ceremony", "Homam & Pooja", "Grihapravesam"] | None = None  # Pooja / Ritual Type
    service_locations: str | None = None  # Service Locations
    duration: str | None = None  # Ritual Duration


# ---------- Bridal Makeup: Package ----------
class BridalMakeupItemCreateRequest(BaseModel):
    title: str                                  # Package name
    category_tag: str | None = None
    description: str | None = None
    price: float = Field(..., ge=0)
    price_unit: str | None = "per event"
    image_url: str | None = None
    is_available: bool = True
    makeup_type: Literal["Bridal Makeup", "Reception Makeup", "Trial Makeup", "Party & Bridesmaid"] | None = None  # Makeup Category
    technique: str | None = None  # Technique & Brands
    inclusions: str | None = None  # Inclusions


class BridalMakeupItemUpdateRequest(BaseModel):
    title: str | None = None
    category_tag: str | None = None
    description: str | None = None
    price: float | None = Field(None, ge=0)
    price_unit: str | None = None
    image_url: str | None = None
    is_available: bool | None = None
    makeup_type: Literal["Bridal Makeup", "Reception Makeup", "Trial Makeup", "Party & Bridesmaid"] | None = None  # Makeup Category
    technique: str | None = None  # Technique & Brands
    inclusions: str | None = None  # Inclusions


# ---------- Catering: Menu Package ----------
class CateringItemCreateRequest(BaseModel):
    title: str                                  # Menu Package name
    category_tag: str | None = None
    description: str | None = None
    price: float = Field(..., ge=0)
    price_unit: str | None = "per plate"
    image_url: str | None = None
    is_available: bool = True
    diet_type: Literal["Pure Veg", "Non-Veg", "Veg & Non-Veg Combo"] | None = None  # Package Type (Veg / Non-Veg)
    min_guests: int | None = Field(None, ge=0)  # Minimum Guests
    max_guests: int | None = Field(None, ge=0)  # Maximum Guests
    menu_items: str | None = None  # Included Menu Highlights


class CateringItemUpdateRequest(BaseModel):
    title: str | None = None
    category_tag: str | None = None
    description: str | None = None
    price: float | None = Field(None, ge=0)
    price_unit: str | None = None
    image_url: str | None = None
    is_available: bool | None = None
    diet_type: Literal["Pure Veg", "Non-Veg", "Veg & Non-Veg Combo"] | None = None  # Package Type (Veg / Non-Veg)
    min_guests: int | None = Field(None, ge=0)  # Minimum Guests
    max_guests: int | None = Field(None, ge=0)  # Maximum Guests
    menu_items: str | None = None  # Included Menu Highlights


# ---------- Mehendi: Design Package ----------
class MehendiItemCreateRequest(BaseModel):
    title: str                                  # Design Package name
    category_tag: str | None = None
    description: str | None = None
    price: float = Field(..., ge=0)
    price_unit: str | None = "per event"
    image_url: str | None = None
    is_available: bool = True
    mehendi_style: Literal["Bridal Mehendi", "Traditional Mehendi", "Arabic Mehendi", "Guest Group Package"] | None = None  # Mehendi Style
    coverage: str | None = None  # Hand & Feet Coverage
    time_required: str | None = None  # Time Required


class MehendiItemUpdateRequest(BaseModel):
    title: str | None = None
    category_tag: str | None = None
    description: str | None = None
    price: float | None = Field(None, ge=0)
    price_unit: str | None = None
    image_url: str | None = None
    is_available: bool | None = None
    mehendi_style: Literal["Bridal Mehendi", "Traditional Mehendi", "Arabic Mehendi", "Guest Group Package"] | None = None  # Mehendi Style
    coverage: str | None = None  # Hand & Feet Coverage
    time_required: str | None = None  # Time Required


# ---------- Accommodation: Room Category ----------
class AccommodationItemCreateRequest(BaseModel):
    title: str                                  # Room Category name
    category_tag: str | None = None
    description: str | None = None
    price: float = Field(..., ge=0)
    price_unit: str | None = "per night"
    image_url: str | None = None
    is_available: bool = True
    room_count: int | None = Field(None, ge=0)  # Number of Rooms
    guest_capacity: str | None = None  # Guest Capacity per Room
    check_in_out: str | None = None  # Check-in / Check-out


class AccommodationItemUpdateRequest(BaseModel):
    title: str | None = None
    category_tag: str | None = None
    description: str | None = None
    price: float | None = Field(None, ge=0)
    price_unit: str | None = None
    image_url: str | None = None
    is_available: bool | None = None
    room_count: int | None = Field(None, ge=0)  # Number of Rooms
    guest_capacity: str | None = None  # Guest Capacity per Room
    check_in_out: str | None = None  # Check-in / Check-out


# ---------- Chef: Chef Service ----------
class ChefItemCreateRequest(BaseModel):
    title: str                                  # Chef Service name
    category_tag: str | None = None
    description: str | None = None
    price: float = Field(..., ge=0)
    price_unit: str | None = "per event"
    image_url: str | None = None
    is_available: bool = True
    specialization: str | None = None  # Chef Specialization
    menu_type: Literal["Pure Veg", "Non-Veg", "Both Veg & Non-Veg"] | None = None  # Menu Type
    guest_range: str | None = None  # Cooking Capacity


class ChefItemUpdateRequest(BaseModel):
    title: str | None = None
    category_tag: str | None = None
    description: str | None = None
    price: float | None = Field(None, ge=0)
    price_unit: str | None = None
    image_url: str | None = None
    is_available: bool | None = None
    specialization: str | None = None  # Chef Specialization
    menu_type: Literal["Pure Veg", "Non-Veg", "Both Veg & Non-Veg"] | None = None  # Menu Type
    guest_range: str | None = None  # Cooking Capacity


# ---------- Rental Jewells: Jewellery Set ----------
class RentalJewellsItemCreateRequest(BaseModel):
    title: str                                  # Jewellery Set name
    category_tag: str | None = None
    description: str | None = None
    price: float = Field(..., ge=0)
    price_unit: str | None = "rental / 3 days"
    image_url: str | None = None
    is_available: bool = True
    jewel_category: Literal["Temple Bridal Set", "Kundan & Polki", "AD Diamond Set", "Antique Gold Plated"] | None = None  # Jewellery Category
    security_deposit: int | None = Field(None, ge=0)  # Security Deposit (₹)
    pieces_included: str | None = None  # Pieces Included


class RentalJewellsItemUpdateRequest(BaseModel):
    title: str | None = None
    category_tag: str | None = None
    description: str | None = None
    price: float | None = Field(None, ge=0)
    price_unit: str | None = None
    image_url: str | None = None
    is_available: bool | None = None
    jewel_category: Literal["Temple Bridal Set", "Kundan & Polki", "AD Diamond Set", "Antique Gold Plated"] | None = None  # Jewellery Category
    security_deposit: int | None = Field(None, ge=0)  # Security Deposit (₹)
    pieces_included: str | None = None  # Pieces Included


# ---------- Transports: Vehicle ----------
class TransportItemCreateRequest(BaseModel):
    title: str                                  # Vehicle name
    category_tag: str | None = None
    description: str | None = None
    price: float = Field(..., ge=0)
    price_unit: str | None = "per event"
    image_url: str | None = None
    is_available: bool = True
    vehicle_category: Literal["Luxury Bridal Car", "SUV / Sedan", "Tempo Traveller", "AC Luxury Bus"] | None = None  # Vehicle Category
    seating_capacity: str | None = None  # Seating Capacity
    driver_status: Literal["Driver Included", "Self Drive"] | None = None  # Driver Availability
    pickup_locations: str | None = None  # Pickup Locations


class TransportItemUpdateRequest(BaseModel):
    title: str | None = None
    category_tag: str | None = None
    description: str | None = None
    price: float | None = Field(None, ge=0)
    price_unit: str | None = None
    image_url: str | None = None
    is_available: bool | None = None
    vehicle_category: Literal["Luxury Bridal Car", "SUV / Sedan", "Tempo Traveller", "AC Luxury Bus"] | None = None  # Vehicle Category
    seating_capacity: str | None = None  # Seating Capacity
    driver_status: Literal["Driver Included", "Self Drive"] | None = None  # Driver Availability
    pickup_locations: str | None = None  # Pickup Locations


# ---------- Service Provider: Service ----------
class HouseholdServiceItemCreateRequest(BaseModel):
    title: str                                  # Service name
    category_tag: str | None = None
    description: str | None = None
    price: float = Field(..., ge=0)
    price_unit: str | None = "per event"
    image_url: str | None = None
    is_available: bool = True
    service_category: Literal["Venue Housekeeping", "Home Deep Cleaning", "Valet & Parking Crew", "Event Security Guards"] | None = None  # Service Category
    service_areas: str | None = None  # Service Areas
    crew_included: str | None = None  # Staff Count & Shift


class HouseholdServiceItemUpdateRequest(BaseModel):
    title: str | None = None
    category_tag: str | None = None
    description: str | None = None
    price: float | None = Field(None, ge=0)
    price_unit: str | None = None
    image_url: str | None = None
    is_available: bool | None = None
    service_category: Literal["Venue Housekeeping", "Home Deep Cleaning", "Valet & Parking Crew", "Event Security Guards"] | None = None  # Service Category
    service_areas: str | None = None  # Service Areas
    crew_included: str | None = None  # Staff Count & Shift


# ---------- Card Printing: Card Design ----------
class CardPrintingItemCreateRequest(BaseModel):
    title: str                                  # Card Design name
    category_tag: str | None = None
    description: str | None = None
    price: float = Field(..., ge=0)
    price_unit: str | None = "per card"
    image_url: str | None = None
    is_available: bool = True
    card_category: Literal["Boxed Invitation", "Laser Cut Card", "Royal Scroll Invite", "Traditional Foil Card"] | None = None  # Card Category
    quantity_options: str | None = None  # Quantity Options
    custom_option: str | None = None  # Custom Design Support


class CardPrintingItemUpdateRequest(BaseModel):
    title: str | None = None
    category_tag: str | None = None
    description: str | None = None
    price: float | None = Field(None, ge=0)
    price_unit: str | None = None
    image_url: str | None = None
    is_available: bool | None = None
    card_category: Literal["Boxed Invitation", "Laser Cut Card", "Royal Scroll Invite", "Traditional Foil Card"] | None = None  # Card Category
    quantity_options: str | None = None  # Quantity Options
    custom_option: str | None = None  # Custom Design Support


# ---------- Event Management: Event Package ----------
class EventManagementItemCreateRequest(BaseModel):
    title: str                                  # Event Package name
    category_tag: str | None = None
    description: str | None = None
    price: float = Field(..., ge=0)
    price_unit: str | None = "per event"
    image_url: str | None = None
    is_available: bool = True
    event_vertical: Literal["Wedding Management", "Birthday Management", "Corporate Events", "Destination Wedding"] | None = None  # Event Management Type
    planning_scope: str | None = None  # Event Planning Details
    coordinator_count: str | None = None  # On-Site Coordinators


class EventManagementItemUpdateRequest(BaseModel):
    title: str | None = None
    category_tag: str | None = None
    description: str | None = None
    price: float | None = Field(None, ge=0)
    price_unit: str | None = None
    image_url: str | None = None
    is_available: bool | None = None
    event_vertical: Literal["Wedding Management", "Birthday Management", "Corporate Events", "Destination Wedding"] | None = None  # Event Management Type
    planning_scope: str | None = None  # Event Planning Details
    coordinator_count: str | None = None  # On-Site Coordinators


# ---------- Boutiuqe: Outfit ----------
class BoutiqueItemCreateRequest(BaseModel):
    title: str                                  # Outfit name
    category_tag: str | None = None
    description: str | None = None
    price: float = Field(..., ge=0)
    price_unit: str | None = "per event"
    image_url: str | None = None
    is_available: bool = True
    clothing_category: Literal["Bridal Aari Blouse", "Designer Anarkali", "Ethnic Co-Ord Set", "Twinning Outfits"] | None = None  # Clothing Category
    sizes: str | None = None  # Available Sizes
    stock_status: str | None = None  # Stock Availability


class BoutiqueItemUpdateRequest(BaseModel):
    title: str | None = None
    category_tag: str | None = None
    description: str | None = None
    price: float | None = Field(None, ge=0)
    price_unit: str | None = None
    image_url: str | None = None
    is_available: bool | None = None
    clothing_category: Literal["Bridal Aari Blouse", "Designer Anarkali", "Ethnic Co-Ord Set", "Twinning Outfits"] | None = None  # Clothing Category
    sizes: str | None = None  # Available Sizes
    stock_status: str | None = None  # Stock Availability


# ---------- Hotels & Rooms: Room Type ----------
class HotelItemCreateRequest(BaseModel):
    title: str                                  # Room Type name
    category_tag: str | None = None
    description: str | None = None
    price: float = Field(..., ge=0)
    price_unit: str | None = "per night"
    image_url: str | None = None
    is_available: bool = True
    room_type: Literal["Executive Deluxe Room", "Honeymoon Luxury Suite", "Twin Guest Room", "Presidential Suite"] | None = None  # Room Type
    facilities: str | None = None  # Room Facilities
    available_rooms: int | None = Field(None, ge=0)  # Rooms Available


class HotelItemUpdateRequest(BaseModel):
    title: str | None = None
    category_tag: str | None = None
    description: str | None = None
    price: float | None = Field(None, ge=0)
    price_unit: str | None = None
    image_url: str | None = None
    is_available: bool | None = None
    room_type: Literal["Executive Deluxe Room", "Honeymoon Luxury Suite", "Twin Guest Room", "Presidential Suite"] | None = None  # Room Type
    facilities: str | None = None  # Room Facilities
    available_rooms: int | None = Field(None, ge=0)  # Rooms Available


# ---------- Wholesale: Wholesale Item ----------
class WholesaleItemCreateRequest(BaseModel):
    title: str                                  # Wholesale Item name
    category_tag: str | None = None
    description: str | None = None
    price: float = Field(..., ge=0)
    price_unit: str | None = "per piece"
    image_url: str | None = None
    is_available: bool = True
    product_category: Literal["Wedding Textiles", "Brass & Pooja Bulk", "Decor Fabrics & Props", "Event Packaging"] | None = None  # Wholesale Category
    moq: int | None = Field(None, ge=0)  # Minimum Order Quantity (MOQ)
    stock_units: str | None = None  # Stock Availability


class WholesaleItemUpdateRequest(BaseModel):
    title: str | None = None
    category_tag: str | None = None
    description: str | None = None
    price: float | None = Field(None, ge=0)
    price_unit: str | None = None
    image_url: str | None = None
    is_available: bool | None = None
    product_category: Literal["Wedding Textiles", "Brass & Pooja Bulk", "Decor Fabrics & Props", "Event Packaging"] | None = None  # Wholesale Category
    moq: int | None = Field(None, ge=0)  # Minimum Order Quantity (MOQ)
    stock_units: str | None = None  # Stock Availability


# ---------- Return Gift: Gift Item ----------
class ReturnGiftItemCreateRequest(BaseModel):
    title: str                                  # Gift Item name
    category_tag: str | None = None
    description: str | None = None
    price: float = Field(..., ge=0)
    price_unit: str | None = "per piece"
    image_url: str | None = None
    is_available: bool = True
    gift_category: Literal["Thamboolam Bag Set", "German Silver Bowl", "Dry Fruit Hamper", "Eco Plant / Seed Kit"] | None = None  # Gift Category
    customization: str | None = None  # Customization Options
    min_quantity: int | None = Field(None, ge=0)  # Minimum Order Quantity


class ReturnGiftItemUpdateRequest(BaseModel):
    title: str | None = None
    category_tag: str | None = None
    description: str | None = None
    price: float | None = Field(None, ge=0)
    price_unit: str | None = None
    image_url: str | None = None
    is_available: bool | None = None
    gift_category: Literal["Thamboolam Bag Set", "German Silver Bowl", "Dry Fruit Hamper", "Eco Plant / Seed Kit"] | None = None  # Gift Category
    customization: str | None = None  # Customization Options
    min_quantity: int | None = Field(None, ge=0)  # Minimum Order Quantity


# ---------- Food: Food Package ----------
class FoodItemCreateRequest(BaseModel):
    title: str                                  # Food Package name
    category_tag: str | None = None
    description: str | None = None
    price: float = Field(..., ge=0)
    price_unit: str | None = "per plate"
    image_url: str | None = None
    is_available: bool = True
    food_category: Literal["Vegetarian Package", "Non-Vegetarian Package", "Snacks & Beverages", "Traditional Food"] | None = None  # Food Category
    diet_label: Literal["Pure Veg", "Non-Veg", "Both"] | None = None  # Veg / Non-Veg
    items_included: str | None = None  # Food Items Included


class FoodItemUpdateRequest(BaseModel):
    title: str | None = None
    category_tag: str | None = None
    description: str | None = None
    price: float | None = Field(None, ge=0)
    price_unit: str | None = None
    image_url: str | None = None
    is_available: bool | None = None
    food_category: Literal["Vegetarian Package", "Non-Vegetarian Package", "Snacks & Beverages", "Traditional Food"] | None = None  # Food Category
    diet_label: Literal["Pure Veg", "Non-Veg", "Both"] | None = None  # Veg / Non-Veg
    items_included: str | None = None  # Food Items Included


# Category -> item fields (for GET /vendor/items/fields)
ITEM_FIELDS = {
    "Event Hall": {
        "singular": "Hall",
        "plural": "Event Halls",
        "default_price_unit": "per event",
        "fields": [
            {"key": "guest_capacity", "label": "Guest Capacity", "hint": "e.g., 1000 Guests", "type": "number", "options": None},
            {"key": "seating_capacity", "label": "Seating Capacity", "hint": "e.g., 750 Chairs", "type": "number", "options": None},
            {"key": "dining_capacity", "label": "Dining Capacity", "hint": "e.g., 400 Seats", "type": "number", "options": None},
            {"key": "parking", "label": "Parking Capacity", "hint": "e.g., 80 Cars / 150 Bikes", "type": "text", "options": None},
            {"key": "ac_facility", "label": "AC Facilities", "hint": "e.g., Central AC / Non-AC", "type": "dropdown", "options": ['Central AC', 'Split AC', 'Non-AC']},
        ],
    },
    "Decoration": {
        "singular": "Package",
        "plural": "Decoration Packages",
        "default_price_unit": "per event",
        "fields": [
            {"key": "decor_category", "label": "Decoration Category", "hint": "Stage / Wedding / Birthday / Custom", "type": "dropdown", "options": ['Stage Decoration', 'Wedding Decoration', 'Birthday Decoration', 'Custom Package']},
            {"key": "flower_type", "label": "Floral / Material Style", "hint": "e.g., Fresh Roses & Jasmine", "type": "text", "options": None},
            {"key": "stage_size", "label": "Stage Dimensions", "hint": "e.g., 24ft x 12ft", "type": "text", "options": None},
            {"key": "customizable", "label": "Custom Package Option", "hint": "Yes / No", "type": "dropdown", "options": ['Customizable', 'Fixed Package']},
        ],
    },
    "Wedding Dress": {
        "singular": "Dress",
        "plural": "Dresses & Bridal Wear",
        "default_price_unit": "rental / 3 days",
        "fields": [
            {"key": "dress_category", "label": "Dress Category", "hint": "Bridal Lehenga / Saree / Sherwani", "type": "dropdown", "options": ['Bridal Lehenga', 'Wedding Saree', 'Groom Sherwani', 'Reception Gown']},
            {"key": "listing_type", "label": "Rental / Purchase", "hint": "Rental / Purchase / Both", "type": "dropdown", "options": ['Rental', 'Purchase', 'Rental & Purchase']},
            {"key": "sizes", "label": "Available Sizes", "hint": "e.g., S, M, L, XL", "type": "text", "options": None},
            {"key": "stock_count", "label": "Stock Availability", "hint": "e.g., 5 pieces in stock", "type": "number", "options": None},
        ],
    },
    "Photography": {
        "singular": "Package",
        "plural": "Photo & Video Packages",
        "default_price_unit": "per event",
        "fields": [
            {"key": "package_type", "label": "Package Type", "hint": "Wedding / Pre-Wedding / Album / Video", "type": "dropdown", "options": ['Wedding Photography', 'Pre-Wedding Photography', 'Album Package', 'Video & Drone Package']},
            {"key": "crew_size", "label": "Crew Members", "hint": "e.g., 2 Candid + 2 Cinematographers", "type": "text", "options": None},
            {"key": "deliverables", "label": "Deliverables", "hint": "e.g., 500 Edited Photos + 4K Film + 2 Albums", "type": "text", "options": None},
        ],
    },
    "Tourism": {
        "singular": "Tour Package",
        "plural": "Tour & Travel Packages",
        "default_price_unit": "per event",
        "fields": [
            {"key": "destination", "label": "Destination", "hint": "e.g., Munnar & Alleppey", "type": "text", "options": None},
            {"key": "days_count", "label": "Number of Days", "hint": "e.g., 4 Days / 3 Nights", "type": "text", "options": None},
            {"key": "travel_included", "label": "Travel & Stay Included", "hint": "e.g., AC Innova + 4-Star Resort", "type": "text", "options": None},
        ],
    },
    "DJ & Music": {
        "singular": "Package",
        "plural": "DJ & Sound Packages",
        "default_price_unit": "per event",
        "fields": [
            {"key": "sound_power", "label": "Sound System Specs", "hint": "e.g., 8000W JBL Line Array + Dual Sub", "type": "text", "options": None},
            {"key": "lighting", "label": "Lighting Setup", "hint": "e.g., 12 Moving Heads + LED Par + Laser", "type": "text", "options": None},
            {"key": "event_types", "label": "Event Types", "hint": "e.g., Sangeet, Reception, Birthday", "type": "text", "options": None},
        ],
    },
    "Priest": {
        "singular": "Ritual Service",
        "plural": "Ritual & Pooja Services",
        "default_price_unit": "per event",
        "fields": [
            {"key": "pooja_type", "label": "Pooja / Ritual Type", "hint": "Wedding / Homam / Grihapravesam", "type": "dropdown", "options": ['Wedding Ritual', 'Engagement Ceremony', 'Homam & Pooja', 'Grihapravesam']},
            {"key": "service_locations", "label": "Service Locations", "hint": "e.g., Chennai, Chengalpattu, Outstation", "type": "text", "options": None},
            {"key": "duration", "label": "Ritual Duration", "hint": "e.g., 3 Hours", "type": "text", "options": None},
        ],
    },
    "Bridal Makeup": {
        "singular": "Package",
        "plural": "Makeup Packages",
        "default_price_unit": "per event",
        "fields": [
            {"key": "makeup_type", "label": "Makeup Category", "hint": "Bridal / Reception / Trial / Engagement", "type": "dropdown", "options": ['Bridal Makeup', 'Reception Makeup', 'Trial Makeup', 'Party & Bridesmaid']},
            {"key": "technique", "label": "Technique & Brands", "hint": "e.g., Airbrush HD (MAC / NARS)", "type": "text", "options": None},
            {"key": "inclusions", "label": "Inclusions", "hint": "e.g., Hairdo + Lashes + Saree Draping", "type": "text", "options": None},
        ],
    },
    "Catering": {
        "singular": "Menu Package",
        "plural": "Catering Menu Packages",
        "default_price_unit": "per plate",
        "fields": [
            {"key": "diet_type", "label": "Package Type (Veg / Non-Veg)", "hint": "Pure Veg / Non-Veg / Both", "type": "dropdown", "options": ['Pure Veg', 'Non-Veg', 'Veg & Non-Veg Combo']},
            {"key": "min_guests", "label": "Minimum Guests", "hint": "e.g., 100", "type": "number", "options": None},
            {"key": "max_guests", "label": "Maximum Guests", "hint": "e.g., 2000", "type": "number", "options": None},
            {"key": "menu_items", "label": "Included Menu Highlights", "hint": "e.g., 3 Sweets, 4 Curries, Welcome Drink", "type": "text", "options": None},
        ],
    },
    "Mehendi": {
        "singular": "Design Package",
        "plural": "Mehendi Designs & Packages",
        "default_price_unit": "per event",
        "fields": [
            {"key": "mehendi_style", "label": "Mehendi Style", "hint": "Bridal / Traditional / Arabic", "type": "dropdown", "options": ['Bridal Mehendi', 'Traditional Mehendi', 'Arabic Mehendi', 'Guest Group Package']},
            {"key": "coverage", "label": "Hand & Feet Coverage", "hint": "e.g., Full Elbow + Feet Ankles", "type": "text", "options": None},
            {"key": "time_required", "label": "Time Required", "hint": "e.g., 4 Hours", "type": "text", "options": None},
        ],
    },
    "Accommodation": {
        "singular": "Room Category",
        "plural": "Rooms & Guest Stays",
        "default_price_unit": "per night",
        "fields": [
            {"key": "room_count", "label": "Number of Rooms", "hint": "e.g., 10 Rooms", "type": "number", "options": None},
            {"key": "guest_capacity", "label": "Guest Capacity per Room", "hint": "e.g., 3 Adults + 1 Child", "type": "text", "options": None},
            {"key": "check_in_out", "label": "Check-in / Check-out", "hint": "e.g., 12:00 PM / 11:00 AM", "type": "text", "options": None},
        ],
    },
    "Chef": {
        "singular": "Chef Service",
        "plural": "Chef Specializations",
        "default_price_unit": "per event",
        "fields": [
            {"key": "specialization", "label": "Chef Specialization", "hint": "e.g., Traditional South Indian / North Indian", "type": "text", "options": None},
            {"key": "menu_type", "label": "Menu Type", "hint": "Veg / Non-Veg / Both", "type": "dropdown", "options": ['Pure Veg', 'Non-Veg', 'Both Veg & Non-Veg']},
            {"key": "guest_range", "label": "Cooking Capacity", "hint": "e.g., Up to 800 Guests", "type": "text", "options": None},
        ],
    },
    "Rental Jewells": {
        "singular": "Jewellery Set",
        "plural": "Jewellery Products",
        "default_price_unit": "rental / 3 days",
        "fields": [
            {"key": "jewel_category", "label": "Jewellery Category", "hint": "Temple / Kundan / AD Diamond / Antique", "type": "dropdown", "options": ['Temple Bridal Set', 'Kundan & Polki', 'AD Diamond Set', 'Antique Gold Plated']},
            {"key": "security_deposit", "label": "Security Deposit (\u20b9)", "hint": "e.g., ₹5,000 Refundable", "type": "number", "options": None},
            {"key": "pieces_included", "label": "Pieces Included", "hint": "e.g., Haram, Choker, Jhumkas, Netti Chutti", "type": "text", "options": None},
        ],
    },
    "Transports": {
        "singular": "Vehicle",
        "plural": "Vehicles & Fleet",
        "default_price_unit": "per event",
        "fields": [
            {"key": "vehicle_category", "label": "Vehicle Category", "hint": "Luxury Car / SUV / Tempo Traveller / Bus", "type": "dropdown", "options": ['Luxury Bridal Car', 'SUV / Sedan', 'Tempo Traveller', 'AC Luxury Bus']},
            {"key": "seating_capacity", "label": "Seating Capacity", "hint": "e.g., 4+1 or 21 Seater", "type": "text", "options": None},
            {"key": "driver_status", "label": "Driver Availability", "hint": "Included / Optional", "type": "dropdown", "options": ['Driver Included', 'Self Drive']},
            {"key": "pickup_locations", "label": "Pickup Locations", "hint": "e.g., Coimbatore, Pollachi, Tiruppur", "type": "text", "options": None},
        ],
    },
    "Service Provider": {
        "singular": "Service",
        "plural": "Event & Home Services",
        "default_price_unit": "per event",
        "fields": [
            {"key": "service_category", "label": "Service Category", "hint": "Housekeeping / Deep Clean / Valet / Security", "type": "dropdown", "options": ['Venue Housekeeping', 'Home Deep Cleaning', 'Valet & Parking Crew', 'Event Security Guards']},
            {"key": "service_areas", "label": "Service Areas", "hint": "e.g., Chennai & Kanchipuram", "type": "text", "options": None},
            {"key": "crew_included", "label": "Staff Count & Shift", "hint": "e.g., 6 Staff / 10-Hour Shift", "type": "text", "options": None},
        ],
    },
    "Card Printing": {
        "singular": "Card Design",
        "plural": "Invitation Card Designs",
        "default_price_unit": "per card",
        "fields": [
            {"key": "card_category", "label": "Card Category", "hint": "Boxed / Laser Cut / Scroll / Traditional", "type": "dropdown", "options": ['Boxed Invitation', 'Laser Cut Card', 'Royal Scroll Invite', 'Traditional Foil Card']},
            {"key": "quantity_options", "label": "Quantity Options", "hint": "e.g., Min 100 Cards (Slabs: 100, 300, 500)", "type": "text", "options": None},
            {"key": "custom_option", "label": "Custom Design Support", "hint": "Custom Text + Foil Color", "type": "text", "options": None},
        ],
    },
    "Event Management": {
        "singular": "Event Package",
        "plural": "Event Planning Packages",
        "default_price_unit": "per event",
        "fields": [
            {"key": "event_vertical", "label": "Event Management Type", "hint": "Wedding / Birthday / Corporate", "type": "dropdown", "options": ['Wedding Management', 'Birthday Management', 'Corporate Events', 'Destination Wedding']},
            {"key": "planning_scope", "label": "Event Planning Details", "hint": "e.g., Decor + Catering + Logistics + MC", "type": "text", "options": None},
            {"key": "coordinator_count", "label": "On-Site Coordinators", "hint": "e.g., 8 Coordinators", "type": "text", "options": None},
        ],
    },
    "Boutiuqe": {
        "singular": "Outfit",
        "plural": "Clothing Products",
        "default_price_unit": "per event",
        "fields": [
            {"key": "clothing_category", "label": "Clothing Category", "hint": "Bridal Blouse / Anarkali / Ethnic Set", "type": "dropdown", "options": ['Bridal Aari Blouse', 'Designer Anarkali', 'Ethnic Co-Ord Set', 'Twinning Outfits']},
            {"key": "sizes", "label": "Available Sizes", "hint": "e.g., S, M, L, XL, Custom", "type": "text", "options": None},
            {"key": "stock_status", "label": "Stock Availability", "hint": "e.g., 12 In Stock / Made to Order", "type": "text", "options": None},
        ],
    },
    "Hotels & Rooms": {
        "singular": "Room Type",
        "plural": "Hotel Rooms & Suites",
        "default_price_unit": "per night",
        "fields": [
            {"key": "room_type", "label": "Room Type", "hint": "Executive / Honeymoon Suite / Twin Deluxe", "type": "dropdown", "options": ['Executive Deluxe Room', 'Honeymoon Luxury Suite', 'Twin Guest Room', 'Presidential Suite']},
            {"key": "facilities", "label": "Room Facilities", "hint": "e.g., AC, Wi-Fi, Breakfast, Mini-Bar", "type": "text", "options": None},
            {"key": "available_rooms", "label": "Rooms Available", "hint": "e.g., 15 Rooms", "type": "number", "options": None},
        ],
    },
    "Wholesale": {
        "singular": "Wholesale Item",
        "plural": "Wholesale Products",
        "default_price_unit": "per piece",
        "fields": [
            {"key": "product_category", "label": "Wholesale Category", "hint": "Textiles / Brassware / Decor / Packaging", "type": "dropdown", "options": ['Wedding Textiles', 'Brass & Pooja Bulk', 'Decor Fabrics & Props', 'Event Packaging']},
            {"key": "moq", "label": "Minimum Order Quantity (MOQ)", "hint": "e.g., 50 Units", "type": "number", "options": None},
            {"key": "stock_units", "label": "Stock Availability", "hint": "e.g., 1,200 Units in Warehouse", "type": "text", "options": None},
        ],
    },
    "Return Gift": {
        "singular": "Gift Item",
        "plural": "Return Gift Collections",
        "default_price_unit": "per piece",
        "fields": [
            {"key": "gift_category", "label": "Gift Category", "hint": "Thamboolam / Silverware / Dry Fruit / Eco Gift", "type": "dropdown", "options": ['Thamboolam Bag Set', 'German Silver Bowl', 'Dry Fruit Hamper', 'Eco Plant / Seed Kit']},
            {"key": "customization", "label": "Customization Options", "hint": "e.g., Couple Name Tag + Custom Box", "type": "text", "options": None},
            {"key": "min_quantity", "label": "Minimum Order Quantity", "hint": "e.g., 50 Pieces", "type": "number", "options": None},
        ],
    },
    "Food": {
        "singular": "Food Package",
        "plural": "Food Items & Packages",
        "default_price_unit": "per plate",
        "fields": [
            {"key": "food_category", "label": "Food Category", "hint": "Vegetarian / Non-Veg / Snacks & Beverages / Traditional", "type": "dropdown", "options": ['Vegetarian Package', 'Non-Vegetarian Package', 'Snacks & Beverages', 'Traditional Food']},
            {"key": "diet_label", "label": "Veg / Non-Veg", "hint": "Veg / Non-Veg", "type": "dropdown", "options": ['Pure Veg', 'Non-Veg', 'Both']},
            {"key": "items_included", "label": "Food Items Included", "hint": "e.g., Mini Tiffin + Filter Coffee + Sweet", "type": "text", "options": None},
        ],
    },
}