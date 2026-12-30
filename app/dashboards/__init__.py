# Category wise dashboard panels.
# Each file returns: (panel title, 4 metric tiles, profile details card)

from app.dashboards.event_hall import event_hall_overview
from app.dashboards.decoration import decoration_overview
from app.dashboards.wedding_dress import wedding_dress_overview
from app.dashboards.photography import photography_overview
from app.dashboards.tourism import tourism_overview
from app.dashboards.dj_music import dj_music_overview
from app.dashboards.priest import priest_overview
from app.dashboards.bridal_makeup import bridal_makeup_overview
from app.dashboards.catering import catering_overview
from app.dashboards.general import general_overview

# Category name (same as users.service_category) -> panel function
CATEGORY_DASHBOARDS = {
    "Event Hall": event_hall_overview,
    "Decoration": decoration_overview,
    "Wedding Dress": wedding_dress_overview,
    "Photography": photography_overview,
    "Tourism": tourism_overview,
    "DJ & Music": dj_music_overview,
    "Priest": priest_overview,
    "Bridal Makeup": bridal_makeup_overview,
    "Catering": catering_overview,
}


def get_category_overview(user, items: list):
    function = CATEGORY_DASHBOARDS.get(user.service_category)
    if function:
        return function(user, items)
    return general_overview(user, items)