
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User


router = APIRouter(
    prefix="/customers",
    tags=["Customer Management"]
)

def check_super_admin(user: User):

    if user.account_type != "superadmin":
        raise HTTPException(status_code=403,
                            detail="Only Super Admin can access customer details"
        )

@router.get("")
def get_customers(

    search: str = None,

    account_status: str = Query(
        "all",
        pattern="^(all|active|inactive)$"
    ),

    db: Session = Depends(get_db),

    current_user: User = Depends(get_current_user)

):
    check_super_admin(current_user)

    query = db.query(User).filter(
        User.account_type == "customer"
    )
    if search and search.strip():

        value = f"%{search.strip()}%"

        query = query.filter(
            or_(
                User.name.ilike(value),
                User.email.ilike(value),
                User.phone.ilike(value),
                User.city.ilike(value),
                User.pincode.ilike(value)
            )
        )

    if account_status == "active":

        query = query.filter(
            User.is_active.is_(True)
        )

    elif account_status == "inactive":

        query = query.filter(
            User.is_active.is_(False)
        )

    customers = query.order_by(
        User.created_at.desc()
    ).all()


    if not customers:

        return {
            "message": "No customers found",
            "filters": {
                "search": search,
                "account_status": account_status
            },
            "total_customers": 0,
            "customers": []
        }

    customer_details = []

    for customer in customers:
        customer_details.append({

            "customer_id": customer.id,
            "name": customer.name,
            "email": customer.email,
            "phone": customer.phone,
            "account_type": customer.account_type,
            "area": customer.area,
            "address_line": customer.address_line,
            "city": customer.city,
            "pincode": customer.pincode,
            "profile_image": customer.profile_image,
            "account_status": (
                "Active" if customer.is_active else "Inactive"
            ),
            "created_at": customer.created_at
        })

    return {

        "message": "Customers fetched successfully",
        "filters": {
            "search": search,
            "account_status": account_status
        },

        "total_customers": len(customer_details),
        "customers": customer_details

    }
