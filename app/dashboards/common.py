def format_number(value) -> str:
    # 1200 -> "1,200"
    return f"{int(value):,}"


def format_rupees(value) -> str:
    # 45000 -> "₹45,000"
    return f"₹{int(value):,}"


def active_items(items: list) -> list:
    # Use available items; if everything is OFF, use all items
    return [i for i in items if i.is_available] or items


def unique_values(items: list, field: str) -> list:
    # Distinct non-empty values of a column, in order
    values = []
    for item in items:
        value = getattr(item, field)
        if value and value.strip() and value.strip() not in values:
            values.append(value.strip())
    return values