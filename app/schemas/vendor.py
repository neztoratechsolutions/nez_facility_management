from pydantic import BaseModel, EmailStr


# ==========================================================
# SERVICE CATEGORIES  (same names as the app's category grid)
# ==========================================================

SERVICE_CATEGORIES = [
    "Event Hall",
    "Decoration",
    "Wedding Dress",
    "Photography",
    "Tourism",
    "DJ & Music",
    "Priest",
    "Bridal Makeup",
    "Catering",
    "Mehendi",
    "Accommodation",
    "Chef",
    "Rental Jewells",
    "Transports",
    "Service Provider",
    "Card Printing",
    "Event Management",
    "Boutiuqe",
    "Hotels & Rooms",
    "Wholesale",
    "Return Gift",
    "Food",
]


# ==========================================================
# STEP 1: SERVICE PROVIDER REGISTER  (common fields -> users table)
# ==========================================================

class VendorRegisterRequest(BaseModel):
    # Login details
    name: str                              # Owner / Contact Person Name
    phone: str                             # Mobile Number
    email: EmailStr
    password: str

    service_category: str                  # Eg: "Event Hall"

    # Business details (common in all forms)
    business_name: str                     # Eg: "Royal Grand Hall"
    whatsapp_number: str | None = None
    business_address: str | None = None
    service_areas: str | None = None       # City / Areas served
    description: str | None = None


class VendorProfileUpdateRequest(BaseModel):
    name: str | None = None
    phone: str | None = None
    whatsapp_number: str | None = None
    business_name: str | None = None
    business_address: str | None = None
    service_areas: str | None = None
    description: str | None = None


# ==========================================================
# STEP 2: CATEGORY FORM DETAILS  (one schema per form)
# All fields are optional, send only what the form has.
# ==========================================================


# ---------- Event Hall ----------
class EventHallDetailsRequest(BaseModel):
    hall_type: str | None = None  # Hall Type
    seating_capacity: str | None = None  # Maximum Seating Capacity
    parking_capacity: str | None = None  # Available Parking Capacity
    packages: list | None = None  # Event Hall Packages [{name, price, duration, description}]
    facilities: list | None = None  # Available Facilities
    events_accepted: list | None = None  # Events Accepted
    opening_time: str | None = None  # Opening / Booking Start Time
    closing_time: str | None = None  # Closing / Booking End Time
    advance_amount: str | None = None  # Advance Booking Amount


# ---------- Decoration ----------
class DecorationDetailsRequest(BaseModel):
    service_category: str | None = None  # Service Category & Subcategory
    flower_product_name: str | None = None  # Product / Service Name
    flower_type: str | None = None  # Flower Type
    fresh_or_artificial: str | None = None  # Fresh or Artificial Flowers
    garland_type: str | None = None  # Garland or Decoration Type
    flower_quantity: str | None = None  # Quantity / Measurement
    flower_quantity_unit: str | None = None  # Quantity Unit
    flower_price: str | None = None  # Price per Unit or Package
    flower_delivery_area: str | None = None  # Availability & Delivery / Service Area
    plate_product_name: str | None = None  # Product Name and Type
    plate_material: str | None = None  # Material
    plate_size: str | None = None  # Plate Size or Dimensions
    plate_quantity: str | None = None  # Quantity Available
    plate_purchase_or_rental: str | None = None  # Purchase or Rental Option
    plate_price: str | None = None  # Price per Piece, Set or Bulk Quantity
    plate_rental_duration: str | None = None  # Rental Duration & Refundable Deposit
    plate_conditions: str | None = None  # Cleaning, Delivery & Return Conditions
    mandapam_package_name: str | None = None  # Package or Design Name
    mandapam_type_theme: str | None = None  # Mandapam Type and Theme
    mandapam_included_items: str | None = None  # Included Items
    mandapam_dimensions: str | None = None  # Dimensions or Stage Size
    mandapam_package_price: str | None = None  # Package Price
    mandapam_setup_charges: str | None = None  # Setup & Dismantling Charges
    mandapam_venue_requirements: str | None = None  # Venue Requirements & Service Area
    mandapam_setup_time: str | None = None  # Setup Time & Event Duration
    mandapam_available_dates: str | None = None  # Available Event Dates


# ---------- Wedding Dress ----------
class WeddingDressDetailsRequest(BaseModel):
    product_name: str | None = None  # Product Name
    dress_category: str | None = None  # Dress Category
    for_whom: list | None = None  # For Whom
    dress_type: str | None = None  # Dress Type
    product_description: str | None = None  # Short Product Description
    available_sizes: str | None = None  # Available Sizes or Measurements
    colour: str | None = None  # Colour
    fabric_material: str | None = None  # Fabric / Material
    readymade_or_customised: list | None = None  # Ready-made or Customised
    stock_quantity: str | None = None  # Stock Quantity / Number of Rental Pieces
    alteration_availability: list | None = None  # Alteration Availability
    listing_type: list | None = None  # Listing Type
    selling_price: str | None = None  # Selling Price
    rental_price: str | None = None  # Rental Price
    rental_duration: str | None = None  # Rental Duration & Rental Terms
    security_deposit: str | None = None  # Security Deposit for Rentals
    stitching_charges: str | None = None  # Customisation / Stitching Charges
    discounted_price: str | None = None  # Discounted Price
    delivery_areas: str | None = None  # Delivery Areas
    order_processing_time: str | None = None  # Order Processing Time
    return_policy: str | None = None  # Return, Exchange & Cancellation Policy


# ---------- Photography ----------
class PhotographyDetailsRequest(BaseModel):
    service_type: list | None = None  # Photography, Videography or Both
    services: list | None = None  # Select one or more services
    package_name: str | None = None  # Package Name
    package_price: str | None = None  # Package Price
    coverage_duration: str | None = None  # Duration of Coverage
    team_size: str | None = None  # Number of Photographers & Videographers Included
    events_covered: str | None = None  # Events Covered
    deliverables: str | None = None  # Deliverables Included
    additional_hour_charges: str | None = None  # Additional Hour / Day Charges
    travel_charges: str | None = None  # Travel & Accommodation Charges
    edited_photos_count: str | None = None  # Estimated Number of Edited Photos
    video_deliverables: str | None = None  # Video Deliverables
    album_included: list | None = None  # Album Included or Not
    delivery_method: str | None = None  # Digital Delivery Method
    delivery_timeline: str | None = None  # Expected Delivery Timeline
    revision_policy: str | None = None  # Editing & Revision Policy
    raw_footage_charges: str | None = None  # Raw Footage Availability & Charges
    portfolio_links: str | None = None  # Portfolio Images or Sample Video Links
    package_description: str | None = None  # Package Description
    available_dates: str | None = None  # Available Dates / Calendar
    booking_lead_time: str | None = None  # Booking Lead Time


# ---------- Tourism ----------
class TourismDetailsRequest(BaseModel):
    package_name: str | None = None  # Package Name
    package_type: str | None = None  # Package Type
    destination: str | None = None  # Destination
    package_duration: str | None = None  # Package Duration
    package_price: str | None = None  # Package Price
    package_inclusions: str | None = None  # Package Inclusions
    package_exclusions: str | None = None  # Package Exclusions
    travel_dates: str | None = None  # Travel Dates & Availability
    accommodation_details: str | None = None  # Accommodation Details
    transport_details: str | None = None  # Transport Details
    booking_payment_policy: str | None = None  # Booking & Payment Policy
    cancellation_policy: str | None = None  # Cancellation & Refund Policy
    vendor_verification: str | None = None  # Vendor Verification
    package_categories: list | None = None  # Package Categories
    honeymoon_destination: str | None = None  # Destination
    honeymoon_itinerary: str | None = None  # Travel Itinerary
    honeymoon_nights: str | None = None  # Number of Nights
    honeymoon_room_category: str | None = None  # Room Category
    honeymoon_private_transfers: str | None = None  # Private Transfers
    honeymoon_couple_activities: str | None = None  # Couple Activities
    honeymoon_meals: str | None = None  # Meals Included
    honeymoon_decorations: str | None = None  # Decorations & Special Arrangements
    honeymoon_price_per_couple: str | None = None  # Price Per Couple
    honeymoon_optional_upgrades: str | None = None  # Optional Upgrades
    domestic_cities_covered: str | None = None  # Cities Covered
    domestic_attractions: str | None = None  # Attractions Covered
    domestic_starting_point: str | None = None  # Starting Point
    domestic_pickup_location: str | None = None  # Pickup Location
    domestic_transport_type: str | None = None  # Transport Type
    domestic_sightseeing_schedule: str | None = None  # Sightseeing Schedule
    domestic_hotel_category: str | None = None  # Hotel Category
    domestic_meal_plan: str | None = None  # Meal Plan
    domestic_group_size: str | None = None  # Group Size
    domestic_price: str | None = None  # Per Person / Per Couple Price
    intl_country: str | None = None  # Country
    intl_cities: str | None = None  # Cities
    intl_itinerary: str | None = None  # International Travel Itinerary
    intl_flight_details: str | None = None  # Flight Inclusion Details
    intl_baggage_conditions: str | None = None  # Baggage Conditions
    intl_visa_assistance: str | None = None  # Visa Assistance
    intl_visa_fee_inclusion: str | None = None  # Visa Fee Inclusion
    intl_travel_insurance: str | None = None  # Travel Insurance Inclusion
    intl_passport_requirements: str | None = None  # Passport Validity Requirements
    intl_entry_requirements: str | None = None  # Destination Entry Requirements
    custom_preferred_destination: str | None = None  # Preferred Destination
    custom_travel_dates: str | None = None  # Preferred Travel Dates
    custom_budget: str | None = None  # Budget Per Couple / Traveller
    custom_travellers: str | None = None  # Number of Travellers
    custom_trip_duration: str | None = None  # Trip Duration
    custom_preferred_hotels: str | None = None  # Preferred Hotels
    custom_preferred_activities: str | None = None  # Preferred Activities
    custom_preferred_transport: str | None = None  # Preferred Transport
    custom_quotation_validity: str | None = None  # Quotation Validity
    custom_itinerary_time: str | None = None  # Time Required to Prepare Itinerary


# ---------- DJ & Music ----------
class DjMusicDetailsRequest(BaseModel):
    entertainment_category: str | None = None  # Entertainment Category
    portfolio_links: str | None = None  # Portfolio / Demo Links
    pricing_type: str | None = None  # Pricing Type
    package_price: str | None = None  # Package Price
    performance_duration: str | None = None  # Performance Duration
    team_size: str | None = None  # Team Size
    equipment_included: str | None = None  # Equipment Included
    availability: str | None = None  # Availability
    venue_requirements: str | None = None  # Venue Requirements
    extra_charges: str | None = None  # Extra Charges
    booking_cancellation_policy: str | None = None  # Booking & Cancellation Policy
    dj_package_name: str | None = None  # DJ Package Name
    dj_performance_hours: str | None = None  # Performance Hours
    dj_sound_system: str | None = None  # Sound System & Speaker Details
    dj_mic_lighting: str | None = None  # Microphone & Lighting Details
    dj_indoor_outdoor: str | None = None  # Indoor / Outdoor Setup
    dj_power_requirements: str | None = None  # Power Requirements
    dj_music_preferences: str | None = None  # Music Preferences
    dj_song_requests: str | None = None  # Special Song Requests
    dj_overtime_charges: str | None = None  # Overtime Charges
    dj_equipment_hire_charges: str | None = None  # Equipment Hire Charges
    band_performance_type: str | None = None  # Performance Type
    band_languages: str | None = None  # Performance Languages
    band_performers: str | None = None  # Number of Performers
    band_instruments: str | None = None  # Instruments Used
    band_sets: str | None = None  # Number of Sets
    band_break_duration: str | None = None  # Break Duration
    band_total_duration: str | None = None  # Total Performance Duration
    band_song_requests: str | None = None  # Song Requests
    band_repertoire: str | None = None  # Repertoire Options
    band_sound_equipment: str | None = None  # Sound Equipment Details
    band_sound_technician: str | None = None  # Sound Technician Availability
    traditional_instruments: str | None = None  # Traditional Instruments
    traditional_performance_style: str | None = None  # Performance Style
    traditional_artists: str | None = None  # Number of Artists
    traditional_events_covered: str | None = None  # Ceremony / Event Types Covered
    traditional_duration: str | None = None  # Performance Duration
    traditional_travel_areas: str | None = None  # Travel Areas
    traditional_indoor_outdoor: str | None = None  # Indoor / Outdoor Suitability
    traditional_arrangements: str | None = None  # Required Arrangements
    act_type: str | None = None  # Act Type
    act_language: str | None = None  # Performance Language
    act_show_duration: str | None = None  # Show Duration
    act_performances: str | None = None  # Number of Performances
    act_costume_details: str | None = None  # Costume Details
    act_props: str | None = None  # Props Requirements
    act_rehearsal: str | None = None  # Rehearsal Requirements
    act_stage: str | None = None  # Stage Requirements
    act_green_room: str | None = None  # Green Room Requirements
    act_technical: str | None = None  # Technical Requirements


# ---------- Priest ----------
class PriestDetailsRequest(BaseModel):
    priest_category: str | None = None  # Service Category
    tradition_type: str | None = None  # Tradition / Ceremony Type
    languages: str | None = None  # Languages Spoken
    service_mode: str | None = None  # Service Mode
    pricing_method: str | None = None  # Pricing Method
    service_price: str | None = None  # Service Price
    availability: str | None = None  # Availability
    advance_booking: str | None = None  # Advance Booking Requirement
    materials_arrangements: str | None = None  # Materials & Arrangements
    travel_charges: str | None = None  # Travel Charges
    booking_payment_terms: str | None = None  # Booking & Payment Terms
    cancellation_policy: str | None = None  # Cancellation / Rescheduling Policy
    wedding_ritual_types: str | None = None  # Wedding Ritual Types
    other_wedding_rituals: str | None = None  # Other Wedding Rituals Performed
    ceremony_duration: str | None = None  # Ceremony Duration
    number_of_sessions: str | None = None  # Number of Sessions
    required_ceremony_details: str | None = None  # Required Ceremony Details
    auspicious_timing: str | None = None  # Auspicious Timing Consultation
    items_by_priest: str | None = None  # Items Provided by Priest
    items_by_family: str | None = None  # Items Arranged by Family
    ceremony_type: str | None = None  # Ceremony Type
    ritual_list: str | None = None  # Ritual List
    family_participation: str | None = None  # Required Family Participation
    setup_requirements: str | None = None  # Setup Requirements
    ceremony_materials: str | None = None  # Ceremony Materials
    additional_costs: str | None = None  # Additional Costs
    materials_supplied: str | None = None  # Materials Supplied by Provider
    pooja_kit: str | None = None  # Pooja Kit / Material Package
    material_cost: str | None = None  # Separate Material Cost
    setup_charges: str | None = None  # Setup Charges
    extra_travel_charges: str | None = None  # Travel Charges (Ritual Materials section)
    extra_session_charges: str | None = None  # Extra Session Charges
    additional_services: str | None = None  # Additional Services


# ---------- Bridal Makeup ----------
class BridalMakeupDetailsRequest(BaseModel):
    service_mode: str | None = None  # Service mode: salon, at-home or both
    package_name: str | None = None  # Package / service name
    pricing_type: str | None = None  # Pricing Type
    package_price: str | None = None  # Price per person or package
    services_included: list | None = None  # Services included in the price
    people_covered: str | None = None  # Number of people covered
    trial_makeup: str | None = None  # Trial makeup availability
    travel_charges: str | None = None  # Travel charges for at-home service
    extra_charges: str | None = None  # Extra charges for early-morning or additional services
    advance_payment_terms: str | None = None  # Advance payment terms
    portfolio_links: str | None = None  # Portfolio links / Instagram / Drive link
    package_description: str | None = None  # Service/package description
    makeup_styles: list | None = None  # Makeup style options
    custom_makeup_style: str | None = None  # Add custom style
    brands_used: list | None = None  # Products or brands used
    custom_brands: str | None = None  # Other brands used
    skin_consultation: str | None = None  # Skin sensitivity and allergy consultation process
    patch_test_offered: str | None = None  # Skin Allergy / Patch Test Offered
    hypoallergenic_products: str | None = None  # Hypoallergenic & Dermatologically Tested Products Used
    add_ons: list | None = None  # Lashes, hair accessories and other add-ons
    add_ons_notes: str | None = None  # Additional notes on accessories and add-ons
    photo_permission: str | None = None  # Clear photos of previous work, with appropriate permission


# ---------- Catering ----------
class CateringDetailsRequest(BaseModel):
    event_time: str | None = None  # Event Time
    number_of_people: str | None = None  # Number of Peoples
    charges_per_plate: str | None = None  # Charges Per Plate


# ---------- Mehendi ----------
class MehendiDetailsRequest(BaseModel):
    artist_name: str | None = None  # Artist Name
    service_provider_type: str | None = None  # Service Provider Type
    years_of_experience: str | None = None  # Years of Experience
    design_types: list | None = None  # Mehendi Design Types
    occasions: list | None = None  # Events & Occasions
    packages: list | None = None  # Mehendi Packages [{name, price, duration, description}]
    travel_option: str | None = None  # Travel Option
    working_start_time: str | None = None  # Working Start Time
    working_end_time: str | None = None  # Working End Time
    advance_amount: str | None = None  # Advance Booking Amount


# ---------- Accommodation ----------
class AccommodationDetailsRequest(BaseModel):
    accommodation_type: str | None = None  # Accommodation Type
    location: str | None = None  # Location
    rooms: list | None = None  # Room Packages [{name, price, count, description}]
    facilities: list | None = None  # Property Facilities
    check_in_time: str | None = None  # Check-in Time
    check_out_time: str | None = None  # Check-out Time


# ---------- Chef ----------
class ChefDetailsRequest(BaseModel):
    catering_type: str | None = None  # Catering Type
    package_name: str | None = None  # Package Name
    meal_type: str | None = None  # Meal Type
    veg_nonveg: str | None = None  # Veg / Non-Veg Selection
    menu_items: str | None = None  # Menu Items Included
    min_order_quantity: str | None = None  # Minimum Order Quantity / Guest Count
    price_per_person: str | None = None  # Price per Person or Plate
    min_order_value: str | None = None  # Minimum Order Value
    pricing_per_person_range: str | None = None  # Price per Person / Plate (range)
    guest_count_slabs: str | None = None  # Guest-Count Pricing Slabs
    advance_payment: str | None = None  # Advance Payment Amount or Percentage
    cancellation_policy: str | None = None  # Cancellation & Refund Policy
    booking_lead_time: str | None = None  # Booking Lead Time
    available_dates: str | None = None  # Available Dates / Availability
    extra_charges: str | None = None  # Extra Charges
    service_mode: str | None = None  # Service Mode
    max_guests: str | None = None  # Maximum Guests Catered per Event
    setup_included: str | None = None  # Setup & Serving Arrangements Included
    dining_equipment_included: str | None = None  # Plates, Banana Leaves & Dining Equipment Included
    serving_staff_included: str | None = None  # Serving Staff Included
    package_description: str | None = None  # Package Description
    fssai_details: str | None = None  # FSSAI Registration / Licence Details


# ---------- Rental Jewells ----------
class RentalJewellsDetailsRequest(BaseModel):
    product_name: str | None = None  # Jewellery Set / Product Name
    jewellery_category: str | None = None  # Jewellery Category
    jewellery_type: str | None = None  # Jewellery Type
    items_included: str | None = None  # Items Included in the Set
    product_description: str | None = None  # Product Description
    material_finish: str | None = None  # Material and Finish
    colour: str | None = None  # Colour
    number_of_pieces: str | None = None  # Number of Pieces Included
    size: str | None = None  # Size or Measurements
    weight: str | None = None  # Weight
    condition: list | None = None  # Condition
    available_as: list | None = None  # Available as
    rental_price: str | None = None  # Rental Price
    rental_duration_unit: list | None = None  # Rental Duration Unit
    rental_duration: str | None = None  # Rental Duration (hours / days)
    security_deposit: str | None = None  # Refundable Security Deposit
    late_return_charges: str | None = None  # Late-Return Charges
    damage_loss_policy: str | None = None  # Damage or Loss Policy
    cleaning_charges: str | None = None  # Cleaning Charges
    payment_cancellation_terms: str | None = None  # Payment & Cancellation Terms
    available_dates: str | None = None  # Available Rental Dates
    pickup_or_delivery: list | None = None  # Pickup or Delivery Option
    pickup_location: str | None = None  # Pickup Location or Delivery Areas
    return_deadline: str | None = None  # Return Deadline and Return Method
    booking_notice: str | None = None  # Booking Notice Required
    stock_quantity: str | None = None  # Stock Quantity / Number of Identical Sets Available


# ---------- Transports ----------
class TransportDetailsRequest(BaseModel):
    transport_service_type: str | None = None  # Transport service type
    vendor_verification: str | None = None  # Vendor verification details
    vehicle_category: str | None = None  # Vehicle category
    make_model: str | None = None  # Make and model
    manufacturing_year: str | None = None  # Manufacturing year
    seating_capacity: str | None = None  # Seating capacity
    registration_number: str | None = None  # Vehicle registration number
    air_conditioning: str | None = None  # Air conditioning availability
    driver_option: str | None = None  # Chauffeur-driven or self-drive option
    vehicle_photo_permission: str | None = None  # Vehicle photos permission
    package_name: str | None = None  # Package name
    pricing_model: str | None = None  # Pricing Model
    package_price: str | None = None  # Package price
    min_booking_duration: str | None = None  # Minimum booking duration
    km_included: str | None = None  # Kilometres included
    extra_km_charges: str | None = None  # Extra kilometre charges
    extra_hour_charges: str | None = None  # Extra hour charges
    driver_charges: str | None = None  # Driver charges
    decoration_charges: str | None = None  # Decoration charges
    toll_parking_policy: str | None = None  # Toll, parking and interstate charges
    advance_payment_policy: str | None = None  # Advance payment and cancellation policy
    available_dates_slots: str | None = None  # Available dates and time slots
    pickup_location: str | None = None  # Pickup location
    destination_route: str | None = None  # Destination or service route
    service_coverage_area: str | None = None  # Service coverage area
    vehicles_available: str | None = None  # Vehicles available
    booking_notice: str | None = None  # Booking notice
    waiting_time_charges: str | None = None  # Waiting-time charges


# ---------- Service Provider ----------
class HouseholdServiceDetailsRequest(BaseModel):
    household_category: str | None = None  # Service Category
    pricing_method: str | None = None  # Pricing Method
    starting_price: str | None = None  # Starting Price / Rate Card
    base_location: str | None = None  # Base Location
    pin_codes_served: str | None = None  # Areas / PIN Codes Served
    service_mode: str | None = None  # Service Mode
    working_days: str | None = None  # Working Days
    working_hours: str | None = None  # Working Hours
    booking_calendar: str | None = None  # Booking Calendar
    min_booking_notice: str | None = None  # Minimum Booking Notice
    urgent_service: str | None = None  # Urgent Service Availability
    equipment_materials: str | None = None  # Equipment & Materials
    equipment_details: str | None = None  # Equipment Details
    extra_charges: str | None = None  # Extra Charges
    cancellation_policy: str | None = None  # Cancellation Policy
    contact_verification: str | None = None  # Contact Verification
    identity_verification: str | None = None  # Identity Verification
    qualifications: str | None = None  # Qualifications / Licences


# ---------- Card Printing ----------
class CardPrintingDetailsRequest(BaseModel):
    printing_category: str | None = None  # Service Category
    product_name: str | None = None  # Product / Service Name
    pricing: str | None = None  # Pricing
    min_order_quantity: str | None = None  # Minimum Order Quantity
    customisation_options: str | None = None  # Customisation Options
    processing_time: str | None = None  # Processing Time
    delivery_area: str | None = None  # Delivery / Service Area
    payment_cancellation_policy: str | None = None  # Payment and Cancellation Policy
    order_status: str | None = None  # Availability and Order Status
    estimated_delivery_date: str | None = None  # Estimated Delivery Date
    sub_categories: list | None = None  # Selected sub categories
    card_size: str | None = None  # Card Size
    paper_type: str | None = None  # Paper Type and Finish
    price_discounts: str | None = None  # Price and Quantity Discounts
    printing_type: str | None = None  # Printing Type
    envelope_details: str | None = None  # Envelope Details
    additional_charges: str | None = None  # Additional Charges
    invitation_format: str | None = None  # Invitation Format
    languages_themes: str | None = None  # Languages and Design Themes
    sharing_options: str | None = None  # Delivery and Sharing Options
    number_of_revisions: str | None = None  # Number of Revisions
    digital_delivery_format: str | None = None  # Delivery Time and Final File Format
    video_duration: str | None = None  # Video Duration
    video_resolution: str | None = None  # Video Resolution
    animation_style: str | None = None  # Animation Style, Music and Language
    video_event_details: str | None = None  # Names, Event Details and Photos
    video_revision_format: str | None = None  # Revision Limits and Delivery Format
    video_extra_charges: str | None = None  # Extra Charges
    board_type: str | None = None  # Board / Print Type
    board_size_material: str | None = None  # Size and Material
    board_usage_type: str | None = None  # Usage Type
    board_stand_details: str | None = None  # Stand Details
    board_price_installation: str | None = None  # Price and Installation Charges
    board_delivery_setup: str | None = None  # Delivery, Setup and Collection


# ---------- Event Management ----------
class EventManagementDetailsRequest(BaseModel):
    services_offered: str | None = None  # Services Offered
    package_details: str | None = None  # Package Name and Description
    pricing_type: str | None = None  # Pricing Type
    pricing_details: str | None = None  # Pricing Details
    events_covered: str | None = None  # Events Covered
    guest_capacity: str | None = None  # Guest Capacity
    availability: str | None = None  # Availability
    available_dates: str | None = None  # Available Dates
    planning_timeline: str | None = None  # Planning Timeline
    portfolio: str | None = None  # Portfolio
    payment_policy: str | None = None  # Payment Policy
    cancellation_policy: str | None = None  # Cancellation and Rescheduling Policy
    extra_charges: str | None = None  # Extra Charges
    sub_categories: list | None = None  # Selected sub categories
    budget_planning: str | None = None  # Budget Planning
    vendor_coordination: str | None = None  # Vendor Coordination
    venue_selection: str | None = None  # Venue Selection
    decoration_coordination: str | None = None  # Decoration Coordination
    catering_coordination: str | None = None  # Catering Coordination
    photography_entertainment: str | None = None  # Photography and Entertainment
    guest_management: str | None = None  # Guest Management
    event_day_supervision: str | None = None  # Event-day Supervision
    inclusions_exclusions: str | None = None  # Package Inclusions and Exclusions
    number_of_coordinators: str | None = None  # Number of Coordinators
    hours_of_service: str | None = None  # Hours of Service
    number_of_events: str | None = None  # Number of Events Covered
    schedule_management: str | None = None  # Wedding-day Schedule Management
    vendor_arrival_coordination: str | None = None  # Vendor Arrival Coordination
    setup_coordination: str | None = None  # Setup Coordination
    overtime_charges: str | None = None  # Overtime Charges
    destinations_served: str | None = None  # Destinations Served
    destination_guest_count: str | None = None  # Guest Count
    accommodation_coordination: str | None = None  # Accommodation Coordination
    travel_arrangements: str | None = None  # Travel and Transport Arrangements
    destination_vendor_arrangements: str | None = None  # Destination Vendor Arrangements
    travel_accommodation_costs: str | None = None  # Travel and Accommodation Costs
    permits_venue_requirements: str | None = None  # Permits and Venue Requirements
    additional_destination_charges: str | None = None  # Additional Destination Charges


# ---------- Boutiuqe ----------
class BoutiqueDetailsRequest(BaseModel):
    boutique_category: str | None = None  # Service Category
    pricing_method: str | None = None  # Pricing Method
    starting_price: str | None = None  # Starting Price / Rate Card
    processing_time: str | None = None  # Processing Time
    order_capacity: str | None = None  # Order Capacity
    booking_availability: str | None = None  # Booking Availability
    customer_material_policy: str | None = None  # Customer Material Policy
    measurement_method: str | None = None  # Measurement / Fitting Method
    advance_payment_terms: str | None = None  # Advance & Payment Terms
    cancellation_policy: str | None = None  # Cancellation & Alteration Policy
    delivery_collection: str | None = None  # Delivery / Collection
    delivery_charges: str | None = None  # Delivery Charges
    garment_type: str | None = None  # Garment Type
    stitching_style: str | None = None  # Stitching Style
    neckline_sleeve_options: str | None = None  # Neckline / Sleeve Options
    lining_padding: str | None = None  # Lining / Cups / Padding
    fitting_appointments: str | None = None  # Measurement & Fitting Appointments
    trial_count: str | None = None  # Trial Count
    alteration_charges: str | None = None  # Alteration Charges
    aari_design_type: str | None = None  # Design Type
    aari_work_area: str | None = None  # Work Area / Coverage
    aari_materials: str | None = None  # Materials Used
    aari_price: str | None = None  # Aari Work Price
    aari_working_days: str | None = None  # Estimated Working Days
    aari_design_approval: str | None = None  # Design Approval
    embroidery_method: str | None = None  # Embroidery Method
    embroidery_fabric: str | None = None  # Fabric / Garment Accepted
    embroidery_design_size: str | None = None  # Design Size
    embroidery_stitch_style: str | None = None  # Stitch Style
    embroidery_colours: str | None = None  # Colour Choices
    embroidery_price: str | None = None  # Embroidery Price
    material_responsibility: str | None = None  # Material Responsibility


# ---------- Hotels & Rooms ----------
class HotelDetailsRequest(BaseModel):
    property_category: str | None = None  # Choose Property Type
    property_type: str | None = None  # Property Type
    google_maps_location: str | None = None  # Google Maps Location
    room_type: str | None = None  # Room Type
    room_capacity: str | None = None  # Room Capacity
    bed_configuration: str | None = None  # Bed Configuration
    extra_bed_charges: str | None = None  # Extra Bed Charges
    available_rooms: str | None = None  # Available Rooms
    price_per_night: str | None = None  # Price Per Room / Night
    meal_inclusion: str | None = None  # Breakfast / Meal Inclusion
    taxes_fees: str | None = None  # Applicable Taxes & Fees
    check_in_time: str | None = None  # Check-in Time
    check_out_time: str | None = None  # Check-out Time
    early_late_checkout: str | None = None  # Early / Late Checkout
    air_conditioning: str | None = None  # Air Conditioning
    wifi: str | None = None  # Wi-Fi
    parking: str | None = None  # Parking
    lift: str | None = None  # Lift Facility
    hot_water: str | None = None  # Hot Water
    other_amenities: str | None = None  # Other Amenities
    available_dates: str | None = None  # Available Dates
    advance_payment: str | None = None  # Advance Payment
    payment_deadline: str | None = None  # Payment Deadline
    booking_confirmation: str | None = None  # Booking Confirmation
    cancellation_deadline: str | None = None  # Cancellation Deadline
    cancellation_policy: str | None = None  # Cancellation & Refund Policy
    guest_policies: str | None = None  # Guest Policies
    property_registration: str | None = None  # Business / Property Registration
    licence_details: str | None = None  # Licence Details
    verification_documents: str | None = None  # Verification Documents
    property_accommodation: str | None = None  # Property Accommodation
    bathroom_facility: str | None = None  # Bathroom Facility
    kitchen_access: str | None = None  # Kitchen Access
    max_group_capacity: str | None = None  # Maximum Group Capacity
    group_packages: str | None = None  # Wedding / Group Packages
    meal_plans: str | None = None  # Meal Plans
    event_venue: str | None = None  # Event Venue Availability
    transport_facilities: str | None = None  # Transport Facilities
    host_checkin_arrangements: str | None = None  # Host Contact & Check-in Arrangements
    house_rules: str | None = None  # House Rules


# ---------- Wholesale ----------
class WholesaleDetailsRequest(BaseModel):
    map_location: str | None = None  # Map Location
    seller_type: str | None = None  # Seller Type
    product_category: str | None = None  # Product Category
    product_name: str | None = None  # Product Name
    product_description: str | None = None  # Product Description
    selling_price: str | None = None  # Selling Price
    min_order_quantity: str | None = None  # Minimum Order Quantity
    wholesale_pricing: str | None = None  # Wholesale Pricing
    stock_availability: str | None = None  # Stock Availability
    delivery_details: str | None = None  # Delivery Details
    dispatch_time: str | None = None  # Estimated Dispatch Time
    return_policy: str | None = None  # Return / Exchange Policy
    payment_terms: str | None = None  # Payment Terms
    seller_verification: str | None = None  # Seller Verification
    bridal_sizes: str | None = None  # Available Sizes
    bridal_size_chart: str | None = None  # Size Chart Details
    bridal_fabric: str | None = None  # Fabric Type
    bridal_colours: str | None = None  # Available Colours
    bridal_design_details: str | None = None  # Design Details
    bridal_readymade_custom: str | None = None  # Ready-made or Custom-made
    bridal_alteration_options: str | None = None  # Alteration Options
    bridal_alteration_charges: str | None = None  # Alteration Charges
    bridal_stock_quantity: str | None = None  # Stock Quantity
    bridal_dispatch_time: str | None = None  # Dispatch Time
    jewellery_material: str | None = None  # Material Type
    jewellery_dimensions: str | None = None  # Item Dimensions
    jewellery_set_contents: str | None = None  # Set Contents
    jewellery_quantity: str | None = None  # Available Quantity
    jewellery_classification: str | None = None  # Gold / Silver / Imitation Classification
    jewellery_weight: str | None = None  # Product Weight
    jewellery_care: str | None = None  # Care Instructions
    jewellery_return_conditions: str | None = None  # Return Conditions
    footwear_size_shade: str | None = None  # Size / Shade
    footwear_brand: str | None = None  # Brand Name
    footwear_variant: str | None = None  # Product Variant
    footwear_expiry: str | None = None  # Expiry Date / Shelf Life
    footwear_manufacturer: str | None = None  # Manufacturer Details
    footwear_labels: str | None = None  # Required Product Labels
    footwear_warranty: str | None = None  # Warranty Details
    footwear_authenticity: str | None = None  # Authenticity Details
    footwear_hygiene_returns: str | None = None  # Hygiene-related Return Restrictions
    fabric_composition: str | None = None  # Fabric Composition
    fabric_width: str | None = None  # Fabric Width
    fabric_price: str | None = None  # Price Per Metre / Roll / Bundle
    fabric_min_quantity: str | None = None  # Minimum Quantity
    fabric_bundle_size: str | None = None  # Bundle Size
    fabric_bulk_discounts: str | None = None  # Bulk Discounts
    fabric_cutting: str | None = None  # Cutting Arrangements
    fabric_packing: str | None = None  # Packing Arrangements
    fabric_shipping: str | None = None  # Shipping Arrangements


# ---------- Return Gift ----------
class ReturnGiftDetailsRequest(BaseModel):
    business_experience: str | None = None  # Business Experience
    gift_categories: list | None = None  # Gift Categories
    products: list | None = None  # Products [{product_name, product_description, product_category, price_per_piece, image_details}]
    customization_available: str | None = None  # Customization Available
    customization_options: str | None = None  # Customization Options
    gift_packaging: str | None = None  # Gift Packaging
    customization_details: str | None = None  # Special Customization Details
    bulk_orders: str | None = None  # Bulk Orders Available
    min_order_quantity: str | None = None  # Minimum Order Quantity
    max_order_quantity: str | None = None  # Maximum Order Quantity
    delivery_available: str | None = None  # Delivery Available
    delivery_areas: str | None = None  # Delivery Areas
    preparation_time: str | None = None  # Preparation Time
    advance_booking: str | None = None  # Advance Booking Required
    advance_payment_details: str | None = None  # Advance Payment Details
    instagram_profile: str | None = None  # Instagram Profile
    website_link: str | None = None  # Website Link
    additional_details: str | None = None  # Additional Details


# ---------- Food ----------
class FoodDetailsRequest(BaseModel):
    business_type: str | None = None  # Business Type
    years_of_experience: str | None = None  # Years of Experience
    package_name: str | None = None  # Package Name
    pricing_type: str | None = None  # Food Pricing Type
    min_order_quantity: str | None = None  # Minimum Order Quantity
    max_serving_capacity: str | None = None  # Maximum Serving Capacity
    package_description: str | None = None  # Package Description
    availability: str | None = None  # Availability
    advance_booking_period: str | None = None  # Advance Booking Period
    extra_charges: str | None = None  # Extra Charges
    food_categories: list | None = None  # Selected packages (Veg / Non-Veg / Snacks / Traditional)
    food_image_links: str | None = None  # Food Image Links
    menu_link: str | None = None  # Menu / Brochure Link
    previous_events: str | None = None  # Previous Event Details
    payment_policy: str | None = None  # Payment Policy
    cancellation_policy: str | None = None  # Cancellation Policy
    veg_package_name: str | None = None  # Veg Package Name
    veg_package_price: str | None = None  # Veg Package Price
    breakfast_menu: str | None = None  # Breakfast Menu
    lunch_menu: str | None = None  # Lunch Menu
    dinner_menu: str | None = None  # Dinner Menu
    special_veg_items: str | None = None  # Special Veg Items
    veg_inclusions: str | None = None  # Veg Package Inclusions
    nonveg_package_name: str | None = None  # Non-Veg Package Name
    nonveg_package_price: str | None = None  # Non-Veg Package Price
    chicken_varieties: str | None = None  # Chicken Varieties
    mutton_varieties: str | None = None  # Mutton Varieties
    seafood_varieties: str | None = None  # Fish & Seafood Varieties
    egg_varieties: str | None = None  # Egg Varieties
    special_nonveg_items: str | None = None  # Special Non-Veg Items
    nonveg_inclusions: str | None = None  # Non-Veg Package Inclusions
    snacks_package_name: str | None = None  # Snacks Package Name
    snacks_price: str | None = None  # Snacks Price
    snacks_varieties: str | None = None  # Snacks Varieties
    beverage_varieties: str | None = None  # Beverage Varieties
    snacks_special_items: str | None = None  # Special Items
    traditional_package_name: str | None = None  # Traditional Package Name
    traditional_price: str | None = None  # Traditional Food Price
    banana_leaf_meals: str | None = None  # Banana Leaf Meals
    festival_special_food: str | None = None  # Festival Special Food
    traditional_sweets: str | None = None  # Traditional Sweets & Desserts
    special_traditional_dishes: str | None = None  # Special Traditional Dishes

