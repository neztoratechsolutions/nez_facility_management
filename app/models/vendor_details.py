from datetime import datetime

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON

from app.database import Base


# ==========================================================
# ONE TABLE PER SERVICE CATEGORY FORM
# Common fields (business name, owner name, phone, whatsapp, email,
# address, service areas, description) are in the users table.
# ==========================================================


# ---------- Event Hall ----------
class EventHallDetails(Base):
    __tablename__ = "event_hall_details"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    hall_type = Column(String(255), nullable=True)  # Hall Type
    seating_capacity = Column(String(255), nullable=True)  # Maximum Seating Capacity
    parking_capacity = Column(String(255), nullable=True)  # Available Parking Capacity
    packages = Column(JSON, nullable=True)  # Event Hall Packages [{name, price, duration, description}]
    facilities = Column(JSON, nullable=True)  # Available Facilities
    events_accepted = Column(JSON, nullable=True)  # Events Accepted
    opening_time = Column(String(255), nullable=True)  # Opening / Booking Start Time
    closing_time = Column(String(255), nullable=True)  # Closing / Booking End Time
    advance_amount = Column(String(255), nullable=True)  # Advance Booking Amount

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Decoration ----------
class DecorationDetails(Base):
    __tablename__ = "decoration_details"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    service_category = Column(String(255), nullable=True)  # Service Category & Subcategory
    flower_product_name = Column(String(255), nullable=True)  # Product / Service Name
    flower_type = Column(String(255), nullable=True)  # Flower Type
    fresh_or_artificial = Column(String(255), nullable=True)  # Fresh or Artificial Flowers
    garland_type = Column(String(255), nullable=True)  # Garland or Decoration Type
    flower_quantity = Column(String(255), nullable=True)  # Quantity / Measurement
    flower_quantity_unit = Column(String(255), nullable=True)  # Quantity Unit
    flower_price = Column(String(255), nullable=True)  # Price per Unit or Package
    flower_delivery_area = Column(Text, nullable=True)  # Availability & Delivery / Service Area
    plate_product_name = Column(String(255), nullable=True)  # Product Name and Type
    plate_material = Column(String(255), nullable=True)  # Material
    plate_size = Column(String(255), nullable=True)  # Plate Size or Dimensions
    plate_quantity = Column(String(255), nullable=True)  # Quantity Available
    plate_purchase_or_rental = Column(String(255), nullable=True)  # Purchase or Rental Option
    plate_price = Column(String(255), nullable=True)  # Price per Piece, Set or Bulk Quantity
    plate_rental_duration = Column(Text, nullable=True)  # Rental Duration & Refundable Deposit
    plate_conditions = Column(Text, nullable=True)  # Cleaning, Delivery & Return Conditions
    mandapam_package_name = Column(String(255), nullable=True)  # Package or Design Name
    mandapam_type_theme = Column(String(255), nullable=True)  # Mandapam Type and Theme
    mandapam_included_items = Column(Text, nullable=True)  # Included Items
    mandapam_dimensions = Column(String(255), nullable=True)  # Dimensions or Stage Size
    mandapam_package_price = Column(String(255), nullable=True)  # Package Price
    mandapam_setup_charges = Column(String(255), nullable=True)  # Setup & Dismantling Charges
    mandapam_venue_requirements = Column(Text, nullable=True)  # Venue Requirements & Service Area
    mandapam_setup_time = Column(String(255), nullable=True)  # Setup Time & Event Duration
    mandapam_available_dates = Column(Text, nullable=True)  # Available Event Dates

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Wedding Dress ----------
class WeddingDressDetails(Base):
    __tablename__ = "wedding_dress_details"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    product_name = Column(String(255), nullable=True)  # Product Name
    dress_category = Column(String(255), nullable=True)  # Dress Category
    for_whom = Column(JSON, nullable=True)  # For Whom
    dress_type = Column(String(255), nullable=True)  # Dress Type
    product_description = Column(Text, nullable=True)  # Short Product Description
    available_sizes = Column(String(255), nullable=True)  # Available Sizes or Measurements
    colour = Column(String(255), nullable=True)  # Colour
    fabric_material = Column(String(255), nullable=True)  # Fabric / Material
    readymade_or_customised = Column(JSON, nullable=True)  # Ready-made or Customised
    stock_quantity = Column(String(255), nullable=True)  # Stock Quantity / Number of Rental Pieces
    alteration_availability = Column(JSON, nullable=True)  # Alteration Availability
    listing_type = Column(JSON, nullable=True)  # Listing Type
    selling_price = Column(String(255), nullable=True)  # Selling Price
    rental_price = Column(String(255), nullable=True)  # Rental Price
    rental_duration = Column(Text, nullable=True)  # Rental Duration & Rental Terms
    security_deposit = Column(String(255), nullable=True)  # Security Deposit for Rentals
    stitching_charges = Column(String(255), nullable=True)  # Customisation / Stitching Charges
    discounted_price = Column(String(255), nullable=True)  # Discounted Price
    delivery_areas = Column(Text, nullable=True)  # Delivery Areas
    order_processing_time = Column(String(255), nullable=True)  # Order Processing Time
    return_policy = Column(Text, nullable=True)  # Return, Exchange & Cancellation Policy

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Photography ----------
class PhotographyDetails(Base):
    __tablename__ = "photography_details"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    service_type = Column(JSON, nullable=True)  # Photography, Videography or Both
    services = Column(JSON, nullable=True)  # Select one or more services
    package_name = Column(String(255), nullable=True)  # Package Name
    package_price = Column(String(255), nullable=True)  # Package Price
    coverage_duration = Column(String(255), nullable=True)  # Duration of Coverage
    team_size = Column(String(255), nullable=True)  # Number of Photographers & Videographers Included
    events_covered = Column(Text, nullable=True)  # Events Covered
    deliverables = Column(Text, nullable=True)  # Deliverables Included
    additional_hour_charges = Column(String(255), nullable=True)  # Additional Hour / Day Charges
    travel_charges = Column(Text, nullable=True)  # Travel & Accommodation Charges
    edited_photos_count = Column(String(255), nullable=True)  # Estimated Number of Edited Photos
    video_deliverables = Column(Text, nullable=True)  # Video Deliverables
    album_included = Column(JSON, nullable=True)  # Album Included or Not
    delivery_method = Column(String(255), nullable=True)  # Digital Delivery Method
    delivery_timeline = Column(String(255), nullable=True)  # Expected Delivery Timeline
    revision_policy = Column(Text, nullable=True)  # Editing & Revision Policy
    raw_footage_charges = Column(Text, nullable=True)  # Raw Footage Availability & Charges
    portfolio_links = Column(Text, nullable=True)  # Portfolio Images or Sample Video Links
    package_description = Column(Text, nullable=True)  # Package Description
    available_dates = Column(Text, nullable=True)  # Available Dates / Calendar
    booking_lead_time = Column(String(255), nullable=True)  # Booking Lead Time

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Tourism ----------
class TourismDetails(Base):
    __tablename__ = "tourism_details"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    package_name = Column(String(255), nullable=True)  # Package Name
    package_type = Column(String(255), nullable=True)  # Package Type
    destination = Column(String(255), nullable=True)  # Destination
    package_duration = Column(String(255), nullable=True)  # Package Duration
    package_price = Column(String(255), nullable=True)  # Package Price
    package_inclusions = Column(Text, nullable=True)  # Package Inclusions
    package_exclusions = Column(Text, nullable=True)  # Package Exclusions
    travel_dates = Column(Text, nullable=True)  # Travel Dates & Availability
    accommodation_details = Column(Text, nullable=True)  # Accommodation Details
    transport_details = Column(Text, nullable=True)  # Transport Details
    booking_payment_policy = Column(Text, nullable=True)  # Booking & Payment Policy
    cancellation_policy = Column(Text, nullable=True)  # Cancellation & Refund Policy
    vendor_verification = Column(Text, nullable=True)  # Vendor Verification
    package_categories = Column(JSON, nullable=True)  # Package Categories
    honeymoon_destination = Column(String(255), nullable=True)  # Destination
    honeymoon_itinerary = Column(Text, nullable=True)  # Travel Itinerary
    honeymoon_nights = Column(String(255), nullable=True)  # Number of Nights
    honeymoon_room_category = Column(String(255), nullable=True)  # Room Category
    honeymoon_private_transfers = Column(String(255), nullable=True)  # Private Transfers
    honeymoon_couple_activities = Column(Text, nullable=True)  # Couple Activities
    honeymoon_meals = Column(String(255), nullable=True)  # Meals Included
    honeymoon_decorations = Column(Text, nullable=True)  # Decorations & Special Arrangements
    honeymoon_price_per_couple = Column(String(255), nullable=True)  # Price Per Couple
    honeymoon_optional_upgrades = Column(Text, nullable=True)  # Optional Upgrades
    domestic_cities_covered = Column(Text, nullable=True)  # Cities Covered
    domestic_attractions = Column(Text, nullable=True)  # Attractions Covered
    domestic_starting_point = Column(String(255), nullable=True)  # Starting Point
    domestic_pickup_location = Column(String(255), nullable=True)  # Pickup Location
    domestic_transport_type = Column(String(255), nullable=True)  # Transport Type
    domestic_sightseeing_schedule = Column(Text, nullable=True)  # Sightseeing Schedule
    domestic_hotel_category = Column(String(255), nullable=True)  # Hotel Category
    domestic_meal_plan = Column(String(255), nullable=True)  # Meal Plan
    domestic_group_size = Column(String(255), nullable=True)  # Group Size
    domestic_price = Column(String(255), nullable=True)  # Per Person / Per Couple Price
    intl_country = Column(String(255), nullable=True)  # Country
    intl_cities = Column(Text, nullable=True)  # Cities
    intl_itinerary = Column(Text, nullable=True)  # International Travel Itinerary
    intl_flight_details = Column(Text, nullable=True)  # Flight Inclusion Details
    intl_baggage_conditions = Column(Text, nullable=True)  # Baggage Conditions
    intl_visa_assistance = Column(String(255), nullable=True)  # Visa Assistance
    intl_visa_fee_inclusion = Column(String(255), nullable=True)  # Visa Fee Inclusion
    intl_travel_insurance = Column(String(255), nullable=True)  # Travel Insurance Inclusion
    intl_passport_requirements = Column(Text, nullable=True)  # Passport Validity Requirements
    intl_entry_requirements = Column(Text, nullable=True)  # Destination Entry Requirements
    custom_preferred_destination = Column(String(255), nullable=True)  # Preferred Destination
    custom_travel_dates = Column(String(255), nullable=True)  # Preferred Travel Dates
    custom_budget = Column(String(255), nullable=True)  # Budget Per Couple / Traveller
    custom_travellers = Column(String(255), nullable=True)  # Number of Travellers
    custom_trip_duration = Column(String(255), nullable=True)  # Trip Duration
    custom_preferred_hotels = Column(Text, nullable=True)  # Preferred Hotels
    custom_preferred_activities = Column(Text, nullable=True)  # Preferred Activities
    custom_preferred_transport = Column(String(255), nullable=True)  # Preferred Transport
    custom_quotation_validity = Column(String(255), nullable=True)  # Quotation Validity
    custom_itinerary_time = Column(String(255), nullable=True)  # Time Required to Prepare Itinerary

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- DJ & Music ----------
class DjMusicDetails(Base):
    __tablename__ = "dj_music_details"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    entertainment_category = Column(String(255), nullable=True)  # Entertainment Category
    portfolio_links = Column(Text, nullable=True)  # Portfolio / Demo Links
    pricing_type = Column(String(255), nullable=True)  # Pricing Type
    package_price = Column(String(255), nullable=True)  # Package Price
    performance_duration = Column(String(255), nullable=True)  # Performance Duration
    team_size = Column(String(255), nullable=True)  # Team Size
    equipment_included = Column(Text, nullable=True)  # Equipment Included
    availability = Column(Text, nullable=True)  # Availability
    venue_requirements = Column(Text, nullable=True)  # Venue Requirements
    extra_charges = Column(Text, nullable=True)  # Extra Charges
    booking_cancellation_policy = Column(Text, nullable=True)  # Booking & Cancellation Policy
    dj_package_name = Column(String(255), nullable=True)  # DJ Package Name
    dj_performance_hours = Column(String(255), nullable=True)  # Performance Hours
    dj_sound_system = Column(Text, nullable=True)  # Sound System & Speaker Details
    dj_mic_lighting = Column(Text, nullable=True)  # Microphone & Lighting Details
    dj_indoor_outdoor = Column(String(255), nullable=True)  # Indoor / Outdoor Setup
    dj_power_requirements = Column(Text, nullable=True)  # Power Requirements
    dj_music_preferences = Column(Text, nullable=True)  # Music Preferences
    dj_song_requests = Column(Text, nullable=True)  # Special Song Requests
    dj_overtime_charges = Column(String(255), nullable=True)  # Overtime Charges
    dj_equipment_hire_charges = Column(String(255), nullable=True)  # Equipment Hire Charges
    band_performance_type = Column(String(255), nullable=True)  # Performance Type
    band_languages = Column(String(255), nullable=True)  # Performance Languages
    band_performers = Column(String(255), nullable=True)  # Number of Performers
    band_instruments = Column(Text, nullable=True)  # Instruments Used
    band_sets = Column(String(255), nullable=True)  # Number of Sets
    band_break_duration = Column(String(255), nullable=True)  # Break Duration
    band_total_duration = Column(String(255), nullable=True)  # Total Performance Duration
    band_song_requests = Column(Text, nullable=True)  # Song Requests
    band_repertoire = Column(Text, nullable=True)  # Repertoire Options
    band_sound_equipment = Column(Text, nullable=True)  # Sound Equipment Details
    band_sound_technician = Column(String(255), nullable=True)  # Sound Technician Availability
    traditional_instruments = Column(Text, nullable=True)  # Traditional Instruments
    traditional_performance_style = Column(String(255), nullable=True)  # Performance Style
    traditional_artists = Column(String(255), nullable=True)  # Number of Artists
    traditional_events_covered = Column(Text, nullable=True)  # Ceremony / Event Types Covered
    traditional_duration = Column(String(255), nullable=True)  # Performance Duration
    traditional_travel_areas = Column(Text, nullable=True)  # Travel Areas
    traditional_indoor_outdoor = Column(String(255), nullable=True)  # Indoor / Outdoor Suitability
    traditional_arrangements = Column(Text, nullable=True)  # Required Arrangements
    act_type = Column(String(255), nullable=True)  # Act Type
    act_language = Column(String(255), nullable=True)  # Performance Language
    act_show_duration = Column(String(255), nullable=True)  # Show Duration
    act_performances = Column(String(255), nullable=True)  # Number of Performances
    act_costume_details = Column(Text, nullable=True)  # Costume Details
    act_props = Column(Text, nullable=True)  # Props Requirements
    act_rehearsal = Column(Text, nullable=True)  # Rehearsal Requirements
    act_stage = Column(Text, nullable=True)  # Stage Requirements
    act_green_room = Column(Text, nullable=True)  # Green Room Requirements
    act_technical = Column(Text, nullable=True)  # Technical Requirements

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Priest ----------
class PriestDetails(Base):
    __tablename__ = "priest_details"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    priest_category = Column(String(255), nullable=True)  # Service Category
    tradition_type = Column(String(255), nullable=True)  # Tradition / Ceremony Type
    languages = Column(String(255), nullable=True)  # Languages Spoken
    service_mode = Column(String(255), nullable=True)  # Service Mode
    pricing_method = Column(String(255), nullable=True)  # Pricing Method
    service_price = Column(String(255), nullable=True)  # Service Price
    availability = Column(Text, nullable=True)  # Availability
    advance_booking = Column(String(255), nullable=True)  # Advance Booking Requirement
    materials_arrangements = Column(Text, nullable=True)  # Materials & Arrangements
    travel_charges = Column(String(255), nullable=True)  # Travel Charges
    booking_payment_terms = Column(Text, nullable=True)  # Booking & Payment Terms
    cancellation_policy = Column(Text, nullable=True)  # Cancellation / Rescheduling Policy
    wedding_ritual_types = Column(String(255), nullable=True)  # Wedding Ritual Types
    other_wedding_rituals = Column(Text, nullable=True)  # Other Wedding Rituals Performed
    ceremony_duration = Column(String(255), nullable=True)  # Ceremony Duration
    number_of_sessions = Column(String(255), nullable=True)  # Number of Sessions
    required_ceremony_details = Column(Text, nullable=True)  # Required Ceremony Details
    auspicious_timing = Column(String(255), nullable=True)  # Auspicious Timing Consultation
    items_by_priest = Column(Text, nullable=True)  # Items Provided by Priest
    items_by_family = Column(Text, nullable=True)  # Items Arranged by Family
    ceremony_type = Column(String(255), nullable=True)  # Ceremony Type
    ritual_list = Column(Text, nullable=True)  # Ritual List
    family_participation = Column(Text, nullable=True)  # Required Family Participation
    setup_requirements = Column(Text, nullable=True)  # Setup Requirements
    ceremony_materials = Column(Text, nullable=True)  # Ceremony Materials
    additional_costs = Column(String(255), nullable=True)  # Additional Costs
    materials_supplied = Column(Text, nullable=True)  # Materials Supplied by Provider
    pooja_kit = Column(String(255), nullable=True)  # Pooja Kit / Material Package
    material_cost = Column(String(255), nullable=True)  # Separate Material Cost
    setup_charges = Column(String(255), nullable=True)  # Setup Charges
    extra_travel_charges = Column(String(255), nullable=True)  # Travel Charges (Ritual Materials section)
    extra_session_charges = Column(String(255), nullable=True)  # Extra Session Charges
    additional_services = Column(Text, nullable=True)  # Additional Services

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Bridal Makeup ----------
class BridalMakeupDetails(Base):
    __tablename__ = "bridal_makeup_details"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    service_mode = Column(String(255), nullable=True)  # Service mode: salon, at-home or both
    package_name = Column(String(255), nullable=True)  # Package / service name
    pricing_type = Column(String(255), nullable=True)  # Pricing Type
    package_price = Column(String(255), nullable=True)  # Price per person or package
    services_included = Column(JSON, nullable=True)  # Services included in the price
    people_covered = Column(String(255), nullable=True)  # Number of people covered
    trial_makeup = Column(String(255), nullable=True)  # Trial makeup availability
    travel_charges = Column(Text, nullable=True)  # Travel charges for at-home service
    extra_charges = Column(Text, nullable=True)  # Extra charges for early-morning or additional services
    advance_payment_terms = Column(Text, nullable=True)  # Advance payment terms
    portfolio_links = Column(Text, nullable=True)  # Portfolio links / Instagram / Drive link
    package_description = Column(Text, nullable=True)  # Service/package description
    makeup_styles = Column(JSON, nullable=True)  # Makeup style options
    custom_makeup_style = Column(String(255), nullable=True)  # Add custom style
    brands_used = Column(JSON, nullable=True)  # Products or brands used
    custom_brands = Column(String(255), nullable=True)  # Other brands used
    skin_consultation = Column(Text, nullable=True)  # Skin sensitivity and allergy consultation process
    patch_test_offered = Column(String(255), nullable=True)  # Skin Allergy / Patch Test Offered
    hypoallergenic_products = Column(String(255), nullable=True)  # Hypoallergenic & Dermatologically Tested Products Used
    add_ons = Column(JSON, nullable=True)  # Lashes, hair accessories and other add-ons
    add_ons_notes = Column(Text, nullable=True)  # Additional notes on accessories and add-ons
    photo_permission = Column(String(255), nullable=True)  # Clear photos of previous work, with appropriate permission

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Catering ----------
class CateringDetails(Base):
    __tablename__ = "catering_details"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    event_time = Column(String(255), nullable=True)  # Event Time
    number_of_people = Column(String(255), nullable=True)  # Number of Peoples
    charges_per_plate = Column(String(255), nullable=True)  # Charges Per Plate

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Mehendi ----------
class MehendiDetails(Base):
    __tablename__ = "mehendi_details"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    artist_name = Column(String(255), nullable=True)  # Artist Name
    service_provider_type = Column(String(255), nullable=True)  # Service Provider Type
    years_of_experience = Column(String(255), nullable=True)  # Years of Experience
    design_types = Column(JSON, nullable=True)  # Mehendi Design Types
    occasions = Column(JSON, nullable=True)  # Events & Occasions
    packages = Column(JSON, nullable=True)  # Mehendi Packages [{name, price, duration, description}]
    travel_option = Column(String(255), nullable=True)  # Travel Option
    working_start_time = Column(String(255), nullable=True)  # Working Start Time
    working_end_time = Column(String(255), nullable=True)  # Working End Time
    advance_amount = Column(String(255), nullable=True)  # Advance Booking Amount

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Accommodation ----------
class AccommodationDetails(Base):
    __tablename__ = "accommodation_details"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    accommodation_type = Column(String(255), nullable=True)  # Accommodation Type
    location = Column(String(255), nullable=True)  # Location
    rooms = Column(JSON, nullable=True)  # Room Packages [{name, price, count, description}]
    facilities = Column(JSON, nullable=True)  # Property Facilities
    check_in_time = Column(String(255), nullable=True)  # Check-in Time
    check_out_time = Column(String(255), nullable=True)  # Check-out Time

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Chef ----------
class ChefDetails(Base):
    __tablename__ = "chef_details"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    catering_type = Column(String(255), nullable=True)  # Catering Type
    package_name = Column(String(255), nullable=True)  # Package Name
    meal_type = Column(String(255), nullable=True)  # Meal Type
    veg_nonveg = Column(String(255), nullable=True)  # Veg / Non-Veg Selection
    menu_items = Column(Text, nullable=True)  # Menu Items Included
    min_order_quantity = Column(String(255), nullable=True)  # Minimum Order Quantity / Guest Count
    price_per_person = Column(String(255), nullable=True)  # Price per Person or Plate
    min_order_value = Column(String(255), nullable=True)  # Minimum Order Value
    pricing_per_person_range = Column(String(255), nullable=True)  # Price per Person / Plate (range)
    guest_count_slabs = Column(Text, nullable=True)  # Guest-Count Pricing Slabs
    advance_payment = Column(String(255), nullable=True)  # Advance Payment Amount or Percentage
    cancellation_policy = Column(Text, nullable=True)  # Cancellation & Refund Policy
    booking_lead_time = Column(String(255), nullable=True)  # Booking Lead Time
    available_dates = Column(Text, nullable=True)  # Available Dates / Availability
    extra_charges = Column(Text, nullable=True)  # Extra Charges
    service_mode = Column(String(255), nullable=True)  # Service Mode
    max_guests = Column(String(255), nullable=True)  # Maximum Guests Catered per Event
    setup_included = Column(String(255), nullable=True)  # Setup & Serving Arrangements Included
    dining_equipment_included = Column(String(255), nullable=True)  # Plates, Banana Leaves & Dining Equipment Included
    serving_staff_included = Column(String(255), nullable=True)  # Serving Staff Included
    package_description = Column(Text, nullable=True)  # Package Description
    fssai_details = Column(String(255), nullable=True)  # FSSAI Registration / Licence Details

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Rental Jewells ----------
class RentalJewellsDetails(Base):
    __tablename__ = "rental_jewells_details"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    product_name = Column(String(255), nullable=True)  # Jewellery Set / Product Name
    jewellery_category = Column(String(255), nullable=True)  # Jewellery Category
    jewellery_type = Column(String(255), nullable=True)  # Jewellery Type
    items_included = Column(Text, nullable=True)  # Items Included in the Set
    product_description = Column(Text, nullable=True)  # Product Description
    material_finish = Column(String(255), nullable=True)  # Material and Finish
    colour = Column(String(255), nullable=True)  # Colour
    number_of_pieces = Column(String(255), nullable=True)  # Number of Pieces Included
    size = Column(String(255), nullable=True)  # Size or Measurements
    weight = Column(String(255), nullable=True)  # Weight
    condition = Column(JSON, nullable=True)  # Condition
    available_as = Column(JSON, nullable=True)  # Available as
    rental_price = Column(String(255), nullable=True)  # Rental Price
    rental_duration_unit = Column(JSON, nullable=True)  # Rental Duration Unit
    rental_duration = Column(String(255), nullable=True)  # Rental Duration (hours / days)
    security_deposit = Column(String(255), nullable=True)  # Refundable Security Deposit
    late_return_charges = Column(String(255), nullable=True)  # Late-Return Charges
    damage_loss_policy = Column(Text, nullable=True)  # Damage or Loss Policy
    cleaning_charges = Column(String(255), nullable=True)  # Cleaning Charges
    payment_cancellation_terms = Column(Text, nullable=True)  # Payment & Cancellation Terms
    available_dates = Column(Text, nullable=True)  # Available Rental Dates
    pickup_or_delivery = Column(JSON, nullable=True)  # Pickup or Delivery Option
    pickup_location = Column(Text, nullable=True)  # Pickup Location or Delivery Areas
    return_deadline = Column(Text, nullable=True)  # Return Deadline and Return Method
    booking_notice = Column(String(255), nullable=True)  # Booking Notice Required
    stock_quantity = Column(String(255), nullable=True)  # Stock Quantity / Number of Identical Sets Available

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Transports ----------
class TransportDetails(Base):
    __tablename__ = "transport_details"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    transport_service_type = Column(String(255), nullable=True)  # Transport service type
    vendor_verification = Column(Text, nullable=True)  # Vendor verification details
    vehicle_category = Column(String(255), nullable=True)  # Vehicle category
    make_model = Column(String(255), nullable=True)  # Make and model
    manufacturing_year = Column(String(255), nullable=True)  # Manufacturing year
    seating_capacity = Column(String(255), nullable=True)  # Seating capacity
    registration_number = Column(String(255), nullable=True)  # Vehicle registration number
    air_conditioning = Column(String(255), nullable=True)  # Air conditioning availability
    driver_option = Column(String(255), nullable=True)  # Chauffeur-driven or self-drive option
    vehicle_photo_permission = Column(String(255), nullable=True)  # Vehicle photos permission
    package_name = Column(String(255), nullable=True)  # Package name
    pricing_model = Column(String(255), nullable=True)  # Pricing Model
    package_price = Column(String(255), nullable=True)  # Package price
    min_booking_duration = Column(String(255), nullable=True)  # Minimum booking duration
    km_included = Column(String(255), nullable=True)  # Kilometres included
    extra_km_charges = Column(String(255), nullable=True)  # Extra kilometre charges
    extra_hour_charges = Column(String(255), nullable=True)  # Extra hour charges
    driver_charges = Column(String(255), nullable=True)  # Driver charges
    decoration_charges = Column(String(255), nullable=True)  # Decoration charges
    toll_parking_policy = Column(Text, nullable=True)  # Toll, parking and interstate charges
    advance_payment_policy = Column(Text, nullable=True)  # Advance payment and cancellation policy
    available_dates_slots = Column(Text, nullable=True)  # Available dates and time slots
    pickup_location = Column(String(255), nullable=True)  # Pickup location
    destination_route = Column(Text, nullable=True)  # Destination or service route
    service_coverage_area = Column(Text, nullable=True)  # Service coverage area
    vehicles_available = Column(String(255), nullable=True)  # Vehicles available
    booking_notice = Column(String(255), nullable=True)  # Booking notice
    waiting_time_charges = Column(String(255), nullable=True)  # Waiting-time charges

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Service Provider ----------
class HouseholdServiceDetails(Base):
    __tablename__ = "household_service_details"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    household_category = Column(String(255), nullable=True)  # Service Category
    pricing_method = Column(String(255), nullable=True)  # Pricing Method
    starting_price = Column(String(255), nullable=True)  # Starting Price / Rate Card
    base_location = Column(String(255), nullable=True)  # Base Location
    pin_codes_served = Column(Text, nullable=True)  # Areas / PIN Codes Served
    service_mode = Column(String(255), nullable=True)  # Service Mode
    working_days = Column(String(255), nullable=True)  # Working Days
    working_hours = Column(String(255), nullable=True)  # Working Hours
    booking_calendar = Column(Text, nullable=True)  # Booking Calendar
    min_booking_notice = Column(String(255), nullable=True)  # Minimum Booking Notice
    urgent_service = Column(String(255), nullable=True)  # Urgent Service Availability
    equipment_materials = Column(String(255), nullable=True)  # Equipment & Materials
    equipment_details = Column(Text, nullable=True)  # Equipment Details
    extra_charges = Column(String(255), nullable=True)  # Extra Charges
    cancellation_policy = Column(Text, nullable=True)  # Cancellation Policy
    contact_verification = Column(String(255), nullable=True)  # Contact Verification
    identity_verification = Column(String(255), nullable=True)  # Identity Verification
    qualifications = Column(Text, nullable=True)  # Qualifications / Licences

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Card Printing ----------
class CardPrintingDetails(Base):
    __tablename__ = "card_printing_details"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    printing_category = Column(String(255), nullable=True)  # Service Category
    product_name = Column(String(255), nullable=True)  # Product / Service Name
    pricing = Column(String(255), nullable=True)  # Pricing
    min_order_quantity = Column(String(255), nullable=True)  # Minimum Order Quantity
    customisation_options = Column(Text, nullable=True)  # Customisation Options
    processing_time = Column(String(255), nullable=True)  # Processing Time
    delivery_area = Column(String(255), nullable=True)  # Delivery / Service Area
    payment_cancellation_policy = Column(Text, nullable=True)  # Payment and Cancellation Policy
    order_status = Column(String(255), nullable=True)  # Availability and Order Status
    estimated_delivery_date = Column(String(255), nullable=True)  # Estimated Delivery Date
    sub_categories = Column(JSON, nullable=True)  # Selected sub categories
    card_size = Column(String(255), nullable=True)  # Card Size
    paper_type = Column(String(255), nullable=True)  # Paper Type and Finish
    price_discounts = Column(Text, nullable=True)  # Price and Quantity Discounts
    printing_type = Column(String(255), nullable=True)  # Printing Type
    envelope_details = Column(Text, nullable=True)  # Envelope Details
    additional_charges = Column(Text, nullable=True)  # Additional Charges
    invitation_format = Column(String(255), nullable=True)  # Invitation Format
    languages_themes = Column(Text, nullable=True)  # Languages and Design Themes
    sharing_options = Column(Text, nullable=True)  # Delivery and Sharing Options
    number_of_revisions = Column(String(255), nullable=True)  # Number of Revisions
    digital_delivery_format = Column(Text, nullable=True)  # Delivery Time and Final File Format
    video_duration = Column(String(255), nullable=True)  # Video Duration
    video_resolution = Column(String(255), nullable=True)  # Video Resolution
    animation_style = Column(Text, nullable=True)  # Animation Style, Music and Language
    video_event_details = Column(Text, nullable=True)  # Names, Event Details and Photos
    video_revision_format = Column(Text, nullable=True)  # Revision Limits and Delivery Format
    video_extra_charges = Column(Text, nullable=True)  # Extra Charges
    board_type = Column(String(255), nullable=True)  # Board / Print Type
    board_size_material = Column(String(255), nullable=True)  # Size and Material
    board_usage_type = Column(String(255), nullable=True)  # Usage Type
    board_stand_details = Column(String(255), nullable=True)  # Stand Details
    board_price_installation = Column(Text, nullable=True)  # Price and Installation Charges
    board_delivery_setup = Column(Text, nullable=True)  # Delivery, Setup and Collection

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Event Management ----------
class EventManagementDetails(Base):
    __tablename__ = "event_management_details"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    services_offered = Column(String(255), nullable=True)  # Services Offered
    package_details = Column(Text, nullable=True)  # Package Name and Description
    pricing_type = Column(String(255), nullable=True)  # Pricing Type
    pricing_details = Column(Text, nullable=True)  # Pricing Details
    events_covered = Column(Text, nullable=True)  # Events Covered
    guest_capacity = Column(String(255), nullable=True)  # Guest Capacity
    availability = Column(String(255), nullable=True)  # Availability
    available_dates = Column(Text, nullable=True)  # Available Dates
    planning_timeline = Column(Text, nullable=True)  # Planning Timeline
    portfolio = Column(Text, nullable=True)  # Portfolio
    payment_policy = Column(Text, nullable=True)  # Payment Policy
    cancellation_policy = Column(Text, nullable=True)  # Cancellation and Rescheduling Policy
    extra_charges = Column(Text, nullable=True)  # Extra Charges
    sub_categories = Column(JSON, nullable=True)  # Selected sub categories
    budget_planning = Column(Text, nullable=True)  # Budget Planning
    vendor_coordination = Column(Text, nullable=True)  # Vendor Coordination
    venue_selection = Column(Text, nullable=True)  # Venue Selection
    decoration_coordination = Column(Text, nullable=True)  # Decoration Coordination
    catering_coordination = Column(Text, nullable=True)  # Catering Coordination
    photography_entertainment = Column(Text, nullable=True)  # Photography and Entertainment
    guest_management = Column(Text, nullable=True)  # Guest Management
    event_day_supervision = Column(Text, nullable=True)  # Event-day Supervision
    inclusions_exclusions = Column(Text, nullable=True)  # Package Inclusions and Exclusions
    number_of_coordinators = Column(String(255), nullable=True)  # Number of Coordinators
    hours_of_service = Column(String(255), nullable=True)  # Hours of Service
    number_of_events = Column(String(255), nullable=True)  # Number of Events Covered
    schedule_management = Column(Text, nullable=True)  # Wedding-day Schedule Management
    vendor_arrival_coordination = Column(Text, nullable=True)  # Vendor Arrival Coordination
    setup_coordination = Column(Text, nullable=True)  # Setup Coordination
    overtime_charges = Column(String(255), nullable=True)  # Overtime Charges
    destinations_served = Column(Text, nullable=True)  # Destinations Served
    destination_guest_count = Column(String(255), nullable=True)  # Guest Count
    accommodation_coordination = Column(Text, nullable=True)  # Accommodation Coordination
    travel_arrangements = Column(Text, nullable=True)  # Travel and Transport Arrangements
    destination_vendor_arrangements = Column(Text, nullable=True)  # Destination Vendor Arrangements
    travel_accommodation_costs = Column(String(255), nullable=True)  # Travel and Accommodation Costs
    permits_venue_requirements = Column(Text, nullable=True)  # Permits and Venue Requirements
    additional_destination_charges = Column(Text, nullable=True)  # Additional Destination Charges

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Boutiuqe ----------
class BoutiqueDetails(Base):
    __tablename__ = "boutique_details"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    boutique_category = Column(String(255), nullable=True)  # Service Category
    pricing_method = Column(String(255), nullable=True)  # Pricing Method
    starting_price = Column(String(255), nullable=True)  # Starting Price / Rate Card
    processing_time = Column(String(255), nullable=True)  # Processing Time
    order_capacity = Column(String(255), nullable=True)  # Order Capacity
    booking_availability = Column(Text, nullable=True)  # Booking Availability
    customer_material_policy = Column(String(255), nullable=True)  # Customer Material Policy
    measurement_method = Column(String(255), nullable=True)  # Measurement / Fitting Method
    advance_payment_terms = Column(Text, nullable=True)  # Advance & Payment Terms
    cancellation_policy = Column(Text, nullable=True)  # Cancellation & Alteration Policy
    delivery_collection = Column(String(255), nullable=True)  # Delivery / Collection
    delivery_charges = Column(String(255), nullable=True)  # Delivery Charges
    garment_type = Column(String(255), nullable=True)  # Garment Type
    stitching_style = Column(String(255), nullable=True)  # Stitching Style
    neckline_sleeve_options = Column(Text, nullable=True)  # Neckline / Sleeve Options
    lining_padding = Column(String(255), nullable=True)  # Lining / Cups / Padding
    fitting_appointments = Column(String(255), nullable=True)  # Measurement & Fitting Appointments
    trial_count = Column(String(255), nullable=True)  # Trial Count
    alteration_charges = Column(String(255), nullable=True)  # Alteration Charges
    aari_design_type = Column(String(255), nullable=True)  # Design Type
    aari_work_area = Column(String(255), nullable=True)  # Work Area / Coverage
    aari_materials = Column(Text, nullable=True)  # Materials Used
    aari_price = Column(String(255), nullable=True)  # Aari Work Price
    aari_working_days = Column(String(255), nullable=True)  # Estimated Working Days
    aari_design_approval = Column(String(255), nullable=True)  # Design Approval
    embroidery_method = Column(String(255), nullable=True)  # Embroidery Method
    embroidery_fabric = Column(Text, nullable=True)  # Fabric / Garment Accepted
    embroidery_design_size = Column(String(255), nullable=True)  # Design Size
    embroidery_stitch_style = Column(String(255), nullable=True)  # Stitch Style
    embroidery_colours = Column(Text, nullable=True)  # Colour Choices
    embroidery_price = Column(String(255), nullable=True)  # Embroidery Price
    material_responsibility = Column(String(255), nullable=True)  # Material Responsibility

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Hotels & Rooms ----------
class HotelDetails(Base):
    __tablename__ = "hotel_details"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    property_category = Column(String(255), nullable=True)  # Choose Property Type
    property_type = Column(String(255), nullable=True)  # Property Type
    google_maps_location = Column(String(255), nullable=True)  # Google Maps Location
    room_type = Column(String(255), nullable=True)  # Room Type
    room_capacity = Column(String(255), nullable=True)  # Room Capacity
    bed_configuration = Column(String(255), nullable=True)  # Bed Configuration
    extra_bed_charges = Column(String(255), nullable=True)  # Extra Bed Charges
    available_rooms = Column(String(255), nullable=True)  # Available Rooms
    price_per_night = Column(String(255), nullable=True)  # Price Per Room / Night
    meal_inclusion = Column(String(255), nullable=True)  # Breakfast / Meal Inclusion
    taxes_fees = Column(String(255), nullable=True)  # Applicable Taxes & Fees
    check_in_time = Column(String(255), nullable=True)  # Check-in Time
    check_out_time = Column(String(255), nullable=True)  # Check-out Time
    early_late_checkout = Column(String(255), nullable=True)  # Early / Late Checkout
    air_conditioning = Column(String(255), nullable=True)  # Air Conditioning
    wifi = Column(String(255), nullable=True)  # Wi-Fi
    parking = Column(String(255), nullable=True)  # Parking
    lift = Column(String(255), nullable=True)  # Lift Facility
    hot_water = Column(String(255), nullable=True)  # Hot Water
    other_amenities = Column(Text, nullable=True)  # Other Amenities
    available_dates = Column(Text, nullable=True)  # Available Dates
    advance_payment = Column(String(255), nullable=True)  # Advance Payment
    payment_deadline = Column(String(255), nullable=True)  # Payment Deadline
    booking_confirmation = Column(String(255), nullable=True)  # Booking Confirmation
    cancellation_deadline = Column(String(255), nullable=True)  # Cancellation Deadline
    cancellation_policy = Column(Text, nullable=True)  # Cancellation & Refund Policy
    guest_policies = Column(Text, nullable=True)  # Guest Policies
    property_registration = Column(String(255), nullable=True)  # Business / Property Registration
    licence_details = Column(String(255), nullable=True)  # Licence Details
    verification_documents = Column(Text, nullable=True)  # Verification Documents
    property_accommodation = Column(String(255), nullable=True)  # Property Accommodation
    bathroom_facility = Column(String(255), nullable=True)  # Bathroom Facility
    kitchen_access = Column(String(255), nullable=True)  # Kitchen Access
    max_group_capacity = Column(String(255), nullable=True)  # Maximum Group Capacity
    group_packages = Column(Text, nullable=True)  # Wedding / Group Packages
    meal_plans = Column(String(255), nullable=True)  # Meal Plans
    event_venue = Column(String(255), nullable=True)  # Event Venue Availability
    transport_facilities = Column(Text, nullable=True)  # Transport Facilities
    host_checkin_arrangements = Column(Text, nullable=True)  # Host Contact & Check-in Arrangements
    house_rules = Column(Text, nullable=True)  # House Rules

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Wholesale ----------
class WholesaleDetails(Base):
    __tablename__ = "wholesale_details"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    map_location = Column(String(255), nullable=True)  # Map Location
    seller_type = Column(String(255), nullable=True)  # Seller Type
    product_category = Column(String(255), nullable=True)  # Product Category
    product_name = Column(String(255), nullable=True)  # Product Name
    product_description = Column(Text, nullable=True)  # Product Description
    selling_price = Column(String(255), nullable=True)  # Selling Price
    min_order_quantity = Column(String(255), nullable=True)  # Minimum Order Quantity
    wholesale_pricing = Column(Text, nullable=True)  # Wholesale Pricing
    stock_availability = Column(String(255), nullable=True)  # Stock Availability
    delivery_details = Column(Text, nullable=True)  # Delivery Details
    dispatch_time = Column(String(255), nullable=True)  # Estimated Dispatch Time
    return_policy = Column(Text, nullable=True)  # Return / Exchange Policy
    payment_terms = Column(Text, nullable=True)  # Payment Terms
    seller_verification = Column(Text, nullable=True)  # Seller Verification
    bridal_sizes = Column(String(255), nullable=True)  # Available Sizes
    bridal_size_chart = Column(Text, nullable=True)  # Size Chart Details
    bridal_fabric = Column(String(255), nullable=True)  # Fabric Type
    bridal_colours = Column(String(255), nullable=True)  # Available Colours
    bridal_design_details = Column(Text, nullable=True)  # Design Details
    bridal_readymade_custom = Column(String(255), nullable=True)  # Ready-made or Custom-made
    bridal_alteration_options = Column(Text, nullable=True)  # Alteration Options
    bridal_alteration_charges = Column(String(255), nullable=True)  # Alteration Charges
    bridal_stock_quantity = Column(String(255), nullable=True)  # Stock Quantity
    bridal_dispatch_time = Column(String(255), nullable=True)  # Dispatch Time
    jewellery_material = Column(String(255), nullable=True)  # Material Type
    jewellery_dimensions = Column(String(255), nullable=True)  # Item Dimensions
    jewellery_set_contents = Column(Text, nullable=True)  # Set Contents
    jewellery_quantity = Column(String(255), nullable=True)  # Available Quantity
    jewellery_classification = Column(String(255), nullable=True)  # Gold / Silver / Imitation Classification
    jewellery_weight = Column(String(255), nullable=True)  # Product Weight
    jewellery_care = Column(Text, nullable=True)  # Care Instructions
    jewellery_return_conditions = Column(Text, nullable=True)  # Return Conditions
    footwear_size_shade = Column(String(255), nullable=True)  # Size / Shade
    footwear_brand = Column(String(255), nullable=True)  # Brand Name
    footwear_variant = Column(String(255), nullable=True)  # Product Variant
    footwear_expiry = Column(String(255), nullable=True)  # Expiry Date / Shelf Life
    footwear_manufacturer = Column(Text, nullable=True)  # Manufacturer Details
    footwear_labels = Column(Text, nullable=True)  # Required Product Labels
    footwear_warranty = Column(Text, nullable=True)  # Warranty Details
    footwear_authenticity = Column(Text, nullable=True)  # Authenticity Details
    footwear_hygiene_returns = Column(Text, nullable=True)  # Hygiene-related Return Restrictions
    fabric_composition = Column(String(255), nullable=True)  # Fabric Composition
    fabric_width = Column(String(255), nullable=True)  # Fabric Width
    fabric_price = Column(String(255), nullable=True)  # Price Per Metre / Roll / Bundle
    fabric_min_quantity = Column(String(255), nullable=True)  # Minimum Quantity
    fabric_bundle_size = Column(String(255), nullable=True)  # Bundle Size
    fabric_bulk_discounts = Column(Text, nullable=True)  # Bulk Discounts
    fabric_cutting = Column(Text, nullable=True)  # Cutting Arrangements
    fabric_packing = Column(Text, nullable=True)  # Packing Arrangements
    fabric_shipping = Column(Text, nullable=True)  # Shipping Arrangements

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Return Gift ----------
class ReturnGiftDetails(Base):
    __tablename__ = "return_gift_details"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    business_experience = Column(String(255), nullable=True)  # Business Experience
    gift_categories = Column(JSON, nullable=True)  # Gift Categories
    products = Column(JSON, nullable=True)  # Products [{product_name, product_description, product_category, price_per_piece, image_details}]
    customization_available = Column(String(255), nullable=True)  # Customization Available
    customization_options = Column(String(255), nullable=True)  # Customization Options
    gift_packaging = Column(String(255), nullable=True)  # Gift Packaging
    customization_details = Column(Text, nullable=True)  # Special Customization Details
    bulk_orders = Column(String(255), nullable=True)  # Bulk Orders Available
    min_order_quantity = Column(String(255), nullable=True)  # Minimum Order Quantity
    max_order_quantity = Column(String(255), nullable=True)  # Maximum Order Quantity
    delivery_available = Column(String(255), nullable=True)  # Delivery Available
    delivery_areas = Column(Text, nullable=True)  # Delivery Areas
    preparation_time = Column(String(255), nullable=True)  # Preparation Time
    advance_booking = Column(String(255), nullable=True)  # Advance Booking Required
    advance_payment_details = Column(Text, nullable=True)  # Advance Payment Details
    instagram_profile = Column(String(255), nullable=True)  # Instagram Profile
    website_link = Column(String(255), nullable=True)  # Website Link
    additional_details = Column(Text, nullable=True)  # Additional Details

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# ---------- Food ----------
class FoodDetails(Base):
    __tablename__ = "food_details"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    business_type = Column(String(255), nullable=True)  # Business Type
    years_of_experience = Column(String(255), nullable=True)  # Years of Experience
    package_name = Column(String(255), nullable=True)  # Package Name
    pricing_type = Column(String(255), nullable=True)  # Food Pricing Type
    min_order_quantity = Column(String(255), nullable=True)  # Minimum Order Quantity
    max_serving_capacity = Column(String(255), nullable=True)  # Maximum Serving Capacity
    package_description = Column(Text, nullable=True)  # Package Description
    availability = Column(String(255), nullable=True)  # Availability
    advance_booking_period = Column(String(255), nullable=True)  # Advance Booking Period
    extra_charges = Column(Text, nullable=True)  # Extra Charges
    food_categories = Column(JSON, nullable=True)  # Selected packages (Veg / Non-Veg / Snacks / Traditional)
    food_image_links = Column(Text, nullable=True)  # Food Image Links
    menu_link = Column(String(255), nullable=True)  # Menu / Brochure Link
    previous_events = Column(Text, nullable=True)  # Previous Event Details
    payment_policy = Column(Text, nullable=True)  # Payment Policy
    cancellation_policy = Column(Text, nullable=True)  # Cancellation Policy
    veg_package_name = Column(String(255), nullable=True)  # Veg Package Name
    veg_package_price = Column(String(255), nullable=True)  # Veg Package Price
    breakfast_menu = Column(Text, nullable=True)  # Breakfast Menu
    lunch_menu = Column(Text, nullable=True)  # Lunch Menu
    dinner_menu = Column(Text, nullable=True)  # Dinner Menu
    special_veg_items = Column(Text, nullable=True)  # Special Veg Items
    veg_inclusions = Column(Text, nullable=True)  # Veg Package Inclusions
    nonveg_package_name = Column(String(255), nullable=True)  # Non-Veg Package Name
    nonveg_package_price = Column(String(255), nullable=True)  # Non-Veg Package Price
    chicken_varieties = Column(Text, nullable=True)  # Chicken Varieties
    mutton_varieties = Column(Text, nullable=True)  # Mutton Varieties
    seafood_varieties = Column(Text, nullable=True)  # Fish & Seafood Varieties
    egg_varieties = Column(Text, nullable=True)  # Egg Varieties
    special_nonveg_items = Column(Text, nullable=True)  # Special Non-Veg Items
    nonveg_inclusions = Column(Text, nullable=True)  # Non-Veg Package Inclusions
    snacks_package_name = Column(String(255), nullable=True)  # Snacks Package Name
    snacks_price = Column(String(255), nullable=True)  # Snacks Price
    snacks_varieties = Column(Text, nullable=True)  # Snacks Varieties
    beverage_varieties = Column(Text, nullable=True)  # Beverage Varieties
    snacks_special_items = Column(Text, nullable=True)  # Special Items
    traditional_package_name = Column(String(255), nullable=True)  # Traditional Package Name
    traditional_price = Column(String(255), nullable=True)  # Traditional Food Price
    banana_leaf_meals = Column(Text, nullable=True)  # Banana Leaf Meals
    festival_special_food = Column(Text, nullable=True)  # Festival Special Food
    traditional_sweets = Column(Text, nullable=True)  # Traditional Sweets & Desserts
    special_traditional_dishes = Column(Text, nullable=True)  # Special Traditional Dishes

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# Category name (same as the app) -> table model
CATEGORY_MODELS = {
    "Event Hall": EventHallDetails,
    "Decoration": DecorationDetails,
    "Wedding Dress": WeddingDressDetails,
    "Photography": PhotographyDetails,
    "Tourism": TourismDetails,
    "DJ & Music": DjMusicDetails,
    "Priest": PriestDetails,
    "Bridal Makeup": BridalMakeupDetails,
    "Catering": CateringDetails,
    "Mehendi": MehendiDetails,
    "Accommodation": AccommodationDetails,
    "Chef": ChefDetails,
    "Rental Jewells": RentalJewellsDetails,
    "Transports": TransportDetails,
    "Service Provider": HouseholdServiceDetails,
    "Card Printing": CardPrintingDetails,
    "Event Management": EventManagementDetails,
    "Boutiuqe": BoutiqueDetails,
    "Hotels & Rooms": HotelDetails,
    "Wholesale": WholesaleDetails,
    "Return Gift": ReturnGiftDetails,
    "Food": FoodDetails,
}