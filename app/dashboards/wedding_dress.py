from app.dashboards.common import format_rupees, active_items, unique_values

RENTAL = "Rental"
PURCHASE = "Purchase"
BOTH = "Rental & Purchase"

# Same order as the app's Dress Category dropdown
DRESS_CATEGORIES = ["Bridal Lehenga", "Wedding Saree", "Groom Sherwani", "Reception Gown"]

# Sizes are shown in this order, others (Custom, Free Size ...) come last
SIZE_ORDER = ["XS", "S", "M", "L", "XL", "XXL", "XXXL"]


def rental_unit(price_unit: str | None) -> str:
    # "rental / 3 days" -> "3 Days"
    if not price_unit:
        return ""
    text = price_unit.split("/")[-1].strip()
    return text.title()


def get_sizes(dresses: list) -> list:
    # "S, M, L" + "M, XL, Custom" -> ["S", "M", "L", "XL", "Custom"]
    sizes = []
    for dress in dresses:
        for size in (dress.sizes or "").split(","):
            size = size.strip()
            if size and size.upper() not in [s.upper() for s in sizes]:
                sizes.append(size.upper() if size.upper() in SIZE_ORDER else size)

    standard = [s for s in SIZE_ORDER if s in sizes]
    others = [s for s in sizes if s not in SIZE_ORDER]
    return standard + others


def wedding_dress_overview(user, dresses: list):
    """Wedding Dress panel: 'Bridal & Groom Outfit Inventory'."""
    active = active_items(dresses)

    # ---------- Rental Starting ----------
    rentals = [d for d in active if d.listing_type in [RENTAL, BOTH]]
    if rentals:
        cheapest = min(rentals, key=lambda d: d.price)
        unit = rental_unit(cheapest.price_unit)
        rental_text = f"{format_rupees(cheapest.price)} / {unit}" if unit else format_rupees(cheapest.price)
    else:
        rental_text = "Not added"

    # ---------- Purchase Range ----------
    purchase_prices = [d.price for d in active if d.listing_type in [PURCHASE, BOTH]]
    if not purchase_prices:
        purchase_text = "Not added"
    elif min(purchase_prices) == max(purchase_prices):
        purchase_text = format_rupees(purchase_prices[0])
    else:
        purchase_text = f"{format_rupees(min(purchase_prices))} – {format_rupees(max(purchase_prices))}"

    # ---------- Sizes & Stock ----------
    sizes = get_sizes(active)
    ready_stock = sum(d.stock_count or 0 for d in dresses if d.is_available)

    metrics = [
        {"label": "Rental Starting", "value": rental_text},
        {"label": "Purchase Range", "value": purchase_text},
        {"label": "Available Sizes", "value": ", ".join(sizes) or "Not added"},
        {"label": "Ready Stock", "value": f"{ready_stock} Outfits Ready" if ready_stock else "Out of stock" if dresses else "Not added"},
    ]

    # ---------- Profile details card ----------
    types = unique_values(active, "listing_type")
    has_rental = RENTAL in types or BOTH in types
    has_purchase = PURCHASE in types or BOTH in types

    if has_rental and has_purchase:
        listing_mode = "Rental & Purchase"
    elif has_rental:
        listing_mode = "Rental Only"
    elif has_purchase:
        listing_mode = "Purchase Only"
    else:
        listing_mode = "Not added"

    added = unique_values(active, "dress_category")
    categories = [c for c in DRESS_CATEGORIES if c in added]

    details = {
        "Dress Categories": ", ".join(categories) or "Not added",
        "Available Sizes": metrics[2]["value"],
        "Listing Mode": listing_mode,
        "Total In-Stock": metrics[3]["value"],
    }

    return "Bridal & Groom Outfit Inventory", metrics, details