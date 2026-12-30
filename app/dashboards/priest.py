from app.dashboards.common import active_items, unique_values, split_values, price_range, first_number

WEDDING = "Wedding Ritual"
ENGAGEMENT = "Engagement Ceremony"
HOMAM = "Homam & Pooja"
GRIHAPRAVESAM = "Grihapravesam"

POOJA_TYPES = [WEDDING, ENGAGEMENT, HOMAM, GRIHAPRAVESAM]

SHORT_NAMES = {
    WEDDING: "Wedding",
    ENGAGEMENT: "Engagement",
    HOMAM: "Homam",
    GRIHAPRAVESAM: "Grihapravesam",
}


def ritual_duration(services: list) -> str:
    # "2 Hours", "5 Hours" -> "2 – 5 Hours"
    hours = [first_number(s.duration) for s in services if first_number(s.duration)]
    if not hours:
        return "Not added"
    if min(hours) == max(hours):
        return f"{hours[0]} Hours"
    return f"{min(hours)} – {max(hours)} Hours"


def priest_overview(user, services: list):
    """Priest panel: 'Vedic Rituals, Poojas & Muhurtham Dates'."""
    active = active_items(services)

    added = unique_values(active, "pooja_type")
    types = [SHORT_NAMES[t] for t in POOJA_TYPES if t in added]

    # "Chennai, Chengalpattu" + "Outstation" -> Chennai, Chengalpattu, Outstation
    locations = split_values(active, "service_locations")
    duration = ritual_duration(active)

    metrics = [
        {"label": "Pooja Types", "value": ", ".join(types[:3]) or "Not added"},
        {"label": "Service Locations", "value": ", ".join(locations[:2]) or "Not added"},
        {"label": "Service Charges", "value": price_range(active)},
        {"label": "Ritual Duration", "value": duration},
    ]

    details = {
        "Pooja Types": ", ".join(types) or "Not added",
        "Service Locations": ", ".join(locations[:5]) or "Not added",
        "Service Charges": metrics[2]["value"],
        "Ritual Duration": duration,
        "Ritual Services": f"{len(active)} Services" if services else "Not added",
    }

    return "Vedic Rituals, Poojas & Muhurtham Dates", metrics, details