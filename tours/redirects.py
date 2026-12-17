"""Old addresses that moved when the site followed the SEO blueprint. All answer with a permanent (301) redirect."""

PATH_REDIRECTS = {
    "about": "/about-us/",
    "kilimanjaro": "/kilimanjaro-climbing/",
    "mount-meru": "/mount-meru-climbing/",
    "zanzibar": "/zanzibar-holidays/",
    "day-trips": "/tanzania-day-trips/",
    "combined-tours": "/zanzibar-holidays/combined-holidays/",
    "safaris": "/tanzania-safaris/",
    "dmc": "/tanzania-dmc-services/",
    "kilimanjaro-packing-list": "/blog/kilimanjaro-packing-list/",
    "terms": "/terms-and-conditions/",
    "privacy": "/privacy-policy/",
}

DESTINATION_REDIRECTS = {
    "serengeti": "serengeti-national-park",
    "ngorongoro": "ngorongoro-crater",
    "tarangire": "tarangire-national-park",
}

# The hub page of each trip family (cards, menus and breadcrumbs link here).
CATEGORY_HUBS = {
    "kilimanjaro": "kilimanjaro-climbing",
    "tanzania-safaris": "tanzania-safaris",
    "mount-meru": "mount-meru-climbing",
    "mountain-hikes": "mountain-hikes",
    "zanzibar": "zanzibar-holidays",
    "combined-tours": "zanzibar-holidays/combined-holidays",
    "day-trips": "tanzania-day-trips",
    "cultural-tours": "cultural-tours",
}

# Pages that live under a different first level than their hub, e.g. /safaris/northern-circuit/ belongs to
# /tanzania-safaris/. Used for sub-page lists, menus and breadcrumbs.
PAGE_ALIASES = {
    "safaris": "tanzania-safaris",
}
