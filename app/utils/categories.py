from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.category import Category

# ==========================================================
# 22 SERVICE CATEGORIES  (id, name)
# Same names as the app. These rows are added to the
# "categories" table automatically when the server starts.
# Do not change the ids, users / items are linked using them.
# ==========================================================

CATEGORY_LIST = [
    (1, "Event Hall"),
    (2, "Decoration"),
    (3, "Wedding Dress"),
    (4, "Photography"),
    (5, "Tourism"),
    (6, "DJ & Music"),
    (7, "Priest"),
    (8, "Bridal Makeup"),
    (9, "Catering"),
    (10, "Mehendi"),
    (11, "Accommodation"),
    (12, "Chef"),
    (13, "Rental Jewells"),
    (14, "Transports"),
    (15, "Service Provider"),
    (16, "Card Printing"),
    (17, "Event Management"),
    (18, "Boutiuqe"),
    (19, "Hotels & Rooms"),
    (20, "Wholesale"),
    (21, "Return Gift"),
    (22, "Food"),
]

# "Event Hall" -> 1
CATEGORY_IDS = {name: category_id for category_id, name in CATEGORY_LIST}

# 1 -> "Event Hall"
CATEGORY_NAMES = {category_id: name for category_id, name in CATEGORY_LIST}


def seed_categories(db: Session):
    """Insert missing categories (runs on server start)."""
    existing = {row.id for row in db.query(Category.id).all()}
    for category_id, name in CATEGORY_LIST:
        if category_id not in existing:
            db.add(Category(id=category_id, name=name))
    db.commit()


def get_category_id(name: str | None):
    # "Event Hall" -> 1  (None if not found)
    return CATEGORY_IDS.get(name)


def category_name_by_id(category_id: int | None):
    # 1 -> "Event Hall"  (None if not found, no db query)
    return CATEGORY_NAMES.get(category_id)


def get_category_name(category_id: int, db: Session) -> str:
    # 1 -> "Event Hall"  (404 if wrong id)
    category = db.query(Category).filter(
        Category.id == category_id,
        Category.is_active.is_(True)
    ).first()

    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    return category.name