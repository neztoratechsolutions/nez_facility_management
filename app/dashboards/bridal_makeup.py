from app.dashboards.common import active_items, unique_values, starting_price, top_item

BRIDAL = "Bridal Makeup"
RECEPTION = "Reception Makeup"
TRIAL = "Trial Makeup"
PARTY = "Party & Bridesmaid"

MAKEUP_TYPES = [BRIDAL, RECEPTION, TRIAL, PARTY]


def bridal_makeup_overview(user, packages: list):
    """Bridal Makeup panel: 'Bridal, Reception & Trial Packages'."""
    active = active_items(packages)

    metrics = [
        {"label": "Bridal Makeup", "value": starting_price(active, "makeup_type", BRIDAL)},
        {"label": "Reception Makeup", "value": starting_price(active, "makeup_type", RECEPTION)},
        {"label": "Trial Makeup", "value": starting_price(active, "makeup_type", TRIAL)},
        {"label": "Party & Bridesmaid", "value": starting_price(active, "makeup_type", PARTY)},
    ]

    added = unique_values(active, "makeup_type")
    types = [t.replace(" Makeup", "") for t in MAKEUP_TYPES if t in added]

    # Technique & inclusions of the main bridal package (else costliest package)
    main = top_item([p for p in active if p.makeup_type == BRIDAL]) or top_item(active)

    details = {
        "Makeup Categories": ", ".join(types) or "Not added",
        "Technique & Brands": (main.technique if main and main.technique else "Not added"),
        "Bridal Inclusions": (main.inclusions if main and main.inclusions else "Not added"),
        "Makeup Packages": f"{len(active)} Packages" if packages else "Not added",
        "Starting Price": starting_price(active),
    }

    return "Bridal, Reception & Trial Packages", metrics, details