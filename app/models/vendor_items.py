from datetime import datetime

from sqlalchemy import Column, Integer, String, Text, Float, Boolean, DateTime, ForeignKey

from app.database import Base


# ==========================================================
# VENDOR ITEMS: ONE TABLE PER CATEGORY  (Products / Packages tab)
# Common columns in every table: title, category_tag, description,
# price, price_unit, image_url, is_available.
# Extra columns = the category fields in the app (itemFieldSpecs).
# ==========================================================


# ---------- Event Hall: Event Halls ----------
class EventHallItem(Base):
    __tablename__ = "event_hall_items"

    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)

    title = Column(String(200), nullable=False)
    category_tag = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    price = Column(Float, nullable=False, default=0)
    price_unit = Column(String(50), nullable=True)
    image_url = Column(String(500), nullable=True)
    is_available = Column(Boolean, default=True)

    guest_capacity = Column(Integer, nullable=True)  # Guest Capacity
    seating_capacity = Column(Integer, nullable=True)  # Seating Capacity
    dining_capacity = Column(Integer, nullable=True)  # Dining Capacity
    parking = Column(String(255), nullable=True)  # Parking Capacity
    ac_facility = Column(String(255), nullable=True)  # AC Facilities (Central AC / Split AC / Non-AC)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Decoration: Decoration Packages ----------
class DecorationItem(Base):
    __tablename__ = "decoration_items"

    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)

    title = Column(String(200), nullable=False)
    category_tag = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    price = Column(Float, nullable=False, default=0)
    price_unit = Column(String(50), nullable=True)
    image_url = Column(String(500), nullable=True)
    is_available = Column(Boolean, default=True)

    decor_category = Column(String(255), nullable=True)  # Decoration Category (Stage Decoration / Wedding Decoration / Birthday Decoration / Custom Package)
    flower_type = Column(String(255), nullable=True)  # Floral / Material Style
    stage_size = Column(String(255), nullable=True)  # Stage Dimensions
    customizable = Column(String(255), nullable=True)  # Custom Package Option (Customizable / Fixed Package)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Wedding Dress: Dresses & Bridal Wear ----------
class WeddingDressItem(Base):
    __tablename__ = "wedding_dress_items"

    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)

    title = Column(String(200), nullable=False)
    category_tag = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    price = Column(Float, nullable=False, default=0)
    price_unit = Column(String(50), nullable=True)
    image_url = Column(String(500), nullable=True)
    is_available = Column(Boolean, default=True)

    dress_category = Column(String(255), nullable=True)  # Dress Category (Bridal Lehenga / Wedding Saree / Groom Sherwani / Reception Gown)
    listing_type = Column(String(255), nullable=True)  # Rental / Purchase (Rental / Purchase / Rental & Purchase)
    sizes = Column(String(255), nullable=True)  # Available Sizes
    stock_count = Column(Integer, nullable=True)  # Stock Availability

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Photography: Photo & Video Packages ----------
class PhotographyItem(Base):
    __tablename__ = "photography_items"

    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)

    title = Column(String(200), nullable=False)
    category_tag = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    price = Column(Float, nullable=False, default=0)
    price_unit = Column(String(50), nullable=True)
    image_url = Column(String(500), nullable=True)
    is_available = Column(Boolean, default=True)

    package_type = Column(String(255), nullable=True)  # Package Type (Wedding Photography / Pre-Wedding Photography / Album Package / Video & Drone Package)
    crew_size = Column(String(255), nullable=True)  # Crew Members
    deliverables = Column(String(255), nullable=True)  # Deliverables

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Tourism: Tour & Travel Packages ----------
class TourismItem(Base):
    __tablename__ = "tourism_items"

    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)

    title = Column(String(200), nullable=False)
    category_tag = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    price = Column(Float, nullable=False, default=0)
    price_unit = Column(String(50), nullable=True)
    image_url = Column(String(500), nullable=True)
    is_available = Column(Boolean, default=True)

    destination = Column(String(255), nullable=True)  # Destination
    days_count = Column(String(255), nullable=True)  # Number of Days
    travel_included = Column(String(255), nullable=True)  # Travel & Stay Included

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- DJ & Music: DJ & Sound Packages ----------
class DjMusicItem(Base):
    __tablename__ = "dj_music_items"

    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)

    title = Column(String(200), nullable=False)
    category_tag = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    price = Column(Float, nullable=False, default=0)
    price_unit = Column(String(50), nullable=True)
    image_url = Column(String(500), nullable=True)
    is_available = Column(Boolean, default=True)

    sound_power = Column(String(255), nullable=True)  # Sound System Specs
    lighting = Column(String(255), nullable=True)  # Lighting Setup
    event_types = Column(String(255), nullable=True)  # Event Types

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Priest: Ritual & Pooja Services ----------
class PriestItem(Base):
    __tablename__ = "priest_items"

    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)

    title = Column(String(200), nullable=False)
    category_tag = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    price = Column(Float, nullable=False, default=0)
    price_unit = Column(String(50), nullable=True)
    image_url = Column(String(500), nullable=True)
    is_available = Column(Boolean, default=True)

    pooja_type = Column(String(255), nullable=True)  # Pooja / Ritual Type (Wedding Ritual / Engagement Ceremony / Homam & Pooja / Grihapravesam)
    service_locations = Column(String(255), nullable=True)  # Service Locations
    duration = Column(String(255), nullable=True)  # Ritual Duration

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Bridal Makeup: Makeup Packages ----------
class BridalMakeupItem(Base):
    __tablename__ = "bridal_makeup_items"

    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)

    title = Column(String(200), nullable=False)
    category_tag = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    price = Column(Float, nullable=False, default=0)
    price_unit = Column(String(50), nullable=True)
    image_url = Column(String(500), nullable=True)
    is_available = Column(Boolean, default=True)

    makeup_type = Column(String(255), nullable=True)  # Makeup Category (Bridal Makeup / Reception Makeup / Trial Makeup / Party & Bridesmaid)
    technique = Column(String(255), nullable=True)  # Technique & Brands
    inclusions = Column(String(255), nullable=True)  # Inclusions

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Catering: Catering Menu Packages ----------
class CateringItem(Base):
    __tablename__ = "catering_items"

    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)

    title = Column(String(200), nullable=False)
    category_tag = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    price = Column(Float, nullable=False, default=0)
    price_unit = Column(String(50), nullable=True)
    image_url = Column(String(500), nullable=True)
    is_available = Column(Boolean, default=True)

    diet_type = Column(String(255), nullable=True)  # Package Type (Veg / Non-Veg) (Pure Veg / Non-Veg / Veg & Non-Veg Combo)
    min_guests = Column(Integer, nullable=True)  # Minimum Guests
    max_guests = Column(Integer, nullable=True)  # Maximum Guests
    menu_items = Column(String(255), nullable=True)  # Included Menu Highlights

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Mehendi: Mehendi Designs & Packages ----------
class MehendiItem(Base):
    __tablename__ = "mehendi_items"

    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)

    title = Column(String(200), nullable=False)
    category_tag = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    price = Column(Float, nullable=False, default=0)
    price_unit = Column(String(50), nullable=True)
    image_url = Column(String(500), nullable=True)
    is_available = Column(Boolean, default=True)

    mehendi_style = Column(String(255), nullable=True)  # Mehendi Style (Bridal Mehendi / Traditional Mehendi / Arabic Mehendi / Guest Group Package)
    coverage = Column(String(255), nullable=True)  # Hand & Feet Coverage
    time_required = Column(String(255), nullable=True)  # Time Required

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Accommodation: Rooms & Guest Stays ----------
class AccommodationItem(Base):
    __tablename__ = "accommodation_items"

    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)

    title = Column(String(200), nullable=False)
    category_tag = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    price = Column(Float, nullable=False, default=0)
    price_unit = Column(String(50), nullable=True)
    image_url = Column(String(500), nullable=True)
    is_available = Column(Boolean, default=True)

    room_count = Column(Integer, nullable=True)  # Number of Rooms
    guest_capacity = Column(String(255), nullable=True)  # Guest Capacity per Room
    check_in_out = Column(String(255), nullable=True)  # Check-in / Check-out

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Chef: Chef Specializations ----------
class ChefItem(Base):
    __tablename__ = "chef_items"

    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)

    title = Column(String(200), nullable=False)
    category_tag = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    price = Column(Float, nullable=False, default=0)
    price_unit = Column(String(50), nullable=True)
    image_url = Column(String(500), nullable=True)
    is_available = Column(Boolean, default=True)

    specialization = Column(String(255), nullable=True)  # Chef Specialization
    menu_type = Column(String(255), nullable=True)  # Menu Type (Pure Veg / Non-Veg / Both Veg & Non-Veg)
    guest_range = Column(String(255), nullable=True)  # Cooking Capacity

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Rental Jewells: Jewellery Products ----------
class RentalJewellsItem(Base):
    __tablename__ = "rental_jewells_items"

    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)

    title = Column(String(200), nullable=False)
    category_tag = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    price = Column(Float, nullable=False, default=0)
    price_unit = Column(String(50), nullable=True)
    image_url = Column(String(500), nullable=True)
    is_available = Column(Boolean, default=True)

    jewel_category = Column(String(255), nullable=True)  # Jewellery Category (Temple Bridal Set / Kundan & Polki / AD Diamond Set / Antique Gold Plated)
    security_deposit = Column(Integer, nullable=True)  # Security Deposit (₹)
    pieces_included = Column(String(255), nullable=True)  # Pieces Included

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Transports: Vehicles & Fleet ----------
class TransportItem(Base):
    __tablename__ = "transport_items"

    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)

    title = Column(String(200), nullable=False)
    category_tag = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    price = Column(Float, nullable=False, default=0)
    price_unit = Column(String(50), nullable=True)
    image_url = Column(String(500), nullable=True)
    is_available = Column(Boolean, default=True)

    vehicle_category = Column(String(255), nullable=True)  # Vehicle Category (Luxury Bridal Car / SUV / Sedan / Tempo Traveller / AC Luxury Bus)
    seating_capacity = Column(String(255), nullable=True)  # Seating Capacity
    driver_status = Column(String(255), nullable=True)  # Driver Availability (Driver Included / Self Drive)
    pickup_locations = Column(String(255), nullable=True)  # Pickup Locations

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Service Provider: Event & Home Services ----------
class HouseholdServiceItem(Base):
    __tablename__ = "household_service_items"

    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)

    title = Column(String(200), nullable=False)
    category_tag = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    price = Column(Float, nullable=False, default=0)
    price_unit = Column(String(50), nullable=True)
    image_url = Column(String(500), nullable=True)
    is_available = Column(Boolean, default=True)

    service_category = Column(String(255), nullable=True)  # Service Category (Venue Housekeeping / Home Deep Cleaning / Valet & Parking Crew / Event Security Guards)
    service_areas = Column(String(255), nullable=True)  # Service Areas
    crew_included = Column(String(255), nullable=True)  # Staff Count & Shift

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Card Printing: Invitation Card Designs ----------
class CardPrintingItem(Base):
    __tablename__ = "card_printing_items"

    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)

    title = Column(String(200), nullable=False)
    category_tag = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    price = Column(Float, nullable=False, default=0)
    price_unit = Column(String(50), nullable=True)
    image_url = Column(String(500), nullable=True)
    is_available = Column(Boolean, default=True)

    card_category = Column(String(255), nullable=True)  # Card Category (Boxed Invitation / Laser Cut Card / Royal Scroll Invite / Traditional Foil Card)
    quantity_options = Column(String(255), nullable=True)  # Quantity Options
    custom_option = Column(String(255), nullable=True)  # Custom Design Support

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Event Management: Event Planning Packages ----------
class EventManagementItem(Base):
    __tablename__ = "event_management_items"

    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)

    title = Column(String(200), nullable=False)
    category_tag = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    price = Column(Float, nullable=False, default=0)
    price_unit = Column(String(50), nullable=True)
    image_url = Column(String(500), nullable=True)
    is_available = Column(Boolean, default=True)

    event_vertical = Column(String(255), nullable=True)  # Event Management Type (Wedding Management / Birthday Management / Corporate Events / Destination Wedding)
    planning_scope = Column(String(255), nullable=True)  # Event Planning Details
    coordinator_count = Column(String(255), nullable=True)  # On-Site Coordinators

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Boutiuqe: Clothing Products ----------
class BoutiqueItem(Base):
    __tablename__ = "boutique_items"

    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)

    title = Column(String(200), nullable=False)
    category_tag = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    price = Column(Float, nullable=False, default=0)
    price_unit = Column(String(50), nullable=True)
    image_url = Column(String(500), nullable=True)
    is_available = Column(Boolean, default=True)

    clothing_category = Column(String(255), nullable=True)  # Clothing Category (Bridal Aari Blouse / Designer Anarkali / Ethnic Co-Ord Set / Twinning Outfits)
    sizes = Column(String(255), nullable=True)  # Available Sizes
    stock_status = Column(String(255), nullable=True)  # Stock Availability

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Hotels & Rooms: Hotel Rooms & Suites ----------
class HotelItem(Base):
    __tablename__ = "hotel_items"

    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)

    title = Column(String(200), nullable=False)
    category_tag = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    price = Column(Float, nullable=False, default=0)
    price_unit = Column(String(50), nullable=True)
    image_url = Column(String(500), nullable=True)
    is_available = Column(Boolean, default=True)

    room_type = Column(String(255), nullable=True)  # Room Type (Executive Deluxe Room / Honeymoon Luxury Suite / Twin Guest Room / Presidential Suite)
    facilities = Column(String(255), nullable=True)  # Room Facilities
    available_rooms = Column(Integer, nullable=True)  # Rooms Available

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Wholesale: Wholesale Products ----------
class WholesaleItem(Base):
    __tablename__ = "wholesale_items"

    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)

    title = Column(String(200), nullable=False)
    category_tag = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    price = Column(Float, nullable=False, default=0)
    price_unit = Column(String(50), nullable=True)
    image_url = Column(String(500), nullable=True)
    is_available = Column(Boolean, default=True)

    product_category = Column(String(255), nullable=True)  # Wholesale Category (Wedding Textiles / Brass & Pooja Bulk / Decor Fabrics & Props / Event Packaging)
    moq = Column(Integer, nullable=True)  # Minimum Order Quantity (MOQ)
    stock_units = Column(String(255), nullable=True)  # Stock Availability

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Return Gift: Return Gift Collections ----------
class ReturnGiftItem(Base):
    __tablename__ = "return_gift_items"

    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)

    title = Column(String(200), nullable=False)
    category_tag = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    price = Column(Float, nullable=False, default=0)
    price_unit = Column(String(50), nullable=True)
    image_url = Column(String(500), nullable=True)
    is_available = Column(Boolean, default=True)

    gift_category = Column(String(255), nullable=True)  # Gift Category (Thamboolam Bag Set / German Silver Bowl / Dry Fruit Hamper / Eco Plant / Seed Kit)
    customization = Column(String(255), nullable=True)  # Customization Options
    min_quantity = Column(Integer, nullable=True)  # Minimum Order Quantity

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Food: Food Items & Packages ----------
class FoodItem(Base):
    __tablename__ = "food_items"

    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)

    title = Column(String(200), nullable=False)
    category_tag = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    price = Column(Float, nullable=False, default=0)
    price_unit = Column(String(50), nullable=True)
    image_url = Column(String(500), nullable=True)
    is_available = Column(Boolean, default=True)

    food_category = Column(String(255), nullable=True)  # Food Category (Vegetarian Package / Non-Vegetarian Package / Snacks & Beverages / Traditional Food)
    diet_label = Column(String(255), nullable=True)  # Veg / Non-Veg (Pure Veg / Non-Veg / Both)
    items_included = Column(String(255), nullable=True)  # Food Items Included

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# Category name (same as the app) -> items table model
CATEGORY_ITEM_MODELS = {
    "Event Hall": EventHallItem,
    "Decoration": DecorationItem,
    "Wedding Dress": WeddingDressItem,
    "Photography": PhotographyItem,
    "Tourism": TourismItem,
    "DJ & Music": DjMusicItem,
    "Priest": PriestItem,
    "Bridal Makeup": BridalMakeupItem,
    "Catering": CateringItem,
    "Mehendi": MehendiItem,
    "Accommodation": AccommodationItem,
    "Chef": ChefItem,
    "Rental Jewells": RentalJewellsItem,
    "Transports": TransportItem,
    "Service Provider": HouseholdServiceItem,
    "Card Printing": CardPrintingItem,
    "Event Management": EventManagementItem,
    "Boutiuqe": BoutiqueItem,
    "Hotels & Rooms": HotelItem,
    "Wholesale": WholesaleItem,
    "Return Gift": ReturnGiftItem,
    "Food": FoodItem,
}


# Category name -> (singular, plural) item name used in messages
ITEM_LABELS = {
    "Event Hall": ("Hall", "Event Halls"),
    "Decoration": ("Package", "Decoration Packages"),
    "Wedding Dress": ("Dress", "Dresses & Bridal Wear"),
    "Photography": ("Package", "Photo & Video Packages"),
    "Tourism": ("Tour Package", "Tour & Travel Packages"),
    "DJ & Music": ("Package", "DJ & Sound Packages"),
    "Priest": ("Ritual Service", "Ritual & Pooja Services"),
    "Bridal Makeup": ("Package", "Makeup Packages"),
    "Catering": ("Menu Package", "Catering Menu Packages"),
    "Mehendi": ("Design Package", "Mehendi Designs & Packages"),
    "Accommodation": ("Room Category", "Rooms & Guest Stays"),
    "Chef": ("Chef Service", "Chef Specializations"),
    "Rental Jewells": ("Jewellery Set", "Jewellery Products"),
    "Transports": ("Vehicle", "Vehicles & Fleet"),
    "Service Provider": ("Service", "Event & Home Services"),
    "Card Printing": ("Card Design", "Invitation Card Designs"),
    "Event Management": ("Event Package", "Event Planning Packages"),
    "Boutiuqe": ("Outfit", "Clothing Products"),
    "Hotels & Rooms": ("Room Type", "Hotel Rooms & Suites"),
    "Wholesale": ("Wholesale Item", "Wholesale Products"),
    "Return Gift": ("Gift Item", "Return Gift Collections"),
    "Food": ("Food Package", "Food Items & Packages"),
}
