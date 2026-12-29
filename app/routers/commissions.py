
from datetime import datetime
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.models.commission import CategoryCommission
from app.models.category import Category

from app.schemas.commission import (
    CategoryCommissionCreate,
    CategoryCommissionUpdate,
    CategoryCommissionResponse
)

from app.dependencies import get_current_user


router = APIRouter(
    prefix="/commissions",
    tags=["Category Commissions"]
)

def verify_superadmin(current_user: User):

    if current_user.account_type != "superadmin":
        raise HTTPException(
            status_code=403,
            detail="Only Super Admin can perform this action"
        )

    if not current_user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Your account is inactive"
        )

    return current_user

@router.post(
    "/",
    response_model=CategoryCommissionResponse,
    status_code=201
)
def create_category_commission(
    data: CategoryCommissionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    verify_superadmin(current_user)

    category = db.query(Category).filter(
        Category.id == data.category_id
    ).first()

    if not category:
        raise HTTPException(
            status_code=404,
            detail="Service category not found"
        )

    existing = db.query(CategoryCommission).filter(
        CategoryCommission.category_id == data.category_id
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Commission already exists for this category"
        )

    commission = CategoryCommission(
        category_id=data.category_id,
        rate=data.rate,
        percentage=data.percentage,
        commission_type=data.commission_type,
        is_active=True
    )

    db.add(commission)
    db.commit()
    db.refresh(commission)

    return commission


@router.get("/")
def get_all_category_commissions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    verify_superadmin(current_user)

    commissions = db.query(
        CategoryCommission,
        Category
    ).join(
        Category,
        CategoryCommission.category_id == Category.id
    ).order_by(
        CategoryCommission.id.desc()
    ).all()

    result = []

    for commission, category in commissions:

        result.append({
            "id": commission.id,
            "category_id": commission.category_id,
            "category_name": category.name,
            "rate": commission.rate,
            "percentage": commission.percentage,
            "commission_type": commission.commission_type,
            "is_active": commission.is_active,
            "created_at": commission.created_at,
            "updated_at": commission.updated_at
        })

    return {
        "total": len(result),
        "commissions": result
    }



@router.get("/category/{category_id}")
def get_category_commission(
    category_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    verify_superadmin(current_user)

    result = db.query(
        CategoryCommission,
        Category
    ).join(
        Category,
        CategoryCommission.category_id == Category.id
    ).filter(
        CategoryCommission.category_id == category_id
    ).first()

    if not result:
        raise HTTPException(
            status_code=404,
            detail="Commission not found for this category"
        )

    commission, category = result

    return {
        "id": commission.id,
        "category_id": commission.category_id,
        "category_name": category.name,
        "rate": commission.rate,
        "percentage": commission.percentage,
        "commission_type": commission.commission_type,
        "is_active": commission.is_active,
        "created_at": commission.created_at,
        "updated_at": commission.updated_at
    }

@router.put("/{category_id}")
def update_category_commission(
    category_id: int,
    data: CategoryCommissionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    verify_superadmin(current_user)

    commission = db.query(CategoryCommission).filter(
        CategoryCommission.category_id == category_id
    ).first()

    if not commission:
        raise HTTPException(
            status_code=404,
            detail="Commission not found for this category"
        )

    update_data = data.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="Please provide at least one field to update"
        )

    for field, value in update_data.items():
        setattr(commission, field, value)

    commission.updated_at = datetime.utcnow()

    db.commit()
    db.refresh(commission)

    return {
        "message": "Category commission updated successfully",
        "commission": {
            "id": commission.id,
            "category_id": commission.category_id,
            "rate": commission.rate,
            "percentage": commission.percentage,
            "commission_type": commission.commission_type,
            "is_active": commission.is_active,
            "updated_at": commission.updated_at
        }
    }

@router.patch("/{category_id}/status")
def update_commission_status(
    category_id: int,
    is_active: bool,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    verify_superadmin(current_user)

    commission = db.query(CategoryCommission).filter(
        CategoryCommission.category_id == category_id
    ).first()

    if not commission:
        raise HTTPException(
            status_code=404,
            detail="Commission not found for this category"
        )

    commission.is_active = is_active
    commission.updated_at = datetime.utcnow()

    db.commit()
    db.refresh(commission)

    return {
        "message": "Commission status updated successfully",
        "category_id": category_id,
        "is_active": commission.is_active
    }
