from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.models.cart import Cart
from app.models.vendor_items import CATEGORY_ITEM_MODELS
from app.utils.categories import get_category_name, category_name_by_id
from app.schemas.cart import CartListResponse, CartActionResponse

router = APIRouter(prefix="/cart", tags=["Cart (Customer)"])


def cart_count(user_id: int, db: Session) -> int:
    return db.query(Cart).filter(Cart.user_id == user_id).count()


def item_to_dict(item):
    return {column.name: getattr(item, column.name) for column in item.__table__.columns}


# ==========================================================
# GET MY CART  (Cart page + Estimated Total, search box = ?search=)
# ==========================================================

@router.get("", status_code=200, response_model=CartListResponse)
def get_my_cart(
    search: str | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    rows = db.query(Cart).filter(Cart.user_id == current_user.id).order_by(Cart.id.desc()).all()

    # Load items category wise (one query per category)
    items_map = {}
    for category_id in {row.category_id for row in rows}:
        model = CATEGORY_ITEM_MODELS.get(category_name_by_id(category_id))
        ids = [row.item_id for row in rows if row.category_id == category_id]
        if model and ids:
            for item in db.query(model).filter(model.id.in_(ids)).all():
                items_map[(category_id, item.id)] = item

    vendor_ids = {row.vendor_id for row in rows}
    vendors = {}
    if vendor_ids:
        vendors = {
            vendor.id: vendor
            for vendor in db.query(User).filter(User.id.in_(vendor_ids), User.is_active.is_(True)).all()
        }

    text = search.strip().lower() if search and search.strip() else None

    items = []
    total = 0
    for row in rows:
        item = items_map.get((row.category_id, row.item_id))
        category = category_name_by_id(row.category_id)
        vendor = vendors.get(row.vendor_id)
        if not item or not vendor:
            continue

        if text and text not in f"{item.title} {vendor.business_name} {category}".lower():
            continue

        # Items the vendor switched off are shown but not counted in the total
        if item.is_available:
            total += item.price

        items.append({
            "cart_id": row.id,
            "category_id": row.category_id,
            "category": category,
            "item_id": item.id,
            "title": item.title,
            "price": item.price,
            "price_unit": item.price_unit,
            "image_url": item.image_url,
            "is_available": item.is_available,
            "item": item_to_dict(item),
            "vendor": {
                "id": vendor.id,
                "business_name": vendor.business_name,
                "category": vendor.service_category,
                "service_areas": vendor.service_areas
            }
        })

    return {
        "total_items": len(items),
        "estimated_total": total,
        "items": items
    }


# ==========================================================
# ADD PACKAGE / PRODUCT TO CART
# Eg: POST /cart/2/3   (category id + item id)
# ==========================================================

@router.post("/{category_id}/{item_id}", status_code=201, response_model=CartActionResponse)
def add_to_cart(
    category_id: int,
    item_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    category = get_category_name(category_id, db)
    model = CATEGORY_ITEM_MODELS[category]

    item = (
        db.query(model)
        .join(User, User.id == model.vendor_id)
        .filter(model.id == item_id, User.is_active.is_(True))
        .first()
    )

    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    if not item.is_available:
        raise HTTPException(status_code=400, detail="This item is not available now")

    if item.vendor_id == current_user.id:
        raise HTTPException(status_code=400, detail="You cannot add your own item to cart")

    exists = db.query(Cart).filter(
        Cart.user_id == current_user.id,
        Cart.category_id == category_id,
        Cart.item_id == item_id
    ).first()
    if exists:
        raise HTTPException(status_code=409, detail="Already in your cart")

    row = Cart(user_id=current_user.id, vendor_id=item.vendor_id, category_id=category_id, item_id=item_id)
    db.add(row)
    db.commit()
    db.refresh(row)

    return {
        "message": "Added to cart",
        "cart_id": row.id,
        "total_items": cart_count(current_user.id, db)
    }


# ==========================================================
# REMOVE ONE FROM CART  (cart_id from GET /cart)
# ==========================================================

@router.delete("/{cart_id}", status_code=200, response_model=CartActionResponse)
def remove_from_cart(
    cart_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    row = db.query(Cart).filter(Cart.id == cart_id, Cart.user_id == current_user.id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Not in your cart")

    db.delete(row)
    db.commit()

    return {
        "message": "Removed from cart",
        "cart_id": cart_id,
        "total_items": cart_count(current_user.id, db)
    }


# ==========================================================
# CLEAR CART
# ==========================================================

@router.delete("", status_code=200, response_model=CartActionResponse)
def clear_cart(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    db.query(Cart).filter(Cart.user_id == current_user.id).delete()
    db.commit()

    return {
        "message": "Cart cleared",
        "total_items": 0
    }