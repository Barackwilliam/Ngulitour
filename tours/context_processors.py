from urllib.parse import quote

from django.conf import settings
from django.templatetags.static import static
from django.urls import reverse

from .models import Category, Destination, Package, Page
from .redirects import CATEGORY_HUBS, PAGE_ALIASES

# The main menu. Each section opens a dropdown (desktop) or an accordion (phone drawer) listing the hub's sub-pages.
# "before"/"after" add other pages to a section. Pages that do not exist (yet) are simply left out.
MENU = [
    {"label": "Kilimanjaro", "hub": "kilimanjaro-climbing", "thumb": "img/map/kilimanjaro.jpg",
     "note": "Six routes to Uhuru Peak, 5,895m", "category": "kilimanjaro"},
    {"label": "Safaris", "hub": "tanzania-safaris", "thumb": "img/slides/elephants.jpg",
     "note": "Northern, southern & western circuits", "category": "tanzania-safaris"},
    {"label": "Destinations", "destinations": True, "thumb": "img/slides/crater.jpg",
     "note": "National parks, mountains & islands"},
    {"label": "Mountains", "hub": "mountain-hikes", "before": ["mount-meru-climbing"], "thumb": "img/map/meru.jpg",
     "note": "Mount Meru, Oldonyo Lengai, Pare & Usambara", "category": "mountain-hikes"},
    {"label": "Zanzibar", "hub": "zanzibar-holidays", "thumb": "img/zanzibar.jpg",
     "note": "Beaches, Stone Town & combined holidays", "category": "zanzibar"},
    {"label": "Day Trips & Culture", "short": "Day Trips", "hub": "tanzania-day-trips", "after": ["cultural-tours"],
     "thumb": "img/slides/maasai.jpg", "note": "Waterfalls, villages & local communities", "category": "day-trips"},
    {"label": "DMC & Travel Trade", "short": "DMC", "hub": "tanzania-dmc-services", "after": ["travel-agency-partners"],
     "thumb": "img/team-gate.jpg", "note": "Ground handling for travel partners"},
    {"label": "More", "hub": "", "after": ["why-travel-with-nguli", "conservation-community", "beyond-tourism"], "thumb": "img/why/tree.jpg",
     "note": "Conservation, community and more", "links": [
         ("tours:blog", "Travel blog"), ("tours:gallery", "Gallery"), ("tours:about", "About us"),
         ("tours:faqs", "FAQs"), ("tours:contact", "Contact")]},
]

# Fallback labels for the automatic trip-family pages (used until the hub pages are imported).
NAV_NOTES = {
    "tanzania-safaris": "Serengeti, Ngorongoro & beyond",
    "kilimanjaro": "Routes to Uhuru Peak, 5,895m",
    "mount-meru": "Tanzania's second-highest peak",
    "zanzibar": "Beaches, Stone Town & spices",
    "day-trips": "Waterfalls, hot springs & more",
    "cultural-tours": "Maasai, Hadzabe & village life",
    "combined-tours": "Safari + Zanzibar and more",
    "mountain-hikes": "Oldonyo Lengai, Pare & Usambara",
}
NAV_THUMBS = {
    "tanzania-safaris": "img/slides/elephants.jpg",
    "kilimanjaro": "img/map/kilimanjaro.jpg",
    "mount-meru": "img/map/meru.jpg",
    "zanzibar": "img/zanzibar.jpg",
    "day-trips": "img/zones/rainforest.jpg",
    "cultural-tours": "img/slides/maasai.jpg",
    "combined-tours": "img/slides/migration.jpg",
    "mountain-hikes": "img/map/meru.jpg",
}


def whatsapp_url(message=""):
    url = f"https://wa.me/{settings.WHATSAPP_NUMBER}"
    return f"{url}?text={quote(message)}" if message else url


def _item(page, path):
    url = page.get_absolute_url()
    return {"label": page.label, "url": url, "note": page.subtitle, "active": path.startswith(url)}


def build_menu(path):
    pages = {p.slug: p for p in Page.objects.filter(is_active=True).only(
        "slug", "title", "nav_title", "subtitle", "sort_order", "layout")}
    if not any(s.get("hub") in pages for s in MENU):
        return []

    def children(slug):
        prefixes = [slug] + [a for a, hub in PAGE_ALIASES.items() if hub == slug]
        kids = [p for s, p in pages.items() if any(s.startswith(x + "/") for x in prefixes) and p.parent_slug == slug]
        return sorted(kids, key=lambda p: (p.sort_order, p.title))

    menu = []
    for sec in MENU:
        items = []
        if sec.get("destinations"):
            dests = Destination.objects.filter(is_active=True).only("name", "slug", "region", "kind")
            items = [{"label": d.name, "url": d.get_absolute_url(), "note": d.get_region_display(),
                      "active": path == d.get_absolute_url()} for d in dests]
            url = reverse("tours:destinations")
        else:
            hub = pages.get(sec["hub"])
            url = hub.get_absolute_url() if hub else ""
            for slug in sec.get("before", []):
                if slug in pages:
                    items.append(_item(pages[slug], path))
            if hub:
                items += [_item(p, path) for p in children(hub.slug)]
            for slug in sec.get("after", []):
                if slug in pages:
                    items.append({**_item(pages[slug], path), "strong": True})
                    items += [_item(p, path) for p in children(slug)[:6]]
            items += [{"label": label, "url": reverse(name), "note": "", "active": path.startswith(reverse(name))}
                      for name, label in sec.get("links", [])]
        if not items and not url:
            continue
        menu.append({"label": sec["label"], "short": sec.get("short", sec["label"]), "url": url or items[0]["url"],
                     "note": sec["note"], "thumb": static(sec["thumb"]), "items": items,
                     "active": bool(url and url != "/" and path.startswith(url)) or any(i["active"] for i in items)})
    return menu


def site(request):
    used = set(Package.objects.filter(is_active=True).values_list("category", flat=True).distinct())
    nav = [(c.value, c.label) for c in Category if c.value in used]
    path = request.path
    trips = [{"url": f"/{slug}/", "label": label, "note": NAV_NOTES.get(slug, ""), "slug": slug,
              "active": path.startswith(f"/{slug}/") or path.startswith(f"/{CATEGORY_HUBS.get(slug, slug)}/"),
              "thumb": static(NAV_THUMBS.get(slug, "img/hero.jpg"))}
             for slug, label in nav]
    return {
        "SITE_NAME": settings.SITE_NAME,
        "BRAND_MAIN": settings.BRAND_MAIN,
        "BRAND_SUB": settings.BRAND_SUB,
        "SITE_TAGLINE": settings.SITE_TAGLINE,
        "SITE_URL": settings.SITE_URL or request.build_absolute_uri("/").rstrip("/"),
        "SHOW_PRICES": settings.SHOW_PRICES,
        "GA4_ID": settings.GA4_ID,
        "GOOGLE_SITE_VERIFICATION": settings.GOOGLE_SITE_VERIFICATION,
        "OFFICE_PHONE": settings.OFFICE_PHONE,
        "OFFICE_PHONE_2": settings.OFFICE_PHONE_2,
        "TRIPADVISOR_URL": settings.TRIPADVISOR_URL,
        "CITY": settings.CITY,
        "footer_pages": Page.objects.filter(is_active=True, show_in_footer=True).only("title", "nav_title", "slug"),
        "CONTACT_PHONE": settings.CONTACT_PHONE,
        "CONTACT_EMAIL": settings.CONTACT_EMAIL,
        "FACEBOOK_URL": settings.FACEBOOK_URL,
        "INSTAGRAM_URL": settings.INSTAGRAM_URL,
        "LOCATION": settings.LOCATION,
        "WHATSAPP_NUMBER": settings.WHATSAPP_NUMBER,
        "WHATSAPP_URL": whatsapp_url("Hello NGULI Treks & Safari! I'd like to plan a trip."),
        "nav_categories": nav,
        "nav_trips": trips,
        "menu": build_menu(path),
    }
