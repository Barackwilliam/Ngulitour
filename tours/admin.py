from django.contrib import admin
from django.utils.html import format_html

from .models import BlogCategory, BlogPost, FAQ, Destination, GalleryPhoto, Inclusion, ItineraryDay, Package, Page, PriceTier

admin.site.site_header = "NGULI Treks & Safari – Admin"
admin.site.site_title = "NGULI Treks & Safari"
admin.site.index_title = "Manage packages, prices, destinations and photos"


def thumb(image, size=60):
    if not image:
        return "—"
    return format_html('<img src="{}" style="height:{}px;border-radius:6px;object-fit:cover">', image.url, size)


class PriceTierInline(admin.TabularInline):
    model = PriceTier
    extra = 0
    fields = ("group_size", "price", "is_best", "sort_order")


class ItineraryDayInline(admin.StackedInline):
    model = ItineraryDay
    extra = 0
    fields = (("day_label", "sort_order"), "title", "description", ("elevation", "distance", "hike_time", "habitat"))


class InclusionInline(admin.TabularInline):
    model = Inclusion
    extra = 0
    fields = ("kind", "text", "sort_order")


@admin.register(Package)
class PackageAdmin(admin.ModelAdmin):
    list_display = ("preview", "title", "category", "duration_days", "price_from", "is_featured", "is_active",
                    "sort_order")
    list_display_links = ("preview", "title")
    list_editable = ("price_from", "is_featured", "is_active", "sort_order")
    list_filter = ("category", "is_featured", "is_active")
    search_fields = ("title", "subtitle", "summary")
    prepopulated_fields = {"slug": ("title",)}
    filter_horizontal = ("destinations",)
    inlines = [PriceTierInline, ItineraryDayInline, InclusionInline]
    readonly_fields = ("preview_large",)
    fieldsets = (
        (None, {"fields": ("category", "title", "slug", "subtitle", "badge", "duration_days")}),
        ("Short text", {"fields": ("summary", "why")}),
        ("Full description", {"fields": ("overview", "highlights")}),
        ("Key facts", {"fields": ("difficulty", "max_altitude", "accommodation", "best_for", "best_time",
                                  "destinations")}),
        ("Price", {"fields": ("price_from", "price_note", "tips_note", "extra_notes")}),
        ("Photo", {"fields": ("image", "preview_large")}),
        ("Display", {"fields": ("is_featured", "is_active", "sort_order")}),
    )

    @admin.display(description="")
    def preview(self, obj):
        return thumb(obj.image, 44)

    @admin.display(description="Current photo")
    def preview_large(self, obj):
        return thumb(obj.image, 160)


@admin.register(Destination)
class DestinationAdmin(admin.ModelAdmin):
    list_display = ("preview", "name", "kind", "size", "is_active", "sort_order")
    list_display_links = ("preview", "name")
    list_editable = ("is_active", "sort_order")
    list_filter = ("kind",)
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ("preview_large",)
    fieldsets = (
        (None, {"fields": ("name", "slug", "swahili", "kind", "tagline")}),
        ("Text", {"fields": ("intro", "body", "highlights", "wildlife")}),
        ("Facts", {"fields": ("size", "known_for", "best_time", "map_key")}),
        ("Photo", {"fields": ("image", "preview_large")}),
        ("Display", {"fields": ("is_active", "sort_order")}),
    )

    @admin.display(description="")
    def preview(self, obj):
        return thumb(obj.image, 44)

    @admin.display(description="Current photo")
    def preview_large(self, obj):
        return thumb(obj.image, 160)


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ("question", "category", "sort_order")
    list_editable = ("sort_order",)
    list_filter = ("category",)
    search_fields = ("question", "answer")


@admin.register(GalleryPhoto)
class GalleryPhotoAdmin(admin.ModelAdmin):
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
class BlogCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "sort_order")
    list_editable = ("sort_order",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ("preview", "title", "category", "published", "is_published")
    list_display_links = ("preview", "title")
    list_editable = ("is_published",)
    list_filter = ("category", "is_published")
    search_fields = ("title", "excerpt", "body")
    prepopulated_fields = {"slug": ("title",)}
    filter_horizontal = ("related_tours",)
    date_hierarchy = "published"
    fieldsets = (
        (None, {"fields": ("title", "slug", "category", "author", "published", "is_published")}),
        ("Text", {"fields": ("excerpt", "body")}),
        ("Photo", {"fields": ("image", "image_alt")}),
        ("Links & SEO", {"fields": ("related_tours", "seo_title", "seo_description")}),
    )

    @admin.display(description="")
    def preview(self, obj):
        return thumb(obj.image, 44)


@admin.register(Page)
class PageAdmin(admin.ModelAdmin):
    list_display = ("title", "slug", "show_in_footer", "is_active", "sort_order", "updated_at")
    list_editable = ("show_in_footer", "is_active", "sort_order")
    search_fields = ("title", "body")
    prepopulated_fields = {"slug": ("title",)}
    fieldsets = (
        (None, {"fields": ("title", "slug", "subtitle", "is_active", "show_in_footer", "sort_order")}),
        ("Text", {"fields": ("body",), "description": "Simple Markdown: ## Heading, - list item, **bold**, [link](/contact/)."}),
        ("Photo & SEO", {"fields": ("image", "seo_title", "seo_description")}),
    )

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        field = super().formfield_for_dbfield(db_field, request, **kwargs)
        if db_field.name == "slug":
            field.help_text = "The page address, e.g. booking-conditions → /booking-conditions/"
        return field
