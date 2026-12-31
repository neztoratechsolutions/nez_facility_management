import os

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.database import Base, engine, SessionLocal
from app.utils.categories import seed_categories
from app.models import user, vendor_items as vendor_items_models, wishlist, cart  # noqa: F401  (creates the tables)
from app.models import booking, availability, review, notification  # noqa: F401
from app.models import category, token_blacklist  # noqa: F401
from app.routers import auth, profile, vendor, vendor_items, services
from app.routers import wishlist as wishlist_router
from app.routers import cart as cart_router
from app.routers import bookings, reviews, notifications, vendor_dashboard, packages
from app.routers import superadmin
from app.routers import subscription as subscription_router
from app.routers import commissions as commission_router
from app.routers import vendor_images
from app.routers import vendor_dashboard
from app.routers import service_reports
from app.routers import subscription_report
from app.routers import customer_detail

Base.metadata.create_all(bind=engine)

# Add the 22 categories to the categories table (only missing ones)
db = SessionLocal()
seed_categories(db)
db.close()

# Swagger section order
tags_order = [
    {"name": "Authentication"},
    {"name": "Service Provider"},
    {"name": "Event Hall", "description": "Event Hall vendor app: Dashboard, Manage (Halls), Bookings, Availability, More menu"},
    {"name": "Service Provider Items (Packages / Products)"},
]

app = FastAPI(title="Marriage API", openapi_tags=tags_order)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Uploaded images: http://<server>/uploads/item_images/<file>
os.makedirs("uploads", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")


# Send validation errors as a simple message
@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError):
    field = str(exc.errors()[0]["loc"][-1])

    if field == "email":
        message = "Enter a valid email address"
    else:
        message = f"Please enter a valid {field.replace('_', ' ')}"

    return JSONResponse(status_code=422, content={"detail": message})


app.include_router(auth.router)
app.include_router(profile.router)
app.include_router(vendor.router)
app.include_router(packages.router)
app.include_router(services.router)
app.include_router(service_reports.router)
app.include_router(subscription_report.router)
app.include_router(customer_detail.router)
app.include_router(wishlist_router.router)
app.include_router(cart_router.router)
app.include_router(vendor_items.router)
app.include_router(vendor_dashboard.router)
app.include_router(bookings.router)
app.include_router(reviews.router)
app.include_router(notifications.router)
app.include_router(superadmin.router)
app.include_router(subscription_router.router)
app.include_router(commission_router.router)