from app.dashboards.common import active_items, split_values, format_rupees, first_number, top_item


def dj_music_overview(user, packages: list):
    """DJ & Music panel: 'Sound Systems, Lighting & DJ Gear'."""
    active = active_items(packages)

    # Biggest sound system (by watts). Eg: "10,000W JBL Line Array"
    with_sound = [p for p in active if p.sound_power]
    biggest = max(with_sound, key=lambda p: first_number(p.sound_power) or 0) if with_sound else None

    # Lighting of the main (costliest) package
    main = top_item([p for p in active if p.lighting])

    events = split_values(active, "event_types")

    # Rental Starts: "₹11,000 / Event"
    if active:
        cheapest = min(active, key=lambda p: p.price)
        unit = (cheapest.price_unit or "").replace("per ", "").strip().title()
        rental = f"{format_rupees(cheapest.price)} / {unit}" if unit else format_rupees(cheapest.price)
    else:
        rental = "Not added"

    metrics = [
        {"label": "Sound Output", "value": biggest.sound_power if biggest else "Not added"},
        {"label": "Lighting Rig", "value": main.lighting if main else "Not added"},
        {"label": "Event Types", "value": ", ".join(events[:2]) or "Not added"},
        {"label": "Rental Starts", "value": rental},
    ]

    details = {
        "Sound Systems": metrics[0]["value"],
        "Lighting Setup": metrics[1]["value"],
        "Event Types": ", ".join(events[:4]) or "Not added",
        "DJ Packages": f"{len(active)} Packages" if packages else "Not added",
        "Rental Starts": rental,
    }

    return "Sound Systems, Lighting & DJ Gear", metrics, details