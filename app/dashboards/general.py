from app.models.vendor_items import ITEM_LABELS
from app.dashboards.common import format_rupees


def general_overview(user, items: list):
    """Categories without their own panel yet: simple item summary."""
    plural = ITEM_LABELS.get(user.service_category, ("Item", "Items"))[1]
    active = [i for i in items if i.is_available]
    prices = [i.price for i in active]

    metrics = [
        {"label": f"Total {plural}", "value": str(len(items))},
        {"label": "Active", "value": str(len(active))},
        {"label": "Starting Price", "value": format_rupees(min(prices)) if prices else "Not added"},
        {"label": "Service Areas", "value": user.service_areas or "Not added"},
    ]
    details = {
        "Business Name": user.business_name or "",
        "Category": user.service_category or "",
        "Service Areas": user.service_areas or "Not added",
        "Address": user.business_address or "Not added",
        "WhatsApp": user.whatsapp_number or "Not added",
    }
    return f"{plural} Overview", metrics, details