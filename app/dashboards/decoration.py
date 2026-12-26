from app.dashboards.common import format_rupees, active_items, unique_values

WEDDING = "Wedding Decoration"
STAGE = "Stage Decoration"
BIRTHDAY = "Birthday Decoration"
CUSTOM = "Custom Package"


def decoration_overview(user, packages: list):
    """Decoration panel: 'Stage, Wedding & Birthday Themes'."""
    active = active_items(packages)

    def starting_price(decor_category):
        prices = [p.price for p in active if p.decor_category == decor_category]
        return f"From {format_rupees(min(prices))}" if prices else "Not added"

    # Custom packages = "Custom Package" category OR "Customizable" option
    custom = [
        p for p in active
        if p.decor_category == CUSTOM or p.customizable == "Customizable"
    ]

    metrics = [
        {"label": "Wedding Decor", "value": starting_price(WEDDING)},
        {"label": "Stage Decor", "value": starting_price(STAGE)},
        {"label": "Birthday Decor", "value": starting_price(BIRTHDAY)},
        {"label": "Custom Packages", "value": f"{len(custom)} Customizable" if custom else "Not added"},
    ]

    # Same order as the app: Wedding, Stage, Birthday, Custom
    added = unique_values(active, "decor_category")
    categories = [
        c.replace(" Decoration", "")          # "Wedding Decoration" -> "Wedding"
        for c in [WEDDING, STAGE, BIRTHDAY, CUSTOM] if c in added
    ]

    stage_packages = [p for p in active if p.decor_category == STAGE] or active
    floral = unique_values(stage_packages, "flower_type")
    sizes = unique_values(active, "stage_size")

    if custom:
        custom_text = "Available on Request"
    elif active:
        custom_text = "Fixed Packages Only"
    else:
        custom_text = "Not added"

    details = {
        "Decoration Categories": ", ".join(categories) or "Not added",
        "Stage Decoration": ", ".join(floral[:2]) or "Not added",
        "Custom Packages": custom_text,
        "Stage Sizes": ", ".join(sizes[:3]) or "Not added",
    }

    return "Stage, Wedding & Birthday Themes", metrics, details