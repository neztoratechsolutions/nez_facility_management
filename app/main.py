import os

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.database import Base, engine
from app.models import user, vendor_items as vendor_items_models, wishlist, cart  # noqa: F401  (creates the tables)
from app.routers import auth, profile, vendor, vendor_items, services
from app.routers import wishlist as wishlist_router
from app.routers import cart as cart_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Marriage API")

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
app.include_router(services.router)
app.include_router(wishlist_router.router)
app.include_router(cart_router.router)
app.include_router(vendor_items.router)