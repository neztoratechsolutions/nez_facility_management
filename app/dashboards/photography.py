from app.dashboards.common import active_items, unique_values, starting_price, top_item

WEDDING = "Wedding Photography"
PRE_WEDDING = "Pre-Wedding Photography"
ALBUM = "Album Package"
VIDEO = "Video & Drone Package"

PACKAGE_TYPES = [WEDDING, PRE_WEDDING, ALBUM, VIDEO]

# Short names for the profile card
SHORT_NAMES = {
    WEDDING: "Wedding",
    PRE_WEDDING: "Pre-Wedding",
    ALBUM: "Album",
    VIDEO: "Video & Drone",
}


def photography_overview(user, packages: list):
    """Photography panel: 'Studio Packages & Portfolio'."""
    active = active_items(packages)

    metrics = [
        {"label": "Wedding Package", "value": starting_price(active, "package_type", WEDDING)},
        {"label": "Pre-Wedding Shoot", "value": starting_price(active, "package_type", PRE_WEDDING)},
        {"label": "Album Packages", "value": starting_price(active, "package_type", ALBUM)},
        {"label": "Video & Drone", "value": starting_price(active, "package_type", VIDEO)},
    ]

    added = unique_values(active, "package_type")
    types = [SHORT_NAMES[t] for t in PACKAGE_TYPES if t in added]

    # Crew & deliverables of the main (costliest) package
    main = top_item(active)

    details = {
        "Photography Packages": ", ".join(types) or "Not added",
        "Main Package": main.title if main else "Not added",
        "Crew Members": (main.crew_size if main and main.crew_size else "Not added"),
        "Deliverables": (main.deliverables if main and main.deliverables else "Not added"),
        "Starting Price": starting_price(active),
    }

    return "Studio Packages & Portfolio", metrics, details