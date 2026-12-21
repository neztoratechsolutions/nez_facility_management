import os

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.database import Base, engine
from app.models import user, vendor_details, vendor_image  
from app.routers import auth, profile, vendor, vendor_images, services

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Marriage API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Uploaded images: http://localhost:8000/uploads/vendor_images/<file>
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
app.include_router(vendor_images.router)
app.include_router(services.router)

