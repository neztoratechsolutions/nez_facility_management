# Category wise dashboard panels.
# Each file returns: (panel title, 4 metric tiles, profile details card)

from app.dashboards.event_hall import event_hall_overview
from app.dashboards.decoration import decoration_overview
from app.dashboards.general import general_overview

# Category name (same as users.service_category) -> panel function
CATEGORY_DASHBOARDS = {
    "Event Hall": event_hall_overview,
    "Decoration": decoration_overview,
}


def get_category_overview(user, items: list):
    function = CATEGORY_DASHBOARDS.get(user.service_category)
    if function:
        return function(user, items)
    return general_overview(user, items)