from functools import wraps

from django.conf import settings
from django.core.mail import send_mail
from django.http import Http404, HttpResponseNotAllowed, HttpResponsePermanentRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.csrf import csrf_exempt
from django.templatetags.static import static
from django.urls import reverse
from django.views.decorators.cache import cache_page

from .models import CATEGORY_INFO, FAQ_GROUPS, BlogCategory, BlogPost, Enquiry, FAQ, Category, Destination, GalleryPhoto, Inclusion, Package, Page, Review
from .redirects import CATEGORY_HUBS, DESTINATION_REDIRECTS, PATH_REDIRECTS
from .showcase import MAP_PLACES, SLIDES, TOUR_ORDER, WILDLIFE, ZONES

# Short cards for the home and About pages; the client's full text is the Page "why-travel-with-nguli".
WHY_US = [
    ("team", "100% locally owned and operated",
     "Our company is run by people who were born, raised and live in Tanzania. Travelling with us supports local "
     "people and communities directly.", "img/why/team.jpg"),
    ("compass", "Experienced local guides",
     "Professional mountain and safari guides who know the mountains, wildlife, landscapes, cultures and hidden "
     "treasures of our country.", "img/why/prices.jpg"),
    ("route", "Tailor-made adventures",
     "Personalised itineraries for your interests, travel style and budget – from a private climb or luxury safari "
     "to budget camping.", "img/why/planning.jpg"),
    ("phone", "Personal attention, start to finish",
     "You are never just another booking number. Local support during your trip, with emergency assistance available "
     "when needed.", "img/why/safety.jpg"),
    ("tree", "Responsible and sustainable",
     "We support local employment, community development, conservation and the protection of Tanzania's wildlife "
     "and natural heritage.", "img/why/tree.jpg"),
]

PAGE_CACHE_SECONDS = 600


def public_page(view):
    """Cache public pages for a few minutes in production. tours/signals.py clears the cache on any admin edit."""
    if settings.DEBUG:
        return view
    cached = cache_page(PAGE_CACHE_SECONDS)(view)

    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated:          # staff see their edits straight away
            return view(request, *args, **kwargs)
        return cached(request, *args, **kwargs)
    return wrapper


def active_packages():
    return Package.objects.filter(is_active=True)


def map_places():
    """Map places with real URLs, for the page and for the map script (json_script)."""
    more = {d.map_key: d.get_absolute_url() for d in Destination.objects.filter(is_active=True).exclude(map_key="")}
    places = []
    for p in MAP_PLACES:
        places.append({**p, "photo": static(p["photo"]), "url": p["link"], "more": more.get(p["key"], ""), "link": None})
    return places


def elevation_profile(days, width=760, height=230):
    """SVG coordinates for an elevation chart of a climb, or None when there is too little data."""
    pts = [(d.day_label, d.elevation) for d in days if d.elevation]
    if len(pts) < 3:
        return None
    pad_l, pad_r, pad_t, pad_b = 46, 24, 34, 36
    lo, hi = 1000, max(e for _, e in pts) + 400
    hi = (hi // 1000 + 1) * 1000
    w, h = width - pad_l - pad_r, height - pad_t - pad_b
    step = w / (len(pts) - 1)

    def y(e):
        return round(pad_t + h - (e - lo) / (hi - lo) * h, 1)

    points = [{"x": round(pad_l + i * step, 1), "y": y(e), "label": lbl.replace("Day ", "D"), "elev": e}
              for i, (lbl, e) in enumerate(pts)]
    line = " ".join(f"{p['x']},{p['y']}" for p in points)
    area = f"M{points[0]['x']},{pad_t + h} L" + " L".join(f"{p['x']},{p['y']}" for p in points) + \
           f" L{points[-1]['x']},{pad_t + h} Z"
    grid = [{"y": y(e), "label": f"{e:,}m"} for e in range(2000, hi + 1, 1000)]
    peak = max(points, key=lambda p: p["elev"])
    return {"width": width, "height": height, "points": points, "line": line, "area": area, "grid": grid,
            "base": pad_t + h, "peak": peak, "left": pad_l, "right": width - pad_r}


DECK_SLUGS = ["7-day-machame-route", "4-day-serengeti-ngorongoro-safari", "4-day-zanzibar-beach-holiday",
              "8-day-lemosho-route", "5-day-tanzania-safari", "4-day-mount-meru", "materuni-waterfalls-coffee-tour"]


def deck_packages():
    """Trips for the swipe deck on the home page: our favourites in this order, then any other featured trip."""
    by_slug = {p.slug: p for p in active_packages().filter(slug__in=DECK_SLUGS)}
    deck = [by_slug[s] for s in DECK_SLUGS if s in by_slug]
    if len(deck) < 3:
        deck += list(active_packages().filter(is_featured=True).exclude(slug__in=by_slug)[:5 - len(deck)])
    return [p for p in deck if p.image]


def page_and_children(slug):
    page = Page.objects.filter(slug=slug, is_active=True).first()
    return page, (page.children() if page else [])


@public_page
def home(request):
    packages = active_packages().filter(is_featured=True)
    kili_hub, kili_pages = page_and_children("kilimanjaro-climbing")
    safari_hub, safari_pages = page_and_children("tanzania-safaris")
    hikes_hub, hike_pages = page_and_children("mountain-hikes")
    zanzibar_hub, zanzibar_pages = page_and_children("zanzibar-holidays")
    day_hub, day_pages = page_and_children("tanzania-day-trips")
    culture_hub, culture_pages = page_and_children("cultural-tours")
    dmc, dmc_pages = page_and_children("tanzania-dmc-services")
    conservation, conservation_pages = page_and_children("conservation-community")
    meru = Page.objects.filter(slug="mount-meru-climbing", is_active=True).first()
    parks = list(Destination.objects.filter(is_active=True, kind=Destination.Kind.PARK))
    # a spread of regions: northern favourites first, then the south and west
    by_region = {r: [d for d in parks if d.region == r] for r in Destination.Region.values}
    featured_parks = by_region["north"][:3] + by_region["south"][:1] + by_region["west"][:1]
    return render(request, "tours/home.html", {
        "deck": deck_packages(),
        "kili_hub": kili_hub,
        "kili_routes": [p for p in kili_pages if p.eyebrow == "Kilimanjaro route"],
        "kili_more": [p for p in kili_pages if p.eyebrow != "Kilimanjaro route"],
        "safari_hub": safari_hub,
        "safari_pages": safari_pages,
        "safaris": [p for p in packages if p.category == Category.SAFARI],
        "mountain_pages": ([meru] if meru else []) + hike_pages,
        "hikes_hub": hikes_hub,
        "zanzibar_hub": zanzibar_hub,
        "zanzibar_pages": zanzibar_pages,
        "day_hub": day_hub,
        "culture_hub": culture_hub,
        "day_pages": day_pages + culture_pages,
        "dmc": dmc,
        "dmc_pages": dmc_pages,
        "conservation": conservation,
        "conservation_pages": conservation_pages,
        "posts": BlogPost.objects.filter(is_published=True).select_related("category")[:3],
        "destinations": featured_parks or parks[:5],
        "photos": GalleryPhoto.objects.filter(is_active=True).order_by("?")[:14],
        "reviews": Review.objects.filter(is_active=True)[:6],
        "why_us": WHY_US,
        "slides": SLIDES,
        "places": map_places(),
        "tour_order": TOUR_ORDER,
        "zones": ZONES,
        "wildlife": WILDLIFE,
    })


def category_view(request, category):
    """The automatic page of a trip family, used until its hub Page exists."""
    packages = active_packages().filter(category=category)
    if not packages.exists():
        raise Http404
    return render(request, "tours/category.html", {
        "category": category,
        "category_label": Category(category).label,
        "info": CATEGORY_INFO.get(category, {}),
        "packages": packages,
        "hero_image": next((p.image.url for p in packages if p.image), ""),
        "faqs": FAQ.objects.filter(category=category),
    })


@public_page
def package_detail(request, slug):
    package = get_object_or_404(
        active_packages().prefetch_related("price_tiers", "itinerary", "inclusions", "destinations"), slug=slug)
    inclusions = list(package.inclusions.all())
    days = list(package.itinerary.all())
    return render(request, "tours/package_detail.html", {
        "package": package,
        "days": days,
        "profile": elevation_profile(days),
        "tiers": list(package.price_tiers.all()),
        "included": [i for i in inclusions if i.kind == Inclusion.INCLUDED],
        "excluded": [i for i in inclusions if i.kind == Inclusion.EXCLUDED],
        "destinations": [d for d in package.destinations.all() if d.is_active],
        "faqs": FAQ.objects.filter(category=package.category),
        "related": active_packages().filter(category=package.category).exclude(pk=package.pk)[:3],
    })


@public_page
def destinations(request):
    items = Destination.objects.filter(is_active=True)
    return render(request, "tours/destinations.html", {
        "groups": [g for g in ((label, [d for d in items if d.region == value]) for value, label in
                                Destination.Region.choices) if g[1]]
                  + ([("More places", rest)] if (rest := [d for d in items if not d.region]) else []),
    })


@public_page
def destination_detail(request, slug):
    if slug in DESTINATION_REDIRECTS:
        return HttpResponsePermanentRedirect(reverse("tours:destination", args=[DESTINATION_REDIRECTS[slug]]))
    dest = get_object_or_404(Destination, slug=slug, is_active=True)
    return render(request, "tours/destination_detail.html", {
        "dest": dest,
        "packages": dest.packages.filter(is_active=True),
        "others": Destination.objects.filter(is_active=True).exclude(pk=dest.pk)[:4],
    })


@public_page
def about(request):
    return render(request, "tours/about.html", {
        "why_us": WHY_US, "page": Page.objects.filter(slug="about-us", is_active=True).first()})


@public_page
def gallery(request):
    live = GalleryPhoto.objects.filter(is_active=True)
    hero_photos = [p for p in (live.filter(kind=k).order_by("?").first() for k in
                               (GalleryPhoto.Kind.KILIMANJARO, GalleryPhoto.Kind.SAFARI, GalleryPhoto.Kind.CULTURE)) if p]
    return render(request, "tours/gallery.html", {
        "hero_photos": hero_photos,
        "photos": live,
        "kinds": GalleryPhoto.Kind.choices,
    })


@public_page
def contact(request):
    return render(request, "tours/contact.html", {
        "packages": active_packages().order_by("category", "sort_order"),
        "page": Page.objects.filter(slug="contact", is_active=True).first(),
        "kind": "partner" if request.GET.get("type") == "partner" else "traveller",
    })


@public_page
def tours_all(request):
    """Every tour, grouped by trip family."""
    packages = list(active_packages())
    groups = [(c, [p for p in packages if p.category == c.value]) for c in Category]
    return render(request, "tours/tours_all.html", {"groups": [(c, ps) for c, ps in groups if ps]})


def hub_pages():
    """Top-level landing pages (Kilimanjaro Climbing, Tanzania Safaris …) for the home page and menus."""
    return [p for p in Page.objects.filter(is_active=True, layout=Page.Layout.LANDING) if p.depth == 0]


def page_tours(page):
    tours = active_packages().filter(pages=page)
    if page.category:
        tours = (tours | active_packages().filter(category=page.category)).distinct()
    return list(tours)


def page_faqs(page):
    if page.category:
        return FAQ.objects.filter(category=page.category)
    if page.parent_slug:
        parent = Page.objects.filter(slug=page.parent_slug).first()
        if parent and parent.category:
            return FAQ.objects.filter(category=parent.category)
    return FAQ.objects.none()


def breadcrumbs(page):
    """[(label, url)] from the home page down to the page's parent."""
    crumbs, slug = [], page.parent_slug
    while slug:
        parent = Page.objects.filter(slug=slug, is_active=True).first()
        if not parent:
            break
        crumbs.insert(0, (parent.label, parent.get_absolute_url()))
        slug = parent.parent_slug
    return crumbs


def render_page(request, page):
    ctx = {"page": page, "crumbs": breadcrumbs(page)}
    if page.layout == Page.Layout.LANDING:
        children = page.children()
        ctx.update({
            "children": children,
            "tours": page_tours(page),
            "destinations": [d for d in page.destinations.all() if d.is_active],
            "faqs": page_faqs(page),
            "siblings": [] if children or not page.parent_slug else
                        [p for p in parent.children() if p.pk != page.pk]
                        if (parent := Page.objects.filter(slug=page.parent_slug, is_active=True).first()) else [],
        })
        return render(request, "tours/landing.html", ctx)
    parent = Page.objects.filter(slug=page.parent_slug, is_active=True).first() if page.parent_slug else None
    ctx["siblings"] = [p for p in parent.children() if p.pk != page.pk] if parent else []
    return render(request, "tours/page.html", ctx)


@public_page
def page_router(request, path):
    """Every other address: an admin Page (/kilimanjaro-climbing/machame-route/), an old address that moved (301),
    or an automatic trip-family page."""
    path = path.strip("/")
    page = Page.objects.filter(slug=path, is_active=True).first()
    if page:
        return render_page(request, page)
    if path in Category.values:
        hub = CATEGORY_HUBS.get(path)
        if hub and hub != path and Page.objects.filter(slug=hub, is_active=True).exists():
            return HttpResponsePermanentRedirect(f"/{hub}/")
        return category_view(request, path)
    if path in PATH_REDIRECTS:
        return HttpResponsePermanentRedirect(PATH_REDIRECTS[path])
    raise Http404


@public_page
def faqs(request):
    items = list(FAQ.objects.all())
    labels = dict(FAQ_GROUPS)
    groups = [(labels[key], [f for f in items if f.category == key]) for key, _ in FAQ_GROUPS]
    return render(request, "tours/faqs.html", {"groups": [g for g in groups if g[1]], "faqs": items})


TRAVELLER_FIELDS = ["name", "email", "phone", "country", "travel_date", "duration", "accommodation", "budget",
                    "travel_style", "tour", "message"]
PARTNER_FIELDS = ["name", "email", "phone", "country", "company", "website", "market", "volume", "message"]


def _clip(value, field):
    limit = getattr(Enquiry._meta.get_field(field), "max_length", None)
    value = (value or "").strip()
    return value[:limit] if limit else value


@csrf_exempt          # public pages are cached, so they cannot carry a per-visitor CSRF token; a honeypot stops bots
def enquiry(request):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])
    data = request.POST
    if data.get("website_url"):                    # honeypot: real visitors never see this field
        return redirect("tours:thank_you")
    kind = Enquiry.Kind.PARTNER if data.get("kind") == "partner" else Enquiry.Kind.TRAVELLER
    if not data.get("name", "").strip() or not (data.get("email", "").strip() or data.get("phone", "").strip()):
        back = data.get("page", "")
        back = back if back.startswith("/") and not back.startswith("//") else "/contact/"
        return redirect(back + "?missing=1#enquiry")
    fields = PARTNER_FIELDS if kind == Enquiry.Kind.PARTNER else TRAVELLER_FIELDS
    item = Enquiry(kind=kind, privacy_ok=bool(data.get("privacy_ok")), flexible_dates=bool(data.get("flexible_dates")),
                   page=_clip(data.get("page"), "page"))
    for f in fields:
        setattr(item, f, _clip(data.get(f), f))
    try:
        item.adults = max(0, min(int(data.get("adults") or 0), 999))
    except ValueError:
        pass
    item.children = _clip(data.get("children"), "children")     # free text, e.g. "2 (8 and 12)"
    item.interests = _clip(", ".join(data.getlist("interests")), "interests")
    item.services = _clip(", ".join(data.getlist("services")), "services")
    item.save()
    to = getattr(settings, "ENQUIRY_EMAIL", "") or settings.CONTACT_EMAIL
    if to:
        lines = [f"{f.verbose_name.capitalize()}: {getattr(item, f.name)}" for f in Enquiry._meta.fields
                 if f.name not in ("id", "status", "notes") and getattr(item, f.name) not in ("", None, False, 0)]
        send_mail(f"New {item.get_kind_display().lower()} enquiry – {item.name}", "\n".join(lines),
                  None, [to], fail_silently=True)
    return redirect("tours:thank_you")


def thank_you(request):
    return render(request, "tours/thank_you.html")


def live_posts():
    return BlogPost.objects.filter(is_published=True).select_related("category")


@public_page
def blog(request, slug=None):
    category = get_object_or_404(BlogCategory, slug=slug) if slug else None
    posts = live_posts().filter(category=category) if category else live_posts()
    return render(request, "tours/blog_list.html", {
        "posts": posts, "category": category,
        "categories": BlogCategory.objects.filter(posts__is_published=True).distinct(),
    })


@public_page
def blog_post(request, slug):
    post = get_object_or_404(live_posts().prefetch_related("related_tours"), slug=slug)
    return render(request, "tours/blog_post.html", {
        "post": post,
        "tours": [t for t in post.related_tours.all() if t.is_active][:3],
        "more": live_posts().filter(category=post.category).exclude(pk=post.pk)[:3],
    })
