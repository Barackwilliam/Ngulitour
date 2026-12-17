from django.contrib import admin
from django.contrib.auth.admin import GroupAdmin as BaseGroupAdmin, UserAdmin as BaseUserAdmin
from django.contrib.auth.models import Group, User
from unfold.admin import ModelAdmin, StackedInline, TabularInline
from unfold.forms import AdminPasswordChangeForm, UserChangeForm, UserCreationForm
from django.utils.html import format_html

from .models import BlogCategory, BlogPost, Enquiry, FAQ, Review, Destination, GalleryPhoto, Inclusion, ItineraryDay, Package, Page, PriceTier

admin.site.site_header = "NGULI Treks & Safari – Admin"
admin.site.site_title = "NGULI Treks & Safari"
admin.site.index_title = "Dashboard"


def thumb(image, size=60):
    if not image:
        return "—"
    return format_html('<img src="{}" alt="" class="kw-thumb" style="width:{}px;height:{}px;min-width:{}px;'
                       'border-radius:8px;object-fit:cover;display:block">', image.url, round(size * 1.4), size, round(size * 1.4))


class PriceTierInline(TabularInline):
    model = PriceTier
    extra = 0
    tab = True
    fields = ("group_size", "price", "is_best", "sort_order")


class ItineraryDayInline(StackedInline):
    model = ItineraryDay
    extra = 0
    tab = True
    fields = (("day_label", "sort_order"), "title", "description", ("elevation", "distance", "hike_time", "habitat"))


class InclusionInline(TabularInline):
    model = Inclusion
    extra = 0
    tab = True
    fields = ("kind", "text", "sort_order")


@admin.register(Package)
class PackageAdmin(ModelAdmin):
    list_display = ("preview", "title", "category", "duration_days", "price_from", "is_featured", "is_active",
                    "sort_order")
    list_display_links = ("preview", "title")
    list_editable = ("price_from", "is_featured", "is_active", "sort_order")
    list_filter = ("category", "is_featured", "is_active")
    search_fields = ("title", "subtitle", "summary")
    prepopulated_fields = {"slug": ("title",)}
    filter_horizontal = ("destinations", "pages")
    inlines = [PriceTierInline, ItineraryDayInline, InclusionInline]
    readonly_fields = ("preview_large",)
    fieldsets = (
        ("Basics", {"classes": ["tab"], "fields": ("category", "title", "slug", "subtitle", "badge", "duration_days")}),
        ("Short text", {"classes": ["tab"], "fields": ("summary", "why")}),
        ("Full description", {"classes": ["tab"], "fields": ("overview", "highlights")}),
        ("Key facts", {"classes": ["tab"], "fields": ("difficulty", "max_altitude", "accommodation", "best_for", "best_time",
                                  "start_point", "end_point", "meals", "transport", "destinations", "pages")}),
        ("Price", {"classes": ["tab"], "fields": ("price_from", "price_note", "tips_note", "extra_notes"),
                   "description": "Prices are hidden on the website (\"Price on request\") unless SHOW_PRICES is switched on."}),
        ("SEO", {"classes": ["tab"], "fields": ("seo_title", "seo_description")}),
        ("Photo", {"classes": ["tab"], "fields": ("image", "preview_large")}),
        ("Display", {"classes": ["tab"], "fields": ("is_featured", "is_active", "sort_order")}),
    )

    @admin.display(description="")
    def preview(self, obj):
        return thumb(obj.image, 44)

    @admin.display(description="Current photo")
    def preview_large(self, obj):
        return thumb(obj.image, 160)


@admin.register(Destination)
class DestinationAdmin(ModelAdmin):
    list_display = ("preview", "name", "region", "kind", "is_active", "sort_order")
    list_display_links = ("preview", "name")
    list_editable = ("is_active", "sort_order")
    list_filter = ("region", "kind")
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ("preview_large",)
    fieldsets = (
        ("Basics", {"classes": ["tab"], "fields": ("name", "slug", "swahili", "kind", "region", "tagline")}),
        ("Text", {"classes": ["tab"], "fields": ("intro", "body", "highlights", "wildlife")}),
        ("Facts", {"classes": ["tab"], "fields": ("size", "known_for", "best_time", "map_key")}),
        ("SEO", {"classes": ["tab"], "fields": ("seo_title", "seo_description")}),
        ("Photo", {"classes": ["tab"], "fields": ("image", "preview_large")}),
        ("Display", {"classes": ["tab"], "fields": ("is_active", "sort_order")}),
    )

    @admin.display(description="")
    def preview(self, obj):
        return thumb(obj.image, 44)

    @admin.display(description="Current photo")
    def preview_large(self, obj):
        return thumb(obj.image, 160)


@admin.register(FAQ)
class FAQAdmin(ModelAdmin):
    list_display = ("question", "category", "sort_order")
    list_editable = ("sort_order",)
    list_filter = ("category",)
    search_fields = ("question", "answer")


@admin.register(GalleryPhoto)
class GalleryPhotoAdmin(ModelAdmin):
    list_display = ("preview", "caption", "kind", "is_active", "sort_order")
    list_display_links = ("preview",)
    list_editable = ("caption", "kind", "is_active", "sort_order")
    list_filter = ("kind", "is_active")
    search_fields = ("caption",)
    list_per_page = 50

    @admin.display(description="")
    def preview(self, obj):
        return thumb(obj.image)


@admin.register(BlogCategory)
class BlogCategoryAdmin(ModelAdmin):
    list_display = ("name", "slug", "sort_order")
    list_editable = ("sort_order",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(BlogPost)
class BlogPostAdmin(ModelAdmin):
    list_display = ("preview", "title", "category", "published", "is_published")
    list_display_links = ("preview", "title")
    list_editable = ("is_published",)
    list_filter = ("category", "is_published")
    search_fields = ("title", "excerpt", "body")
    prepopulated_fields = {"slug": ("title",)}
    filter_horizontal = ("related_tours",)
    date_hierarchy = "published"
    fieldsets = (
        ("Basics", {"classes": ["tab"], "fields": ("title", "slug", "category", "author", "published", "is_published")}),
        ("Text", {"classes": ["tab"], "fields": ("excerpt", "body")}),
        ("Photo", {"classes": ["tab"], "fields": ("image", "image_alt")}),
        ("Links & SEO", {"classes": ["tab"], "fields": ("related_tours", "seo_title", "seo_description")}),
    )

    @admin.display(description="")
    def preview(self, obj):
        return thumb(obj.image, 44)


@admin.register(Page)
class PageAdmin(ModelAdmin):
    list_display = ("title", "address", "layout", "show_in_footer", "is_active", "sort_order", "updated_at")
    list_display_links = ("title",)
    list_editable = ("show_in_footer", "is_active", "sort_order")
    list_filter = ("layout", "is_active", "show_in_footer", "form")
    search_fields = ("title", "slug", "intro", "body")
    filter_horizontal = ("destinations",)
    readonly_fields = ("preview_large", "page_tours")
    ordering = ("slug",)
    fieldsets = (
        ("Basics", {"classes": ["tab"], "fields": ("title", "slug", "nav_title", "eyebrow", "subtitle", "layout",
                                                   "is_active", "show_in_footer", "sort_order")}),
        ("Text", {"classes": ["tab"], "fields": ("intro", "body"),
                  "description": "Simple Markdown: ## Heading, ### Subheading, - list item, **bold**, [link](/contact/)."}),
        ("Tours & places", {"classes": ["tab"], "fields": ("category", "page_tours", "destinations"),
                            "description": "Choose a trip family to list all of its tours, or add this page to single "
                                           "tours from the tour's own Key facts tab."}),
        ("Hero & form", {"classes": ["tab"], "fields": ("hero", "image", "preview_large", "form", "cta_title")}),
        ("SEO", {"classes": ["tab"], "fields": ("seo_title", "seo_description")}),
    )

    @admin.display(description="Address")
    def address(self, obj):
        return format_html('<a href="{}" target="_blank">{}</a>', obj.get_absolute_url(), obj.get_absolute_url())

    @admin.display(description="Current photo")
    def preview_large(self, obj):
        return thumb(obj.image, 160)

    @admin.display(description="Tours added to this page")
    def page_tours(self, obj):
        return ", ".join(t.title for t in obj.tours.all()) or "—"


@admin.register(Enquiry)
class EnquiryAdmin(ModelAdmin):
    list_display = ("name", "kind", "status", "contact", "summary", "created_at")
    list_editable = ("status",)
    list_filter = ("status", "kind", "created_at")
    search_fields = ("name", "email", "phone", "company", "message", "tour")
    date_hierarchy = "created_at"
    readonly_fields = ("created_at", "page", "privacy_ok")
    fieldsets = (
        ("Contact", {"classes": ["tab"], "fields": ("kind", "status", "name", "email", "phone", "country", "created_at",
                                                     "page", "privacy_ok")}),
        ("Trip", {"classes": ["tab"], "fields": ("tour", "travel_date", "flexible_dates", "adults", "children",
                                                  "interests", "duration", "accommodation", "budget", "travel_style")}),
        ("Travel trade", {"classes": ["tab"], "fields": ("company", "website", "market", "volume", "services")}),
        ("Message & notes", {"classes": ["tab"], "fields": ("message", "notes")}),
    )

    @admin.display(description="Contact")
    def contact(self, obj):
        return obj.email or obj.phone

    @admin.display(description="About")
    def summary(self, obj):
        return obj.tour or obj.company or obj.interests[:50] or "—"


@admin.register(Review)
class ReviewAdmin(ModelAdmin):
    list_display = ("name", "trip", "rating", "source", "is_active", "sort_order")
    list_editable = ("is_active", "sort_order")
    search_fields = ("name", "trip", "text")


# Users & groups in the same theme.
admin.site.unregister(User)
admin.site.unregister(Group)


@admin.register(User)
class UserAdmin(BaseUserAdmin, ModelAdmin):
    form = UserChangeForm
    add_form = UserCreationForm
    change_password_form = AdminPasswordChangeForm


@admin.register(Group)
class GroupAdmin(BaseGroupAdmin, ModelAdmin):
    pass


def dashboard_callback(request, context):
    """Counts and shortcuts for the admin home page (templates/admin/index.html)."""
    from django.urls import reverse
    url = lambda name: reverse(f"admin:tours_{name}")  # noqa: E731
    context.update({
        "stats": [
            {"label": "New enquiries", "value": Enquiry.objects.filter(status=Enquiry.Status.NEW).count(), "icon": "mail",
             "link": url("enquiry_changelist") + "?status__exact=new", "note": f"{Enquiry.objects.count()} in total",
             "warn": Enquiry.objects.filter(status=Enquiry.Status.NEW).exists()},
            {"label": "Tours", "value": Package.objects.filter(is_active=True).count(), "icon": "landscape",
             "link": url("package_changelist"), "note": f"{Page.objects.filter(is_active=True).count()} pages"},
            {"label": "Destinations", "value": Destination.objects.filter(is_active=True).count(), "icon": "map",
             "link": url("destination_changelist"), "note": "parks, mountains, towns"},
            {"label": "Blog posts", "value": BlogPost.objects.filter(is_published=True).count(), "icon": "article",
             "link": url("blogpost_changelist"), "note": f"{BlogPost.objects.filter(is_published=False).count()} drafts"},

        ],
        "shortcuts": [
            {"label": "Add a tour", "note": "Itinerary, prices, photo", "icon": "add_location_alt",
             "image": "img/slides/migration.jpg", "link": url("package_add")},
            {"label": "Write a blog post", "note": "Stories & travel tips", "icon": "edit_note",
             "image": "img/safari.jpg", "link": url("blogpost_add")},
            {"label": "Upload photos", "note": "Gallery on /gallery/", "icon": "add_photo_alternate",
             "image": "img/zanzibar.jpg", "link": url("galleryphoto_add")},
            {"label": "Edit pages", "note": "Hubs, routes, legal pages", "icon": "description",
             "image": "img/slides/maasai.jpg", "link": url("page_changelist")},
        ],
        "recent_tours": Package.objects.order_by("-id")[:6],
        "recent_posts": BlogPost.objects.order_by("-published")[:5],
    })
    return context
