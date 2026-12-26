from app.dashboards.common import format_number, active_items


def event_hall_overview(user, halls: list):
    """Event Hall panel: biggest capacities among available halls."""
    active = active_items(halls)

    def biggest(field):
        values = [getattr(h, field) for h in active if getattr(h, field)]
        return max(values) if values else None

    def first_text(field):
        for h in active:
            if getattr(h, field):
                return getattr(h, field)
        return None

    guest = biggest("guest_capacity")
    seating = biggest("seating_capacity")
    dining = biggest("dining_capacity")
    parking = first_text("parking")
    ac = first_text("ac_facility")

    parking_ac = " • ".join([x for x in [parking, ac] if x]) or "Not added"

    metrics = [
        {"label": "Guest Capacity", "value": f"{format_number(guest)} Guests" if guest else "Not added"},
        {"label": "Seating Capacity", "value": f"{format_number(seating)} Chairs" if seating else "Not added"},
        {"label": "Dining Capacity", "value": f"{format_number(dining)} Seats" if dining else "Not added"},
        {"label": "Parking & AC", "value": parking_ac},
    ]

    details = {
        "Guest Capacity": metrics[0]["value"],
        "Seating Capacity": metrics[1]["value"],
        "Dining Capacity": metrics[2]["value"],
        "Parking": parking or "Not added",
        "AC Facilities": ac or "Not added",
    }

    return "Hall Capacity & Venue Facilities", metrics, details