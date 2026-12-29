from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from passlib.context import CryptContext

from app.database import get_db
from app.models.user import User
from app.schemas.superadmin import SuperAdminCreate

router = APIRouter(prefix="/auth", tags=["Super Admin"])

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


@router.post("/create-superadmin")
def create_superadmin(
    data: SuperAdminCreate,
    db: Session = Depends(get_db)
):
    existing_admin = db.query(User).filter(
        User.account_type == "superadmin"
    ).first()

    if existing_admin:
        raise HTTPException(
            status_code=400,
            detail="Super Admin already exists"
        )
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    if db.query(User).filter(User.phone == data.phone).first():
        raise HTTPException(
            status_code=400,
            detail="Phone number already registered"
        )
    hashed_password = pwd_context.hash(data.password)

    admin = User(
        name=data.name,
        phone=data.phone,
        email=data.email,
        password=hashed_password,
        account_type="superadmin",
        service_category=None,
        is_active=True
    )

    db.add(admin)
    db.commit()
    db.refresh(admin)

    return {
        "message": "Super Admin created successfully",
        "id": admin.id,
        "name": admin.name,
        "email": admin.email,
        "phone": admin.phone,
        "account_type": admin.account_type,
        "is_active": admin.is_active
    }