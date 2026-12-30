def format_number(value) -> str:
    # 1200 -> "1,200"
    return f"{int(value):,}"


def format_rupees(value) -> str:
    # 45000 -> "₹45,000"
    return f"₹{int(value):,}"


def active_items(items: list) -> list:
    # Use available items; if everything is OFF, use all items.
    # Oldest first, so values come in the order the vendor added them.
    active = [i for i in items if i.is_available] or items
    return sorted(active, key=lambda i: i.id)


def unique_values(items: list, field: str) -> list:
    # Distinct non-empty values of a column, in order
    values = []
    for item in items:
        value = getattr(item, field)
        if value and value.strip() and value.strip() not in values:
            values.append(value.strip())
    return values


def first_number(text: str | None):
    # "10,000W JBL Line Array" -> 10000 ; "4 Days / 3 Nights" -> 4 ; no number -> None
    if not text:
        return None
    digits = ""
    for ch in text:
        if ch.isdigit():
            digits += ch
        elif ch == "," and digits:
            continue
        elif digits:
            break
    return int(digits) if digits else None


def split_values(items: list, field: str) -> list:
    # "Sangeet, Reception" + "Birthday, Sangeet" -> ["Sangeet", "Reception", "Birthday"]
    values = []
    for item in items:
        for value in (getattr(item, field) or "").split(","):
            value = value.strip()
            if value and value.lower() not in [v.lower() for v in values]:
                values.append(value)
    return values


def starting_price(items: list, field: str | None = None, value: str | None = None) -> str:
    # Lowest price, optionally only items where item.field == value
    if field:
        items = [i for i in items if getattr(i, field) == value]
    prices = [i.price for i in items]
    return f"From {format_rupees(min(prices))}" if prices else "Not added"


def top_item(items: list):
    # Most expensive item (main package)
    return max(items, key=lambda i: i.price) if items else None


def price_with_unit(item) -> str:
    # price 420, price_unit "per plate" -> "₹420 / Plate"
    unit = (item.price_unit or "").replace("per ", "").strip().title()
    return f"{format_rupees(item.price)} / {unit}" if unit else format_rupees(item.price)


def price_range(items: list) -> str:
    # "₹7,500 – ₹18,000" (or one price)
    prices = [i.price for i in items]
    if not prices:
        return "Not added"
    if min(prices) == max(prices):
        return format_rupees(prices[0])
    return f"{format_rupees(min(prices))} – {format_rupees(max(prices))}"