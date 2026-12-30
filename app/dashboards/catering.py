from app.dashboards.common import active_items, unique_values, format_number, price_with_unit

VEG = "Pure Veg"
NON_VEG = "Non-Veg"
COMBO = "Veg & Non-Veg Combo"


def cheapest_plate(menus: list, diet_types: list) -> str:
    # Lowest per plate price for these diet types. Eg: "₹420 / Plate"
    items = [m for m in menus if m.diet_type in diet_types]
    if not items:
        return "Not added"
    return price_with_unit(min(items, key=lambda m: m.price))


def catering_overview(user, menus: list):
    """Catering panel: 'Catering Menus & Guest Capacity'."""
    active = active_items(menus)

    min_values = [m.min_guests for m in active if m.min_guests]
    max_values = [m.max_guests for m in active if m.max_guests]

    min_guests = f"{format_number(min(min_values))} Plates" if min_values else "Not added"
    max_guests = f"{format_number(max(max_values))} Plates" if max_values else "Not added"

    metrics = [
        {"label": "Veg Package", "value": cheapest_plate(active, [VEG])},
        {"label": "Non-Veg Package", "value": cheapest_plate(active, [NON_VEG, COMBO])},
        {"label": "Minimum Guests", "value": min_guests},
        {"label": "Maximum Guests", "value": max_guests},
    ]

    added = unique_values(active, "diet_type")
    if (VEG in added and (NON_VEG in added or COMBO in added)) or COMBO in added:
        packages = "Pure Veg & Non-Veg"
    elif VEG in added:
        packages = "Pure Veg Only"
    elif NON_VEG in added:
        packages = "Non-Veg Only"
    else:
        packages = "Not added"

    cheapest = min(active, key=lambda m: m.price) if active else None

    details = {
        "Packages": packages,
        "Min Guests": min_guests,
        "Max Guests": max_guests,
        "Starting Per Plate": price_with_unit(cheapest) if cheapest else "Not added",
        "Menu Highlights": (cheapest.menu_items if cheapest and cheapest.menu_items else "Not added"),
    }

    return "Catering Menus & Guest Capacity", metrics, details