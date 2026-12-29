from app.dashboards.common import active_items, unique_values, starting_price, first_number


def trip_duration(tours: list) -> str:
    # "2 Days / 1 Night", "7 Days / 6 Nights" -> "2 to 7 Days"
    days = [first_number(t.days_count) for t in tours if first_number(t.days_count)]
    if not days:
        return "Not added"
    if min(days) == max(days):
        return f"{days[0]} Days"
    return f"{min(days)} to {max(days)} Days"


def tourism_overview(user, tours: list):
    """Tourism panel: 'Destinations & Tour Itineraries'."""
    active = active_items(tours)

    destinations = unique_values(active, "destination")
    travel = unique_values(active, "travel_included")
    duration = trip_duration(active)

    metrics = [
        {"label": "Top Destinations", "value": ", ".join(destinations[:3]) or "Not added"},
        {"label": "Trip Durations", "value": duration},
        {"label": "Travel & Stay", "value": travel[0] if travel else "Not added"},
        {"label": "Tour Packages", "value": f"{len(active)} Packages" if tours else "Not added"},
    ]

    details = {
        "Popular Destinations": ", ".join(destinations[:5]) or "Not added",
        "Trip Duration": f"{duration} Packages" if duration != "Not added" else duration,
        "Travel & Stay": ", ".join(travel[:2]) or "Not added",
        "Tour Packages": metrics[3]["value"],
        "Starting Price": starting_price(active),
    }

    return "Destinations & Tour Itineraries", metrics, details