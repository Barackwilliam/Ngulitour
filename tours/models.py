import re

from django.core.validators import RegexValidator
from django.db import models
from django.urls import reverse


class Category(models.TextChoices):
    """Main trip families. The value is also the URL of the landing page (/kilimanjaro/, /tanzania-safaris/ ...)."""
    SAFARI = "tanzania-safaris", "Tanzania Safaris"
    KILIMANJARO = "kilimanjaro", "Kilimanjaro"
    MERU = "mount-meru", "Mount Meru"
    ZANZIBAR = "zanzibar", "Zanzibar"
    DAY_TRIP = "day-trips", "Day Trips"
    CULTURE = "cultural-tours", "Culture & Community"
    COMBO = "combined-tours", "Combined Tours"
    HIKES = "mountain-hikes", "Mountain Hikes"


CATEGORY_INFO = {
    Category.SAFARI: {
        "title": "Tanzania Safaris",
        "tagline": "Serengeti · Ngorongoro · Tarangire · Ruaha · Nyerere and beyond",
        "intro": "Northern, southern and western circuits, the Great Migration, family, honeymoon, luxury and budget "
                 "safaris – privately guided in 4x4 safari vehicles and planned around you.",
    },
    Category.KILIMANJARO: {
        "title": "Mount Kilimanjaro",
        "tagline": "Stand on the Roof of Africa – Uhuru Peak, 5,895m.",
        "intro": "Seven routes, one summit. Licensed mountain guides, full crew, emergency oxygen and pulse oximeters "
                 "on every climb – with a local team based at the foot of the mountain in Moshi.",
    },
    Category.MERU: {
        "title": "Mount Meru",
        "tagline": "Tanzania's second-highest peak – 4,566m in Arusha National Park.",
        "intro": "Wildlife on the trail, huts every night and the perfect acclimatization climb before Kilimanjaro.",
    },
    Category.ZANZIBAR: {
        "title": "Zanzibar",
        "tagline": "Stone Town, spice farms and white-sand beaches.",
        "intro": "Beach holidays, honeymoons and island extensions after your safari or climb – with transfers, "
                 "hotels and excursions arranged by our team.",
    },
    Category.DAY_TRIP: {
        "title": "Day Trips & Experiences",
        "tagline": "Short adventures around Moshi, Arusha and Kilimanjaro.",
        "intro": "Waterfalls, hot springs, coffee farms, wildlife days and walks – perfect before or after a longer trip.",
    },
    Category.CULTURE: {
        "title": "Culture & Community",
        "tagline": "Meet the people who make Tanzania home.",
        "intro": "Maasai, Chagga, Hadzabe and Datoga experiences, village visits, food and coffee culture – "
                 "community tourism that benefits local families.",
    },
    Category.HIKES: {
        "title": "Mountain Hikes",
        "tagline": "Oldonyo Lengai, the Pare and Usambara Mountains.",
        "intro": "Volcano climbs and highland walks away from the main routes.",
    },
    Category.COMBO: {
        "title": "Combined Tours",
        "tagline": "Safari + Zanzibar, Kilimanjaro + Safari and more.",
        "intro": "Put the best of Tanzania together in one seamless journey, with every transfer handled.",
    },
}


def lines(text):
    return [line.strip() for line in (text or "").splitlines() if line.strip()]


def paragraphs(text):
    return [p.strip() for p in re.split(r"\n\s*\n", text or "") if p.strip()]


class Destination(models.Model):
    class Kind(models.TextChoices):
        REGION = "region", "Region"
        PARK = "park", "National park & wildlife area"
        MOUNTAIN = "mountain", "Mountain"
        ZANZIBAR = "zanzibar", "Zanzibar & coast"
        TOWN = "town", "Town"

    class Region(models.TextChoices):
        NORTH = "north", "Northern Tanzania"
        SOUTH = "south", "Southern Tanzania"
        WEST = "west", "Western Tanzania"
        COAST = "coast", "Coast & islands"

    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=120, unique=True)
    swahili = models.CharField(max_length=100, blank=True, help_text="Swahili name or meaning")
    kind = models.CharField(max_length=20, choices=Kind.choices, default=Kind.PARK)
    region = models.CharField(max_length=20, choices=Region.choices, blank=True)
    tagline = models.CharField(max_length=180)
    intro = models.TextField(help_text="Opening paragraph.")
    body = models.TextField(blank=True, help_text="More paragraphs, separated by an empty line.")
    highlights = models.TextField(blank=True, help_text="One highlight per line.")
    wildlife = models.TextField(blank=True, help_text="Animals / things to see, one per line.")
    best_time = models.CharField(max_length=200, blank=True)
    size = models.CharField(max_length=100, blank=True, help_text='e.g. "14,763 km²" or "5,895m"')
    known_for = models.CharField(max_length=160, blank=True)
    image = models.ImageField(upload_to="destinations/", blank=True)
    map_key = models.CharField(max_length=40, blank=True, help_text="Key of the pin on the home-page map.")
    seo_title = models.CharField(max_length=70, blank=True)
    seo_description = models.CharField(max_length=160, blank=True)
    sort_order = models.PositiveSmallIntegerField(default=100)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["sort_order", "name"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("tours:destination", args=[self.slug])

    @property
    def body_paragraphs(self):
        return paragraphs(self.body)

    @property
    def highlights_list(self):
        return lines(self.highlights)

    @property
    def wildlife_list(self):
        return lines(self.wildlife)


class Package(models.Model):
    class Difficulty(models.TextChoices):
        EASY = "easy", "Easy"
        MODERATE = "moderate", "Moderate"
        CHALLENGING = "challenging", "Challenging"
        DEMANDING = "demanding", "Demanding"

    category = models.CharField(max_length=20, choices=Category.choices, db_index=True)
    title = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True)
    subtitle = models.CharField(max_length=160, blank=True, help_text='e.g. "Whiskey Route"')
    badge = models.CharField(max_length=40, blank=True, help_text='Short label on the card, e.g. "Bestseller"')
    duration_days = models.PositiveSmallIntegerField()
    summary = models.TextField(help_text="One or two sentences shown on cards and at the top of the page.")
    why = models.TextField(blank=True, help_text="Longer 'Why this trip' text on the package page.")
    overview = models.TextField(blank=True, help_text="Full description – paragraphs separated by an empty line.")
    highlights = models.TextField(blank=True, help_text="One highlight per line.")
    difficulty = models.CharField(max_length=20, choices=Difficulty.choices, blank=True)
    best_time = models.CharField(max_length=200, blank=True)
    destinations = models.ManyToManyField(Destination, blank=True, related_name="packages")
    pages = models.ManyToManyField("Page", blank=True, related_name="tours",
                                   help_text="Also list this tour on these pages (e.g. Machame Route, Private Safaris)")
    nights = models.PositiveSmallIntegerField(null=True, blank=True)
    start_point = models.CharField(max_length=100, blank=True, help_text='e.g. "Kilimanjaro Airport (JRO)"')
    end_point = models.CharField(max_length=100, blank=True)
    meals = models.CharField(max_length=160, blank=True, help_text='e.g. "All meals on the mountain"')
    transport = models.CharField(max_length=160, blank=True, help_text='e.g. "4x4 safari vehicle with pop-up roof"')
    seo_title = models.CharField(max_length=70, blank=True)
    seo_description = models.CharField(max_length=160, blank=True)
    max_altitude = models.CharField(max_length=60, blank=True)
    accommodation = models.CharField(max_length=80, blank=True)
    best_for = models.CharField(max_length=160, blank=True)

    price_from = models.DecimalField(max_digits=8, decimal_places=0, null=True, blank=True,
                                     help_text="Headline price in USD. Leave empty for 'price on request'.")
    price_note = models.CharField(max_length=80, blank=True, default="per person · group of 4–6")
    tips_note = models.CharField(max_length=200, blank=True)
    extra_notes = models.TextField(blank=True, help_text="Good-to-know lines, one per line.")

    image = models.ImageField(upload_to="packages/", blank=True)
    is_featured = models.BooleanField(default=False, help_text="Show on the home page.")
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveSmallIntegerField(default=100)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["sort_order", "duration_days", "title"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("tours:package", args=[self.slug])

    @property
    def category_label(self):
        return Category(self.category).label

    @property
    def extra_notes_list(self):
        return lines(self.extra_notes)

    @property
    def overview_paragraphs(self):
        return paragraphs(self.overview)

    @property
    def highlights_list(self):
        return lines(self.highlights)

    @property
    def difficulty_level(self):
        """1–4 for the difficulty meter."""
        return {"easy": 1, "moderate": 2, "challenging": 3, "demanding": 4}.get(self.difficulty, 0)


class PriceTier(models.Model):
    package = models.ForeignKey(Package, on_delete=models.CASCADE, related_name="price_tiers")
    group_size = models.CharField(max_length=60, help_text='e.g. "1 person (private)", "4–6 people"')
    price = models.DecimalField(max_digits=8, decimal_places=0, help_text="USD per person")
    is_best = models.BooleanField(default=False, help_text="Highlight as best price")
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "id"]

    def __str__(self):
        return f"{self.group_size}: ${self.price}"

    @property
    def size_range(self):
        """(min, max) people this tier covers, read from the label: "4–6 people" -> (4, 6), "7+" -> (7, 99)."""
        nums = [int(n) for n in re.findall(r"\d+", self.group_size)]
        if not nums:
            return (0, 0)
        if "+" in self.group_size:
            return (nums[0], 99)
        return (nums[0], nums[-1])


class ItineraryDay(models.Model):
    package = models.ForeignKey(Package, on_delete=models.CASCADE, related_name="itinerary")
    day_label = models.CharField(max_length=20, help_text='e.g. "Day 1" or "Day 2–3"')
    title = models.CharField(max_length=160)
    description = models.TextField(blank=True)
    elevation = models.PositiveIntegerField(null=True, blank=True, help_text="Metres – where you sleep (or the summit)")
    distance = models.CharField(max_length=40, blank=True, help_text='e.g. "11 km"')
    hike_time = models.CharField(max_length=40, blank=True, help_text='e.g. "5–7 hours"')
    habitat = models.CharField(max_length=60, blank=True, help_text='e.g. "Rainforest" or "Game drive"')
    accommodation = models.CharField(max_length=120, blank=True, help_text="Where you sleep that night")
    meals = models.CharField(max_length=40, blank=True, help_text='e.g. "B, L, D"')
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "id"]

    def __str__(self):
        return f"{self.day_label}: {self.title}"


class Inclusion(models.Model):
    INCLUDED, EXCLUDED = "in", "out"
    package = models.ForeignKey(Package, on_delete=models.CASCADE, related_name="inclusions")
    kind = models.CharField(max_length=3, choices=[(INCLUDED, "Included"), (EXCLUDED, "Not included")])
    text = models.CharField(max_length=240)
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "id"]

    def __str__(self):
        return self.text


FAQ_GROUPS = [("general", "General")] + Category.choices


class FAQ(models.Model):
    category = models.CharField(max_length=20, choices=FAQ_GROUPS, db_index=True)
    question = models.CharField(max_length=200)
    answer = models.TextField()
    sort_order = models.PositiveSmallIntegerField(default=100)

    class Meta:
        ordering = ["category", "sort_order", "id"]
        verbose_name = "FAQ"
        verbose_name_plural = "FAQs"

    def __str__(self):
        return self.question


class GalleryPhoto(models.Model):
    class Kind(models.TextChoices):
        KILIMANJARO = "kilimanjaro", "Kilimanjaro"
        SAFARI = "safari", "Safari & Wildlife"
        LANDSCAPE = "landscape", "Craters & Lakes"
        CULTURE = "culture", "Culture & Day Trips"

    image = models.ImageField(upload_to="gallery/")
    caption = models.CharField(max_length=160, blank=True)
    kind = models.CharField(max_length=20, choices=Kind.choices, default=Kind.KILIMANJARO)
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveSmallIntegerField(default=100)
    source_name = models.CharField(max_length=120, blank=True, editable=False,
                                   help_text="Original file name, used by the import command.")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["sort_order", "-created_at"]

    def __str__(self):
        return self.caption or self.image.name



PAGE_PATH = RegexValidator(r"^[a-z0-9]+(?:-[a-z0-9]+)*(?:/[a-z0-9]+(?:-[a-z0-9]+)*)*$",
                           "Use lowercase words with dashes; separate levels with / (e.g. kilimanjaro-climbing/machame-route).")


class Page(models.Model):
    """Every editable page of the site: section hubs (Kilimanjaro Climbing, Tanzania Safaris …), their sub-pages
    (Machame Route, Southern Circuit …) and text pages (Booking Conditions, Privacy Policy …).
    The address can have levels: "kilimanjaro-climbing/machame-route" → /kilimanjaro-climbing/machame-route/.
    Body uses simple Markdown: ## heading, ### subheading, - list item, **bold**, [text](link)."""

    class Layout(models.TextChoices):
        LANDING = "landing", "Landing page (intro, tours, sub-pages, FAQs)"
        TEXT = "text", "Text page (legal, guides)"

    class Hero(models.TextChoices):
        PHOTO = "", "Photo"
        EXPEDITION = "expedition", "Kilimanjaro expedition"
        BINOCULAR = "binocular", "Safari binoculars"
        TOPO = "topo", "Mountain map"

    class Form(models.TextChoices):
        NONE = "", "No form"
        TRAVELLER = "traveller", "Trip enquiry form"
        PARTNER = "partner", "Travel-trade (B2B) form"

    title = models.CharField(max_length=120, help_text="The H1 heading of the page")
    slug = models.CharField(max_length=160, unique=True, validators=[PAGE_PATH],
                            help_text="The page address, e.g. booking-conditions → /booking-conditions/ or "
                                      "kilimanjaro-climbing/machame-route → /kilimanjaro-climbing/machame-route/")
    nav_title = models.CharField(max_length=60, blank=True, help_text="Shorter name for menus and cards (optional)")
    eyebrow = models.CharField(max_length=60, blank=True, help_text="Small label above the title")
    subtitle = models.CharField(max_length=240, blank=True, help_text="One line under the title")
    intro = models.TextField(blank=True, help_text="Opening paragraph(s), shown large")
    body = models.TextField(blank=True)
    image = models.ImageField(upload_to="pages/", blank=True)
    layout = models.CharField(max_length=10, choices=Layout.choices, default=Layout.TEXT)
    hero = models.CharField(max_length=12, choices=Hero.choices, blank=True, default="")
    category = models.CharField(max_length=20, choices=Category.choices, blank=True,
                                help_text="Also list every tour of this trip family, and its FAQs")
    destinations = models.ManyToManyField(Destination, blank=True, related_name="pages")
    form = models.CharField(max_length=10, choices=Form.choices, blank=True, default="")
    cta_title = models.CharField(max_length=120, blank=True)
    show_in_footer = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveSmallIntegerField(default=100)
    seo_title = models.CharField(max_length=70, blank=True)
    seo_description = models.CharField(max_length=160, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["sort_order", "title"]

    def __str__(self):
        return f"/{self.slug}/ – {self.title}"

    def get_absolute_url(self):
        return f"/{self.slug}/"

    @property
    def label(self):
        return self.nav_title or self.title

    @property
    def depth(self):
        return self.slug.count("/")

    @property
    def parent_slug(self):
        from .redirects import PAGE_ALIASES
        parent = self.slug.rsplit("/", 1)[0] if "/" in self.slug else ""
        return PAGE_ALIASES.get(parent, parent)

    def children(self):
        from .redirects import PAGE_ALIASES
        prefixes = [self.slug] + [alias for alias, hub in PAGE_ALIASES.items() if hub == self.slug]
        query = models.Q()
        for prefix in prefixes:
            query |= models.Q(slug__startswith=prefix + "/")
        return [p for p in Page.objects.filter(query, is_active=True) if p.parent_slug == self.slug]

    @property
    def intro_paragraphs(self):
        return paragraphs(self.intro)


class BlogCategory(models.Model):
    name = models.CharField(max_length=60)
    slug = models.SlugField(max_length=70, unique=True)
    sort_order = models.PositiveSmallIntegerField(default=100)

    class Meta:
        ordering = ["sort_order", "name"]
        verbose_name_plural = "Blog categories"

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("tours:blog_category", args=[self.slug])


class BlogPost(models.Model):
    title = models.CharField(max_length=160)
    slug = models.SlugField(max_length=180, unique=True)
    category = models.ForeignKey(BlogCategory, on_delete=models.PROTECT, related_name="posts")
    author = models.CharField(max_length=80, default="NGULI Team")
    published = models.DateField()
    excerpt = models.TextField(help_text="1–2 sentences for cards, search and sharing")
    body = models.TextField(help_text="Simple Markdown: ## heading, ### subheading, - list, **bold**, [text](link)")
    image = models.ImageField(upload_to="blog/", blank=True)
    image_alt = models.CharField(max_length=160, blank=True)
    related_tours = models.ManyToManyField(Package, blank=True, related_name="blog_posts")
    is_published = models.BooleanField(default=True)
    seo_title = models.CharField(max_length=70, blank=True)
    seo_description = models.CharField(max_length=160, blank=True)

    class Meta:
        ordering = ["-published", "-id"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("tours:blog_post", args=[self.slug])

    @property
    def reading_minutes(self):
        return max(1, round(len(self.body.split()) / 200))


class Enquiry(models.Model):
    """Trip and travel-trade requests sent from the website forms."""

    class Kind(models.TextChoices):
        TRAVELLER = "traveller", "Trip enquiry"
        PARTNER = "partner", "Travel trade (B2B)"

    class Status(models.TextChoices):
        NEW = "new", "New"
        REPLIED = "replied", "Replied"
        BOOKED = "booked", "Booked"
        CLOSED = "closed", "Closed"

    kind = models.CharField(max_length=10, choices=Kind.choices, default=Kind.TRAVELLER)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.NEW)
    name = models.CharField("Full name / contact person", max_length=120)
    email = models.EmailField(blank=True)
    phone = models.CharField("Phone / WhatsApp", max_length=40, blank=True)
    country = models.CharField(max_length=80, blank=True)
    # traveller
    travel_date = models.CharField("Travel dates", max_length=80, blank=True)
    flexible_dates = models.BooleanField(default=False)
    adults = models.PositiveSmallIntegerField(null=True, blank=True)
    children = models.CharField("Children and ages", max_length=80, blank=True)
    interests = models.CharField("Destinations / interests", max_length=255, blank=True)
    duration = models.CharField(max_length=40, blank=True)
    accommodation = models.CharField(max_length=40, blank=True)
    budget = models.CharField(max_length=40, blank=True)
    travel_style = models.CharField("Private or joining group", max_length=40, blank=True)
    tour = models.CharField("Tour / page", max_length=160, blank=True)
    # travel trade
    company = models.CharField("Agency / company", max_length=120, blank=True)
    website = models.CharField(max_length=160, blank=True)
    market = models.CharField("Client market", max_length=120, blank=True)
    volume = models.CharField("Expected group size / volume", max_length=120, blank=True)
    services = models.CharField("Services requested", max_length=255, blank=True)
    message = models.TextField(blank=True)
    privacy_ok = models.BooleanField(default=False)
    page = models.CharField(max_length=200, blank=True, help_text="The page the form was sent from")
    created_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField("Internal notes", blank=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "Enquiries"

    def __str__(self):
        return f"{self.name} – {self.get_kind_display()} ({self.created_at:%d %b %Y})"


class Review(models.Model):
    """Real guest reviews only (copied with permission, e.g. from TripAdvisor or Google)."""
    name = models.CharField(max_length=80, help_text='e.g. "Anna, Germany"')
    trip = models.CharField(max_length=120, blank=True, help_text='e.g. "7-Day Machame Route, March 2026"')
    text = models.TextField()
    rating = models.PositiveSmallIntegerField(default=5)
    source = models.CharField(max_length=40, blank=True, help_text='e.g. "TripAdvisor" or "Google"')
    source_url = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveSmallIntegerField(default=100)

    class Meta:
        ordering = ["sort_order", "-id"]

    def __str__(self):
        return f"{self.name}: {self.text[:40]}"
