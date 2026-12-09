from urllib.parse import quote

from django.conf import settings
from django.templatetags.static import static
from django.urls import reverse

from .models import Category, Package, Page


NAV_NOTES = {
    "tanzania-safaris": "Serengeti, Ngorongoro & beyond",
    "kilimanjaro": "Routes to Uhuru Peak, 5,895m",
    "mount-meru": "Tanzania's second-highest peak",
    "zanzibar": "Beaches, Stone Town & spices",
    "day-trips": "Waterfalls, hot springs & more",
    "cultural-tours": "Maasai, Hadzabe & village life",
    "combined-tours": "Safari + Zanzibar and more",
}
NAV_SHORT = {"tanzania-safaris": "Safaris", "cultural-tours": "Culture", "mount-meru": "Meru", "combined-tours": "Combined"}
NAV_THUMBS = {
    "tanzania-safaris": "img/slides/elephants.jpg",
    "kilimanjaro": "img/map/kilimanjaro.jpg",
    "mount-meru": "img/map/meru.jpg",
    "zanzibar": "img/zanzibar.jpg",
    "day-trips": "img/zones/rainforest.jpg",
    "cultural-tours": "img/slides/maasai.jpg",
    "combined-tours": "img/slides/migration.jpg",
}
EXTRA_PAGES = [
    ("tours:destinations", "Destinations", "Parks, mountains & towns", "compass"),
    ("tours:gallery", "Gallery", "Photos from the trail", "camera"),
    ("tours:tours", "All tours", "Every itinerary in one place", "route"),
    ("tours:blog", "Blog", "Travel guides & stories", "info"),
    ("tours:about", "About", "Tanzanian-owned DMC", "team"),
    ("tours:contact", "Contact", "Plan your trip with us", "mail"),
]


def whatsapp_url(message=""):
    url = f"https://wa.me/{settings.WHATSAPP_NUMBER}"
    return f"{url}?text={quote(message)}" if message else url


def site(request):
    used = set(Package.objects.filter(is_active=True).values_list("category", flat=True).distinct())
    nav = [(c.value, c.label) for c in Category if c.value in used]
    path = request.path
    trips = [{"url": reverse("tours:category", args=[slug]), "label": label, "note": NAV_NOTES.get(slug, ""),
              "active": path.startswith(f"/{slug}/"), "thumb": static(NAV_THUMBS.get(slug, "img/hero.jpg")), "short": NAV_SHORT.get(slug, label),
              "slug": slug}
             for slug, label in nav]
    pages = [{"url": reverse(name), "label": label, "note": note, "icon": icon,
              "active": path.startswith(reverse(name))}
             for name, label, note, icon in EXTRA_PAGES]
    return {
        "SITE_NAME": settings.SITE_NAME,
        "BRAND_MAIN": settings.BRAND_MAIN,
        "BRAND_SUB": settings.BRAND_SUB,
        "SITE_TAGLINE": settings.SITE_TAGLINE,
        "OFFICE_PHONE": settings.OFFICE_PHONE,
        "TRIPADVISOR_URL": settings.TRIPADVISOR_URL,
        "CITY": settings.CITY,
        "footer_pages": Page.objects.filter(is_active=True, show_in_footer=True).only("title", "slug"),
        "CONTACT_PHONE": settings.CONTACT_PHONE,
        "CONTACT_EMAIL": settings.CONTACT_EMAIL,
        "FACEBOOK_URL": settings.FACEBOOK_URL,
        "INSTAGRAM_URL": settings.INSTAGRAM_URL,
        "LOCATION": settings.LOCATION,
        "WHATSAPP_NUMBER": settings.WHATSAPP_NUMBER,
        "WHATSAPP_URL": whatsapp_url("Hello NGULI Treks & Safari! I'd like to plan a trip."),
        "nav_categories": nav,
        "nav_trips": trips,
        "nav_pages": pages,
    }
