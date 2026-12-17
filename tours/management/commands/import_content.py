"""
Load site content from JSON files (see content-prompts/README.md for the format).

    python manage.py import_content                      # every file in content/
    python manage.py import_content content/new-tours.json
    python manage.py import_content my.json --refresh-images

A file can hold any of these lists: "tours", "destinations", "faqs", "pages", "gallery", "blog", "reviews".
Pages can list "tours" and "destinations" (slugs) to show on them; tours can list "pages" (slugs) the same way.
Items are matched by "slug" (FAQs by category + question): existing ones are updated, new ones added.
"image" is a file name inside content/photos/ (or next to the JSON file), or a full https:// URL.
Images are only replaced with --refresh-images, so photos uploaded in the admin are kept.
"""
import json
import urllib.request
from pathlib import Path

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from tours.models import FAQ, FAQ_GROUPS, BlogCategory, Review, BlogPost, Category, Destination, GalleryPhoto, Inclusion, ItineraryDay, Package, Page, PriceTier

CONTENT = Path(settings.BASE_DIR) / "content"
TOUR_FIELDS = {f.name for f in Package._meta.get_fields() if f.concrete and not f.many_to_many} - {"id", "image", "updated_at"}
DEST_FIELDS = {f.name for f in Destination._meta.get_fields() if f.concrete and not f.many_to_many} - {"id", "image"}
PAGE_FIELDS = {f.name for f in Page._meta.get_fields() if f.concrete and not f.many_to_many} - {"id", "image", "updated_at"}
REVIEW_FIELDS = {"name", "trip", "text", "rating", "source", "source_url", "is_active", "sort_order"}
DAY_FIELDS = {"day_label", "title", "description", "elevation", "distance", "hike_time", "habitat", "accommodation", "meals"}
TEXT_LISTS = {"highlights": "\n", "wildlife": "\n", "extra_notes": "\n", "body": "\n\n", "overview": "\n\n"}


def text(value, key):
    """Lists from JSON become the line / paragraph text the models expect."""
    if isinstance(value, list):
        return TEXT_LISTS.get(key, "\n").join(str(v) for v in value)
    return "" if value is None and key not in ("price_from", "nights", "elevation") else value


class Command(BaseCommand):
    help = "Import tours, destinations, FAQs and pages from JSON files."

    def add_arguments(self, parser):
        parser.add_argument("files", nargs="*", help="JSON files (default: every file in content/)")
        parser.add_argument("--refresh-images", action="store_true", help="Replace images that already exist")

    def handle(self, *args, files=(), refresh_images=False, **opts):
        paths = [Path(f) for f in files] or sorted(CONTENT.glob("*.json"))
        if not paths:
            raise CommandError("No JSON files found.")
        self.refresh = refresh_images
        where = f"Supabase bucket '{settings.SUPABASE_BUCKET}'" if settings.USE_SUPABASE_STORAGE else "local media/"
        self.stdout.write(f"Images go to: {where}")
        data = {"destinations": [], "tours": [], "faqs": [], "pages": [], "gallery": [], "blog": [], "reviews": []}
        for p in paths:
            try:
                d = json.loads(p.read_text(encoding="utf-8"))
            except (OSError, ValueError) as e:
                raise CommandError(f"{p}: {e}")
            unknown = set(d) - set(data)
            if unknown:
                raise CommandError(f"{p}: unknown section(s) {', '.join(sorted(unknown))}")
            for k, items in d.items():
                data[k] += [(p.parent, it) for it in items]
        # destinations first: tours link to them
        for base, it in data["destinations"]:
            self._destination(base, it)
        for base, it in data["tours"]:
            self._tour(base, it)
        for base, it in data["faqs"]:
            self._faq(it)
        for base, it in data["pages"]:
            self._page(base, it)
        for base, it in data["tours"]:          # after the pages exist
            if "pages" in it:
                Package.objects.get(slug=it["slug"]).pages.set(Page.objects.filter(slug__in=it["pages"]))
        for base, it in data["reviews"]:
            Review.objects.update_or_create(name=it["name"], trip=it.get("trip", ""),
                                            defaults={k: v for k, v in it.items() if k in REVIEW_FIELDS})
        for base, it in data["gallery"]:
            self._gallery(base, it)
        for base, it in data["blog"]:
            self._post(base, it)
        self.stdout.write(self.style.SUCCESS(
            f"Done: {len(data['tours'])} tours, {len(data['destinations'])} destinations, "
            f"{len(data['faqs'])} FAQs, {len(data['pages'])} pages, {len(data['gallery'])} gallery photos, "
            f"{len(data['blog'])} blog posts, {len(data['reviews'])} reviews."))

    # ---- helpers
    def _image(self, obj, value, base, name):
        if not value or (obj.image and not self.refresh):
            return
        try:
            if str(value).startswith(("http://", "https://")):
                req = urllib.request.Request(value, headers={"User-Agent": "NGULI-site-import"})
                raw = urllib.request.urlopen(req, timeout=30).read()
            else:
                path = next((p for p in (base / "photos" / value, base / value, CONTENT / "photos" / value) if p.exists()), None)
                if not path:
                    self.stderr.write(f"  ! image not found: {value}"); return
                raw = path.read_bytes()
        except Exception as e:  # a missing photo must not stop the import
            self.stderr.write(f"  ! could not get image {value}: {e}"); return
        if obj.image:
            obj.image.delete(save=False)
        ext = Path(str(value).split("?")[0]).suffix.lower() or ".jpg"
        obj.image.save(f"{name}{ext}", ContentFile(raw), save=True)

    @staticmethod
    def _fields(it, allowed):
        return {k: text(v, k) for k, v in it.items() if k in allowed}

    # ---- sections
    @transaction.atomic
    def _destination(self, base, it):
        fields = self._fields(it, DEST_FIELDS - {"slug"})
        obj, new = Destination.objects.update_or_create(slug=it["slug"], defaults=fields)
        self._image(obj, it.get("image"), base, f"destination-{obj.slug}")
        self.stdout.write(f"  {'+' if new else '~'} destination: {obj.name}")

    @transaction.atomic
    def _tour(self, base, it):
        if it.get("category") not in Category.values:
            raise CommandError(f"Tour {it.get('slug')}: category must be one of {', '.join(Category.values)}")
        fields = self._fields(it, TOUR_FIELDS - {"slug"})
        obj, new = Package.objects.update_or_create(slug=it["slug"], defaults=fields)
        if "destinations" in it:
            obj.destinations.set(Destination.objects.filter(slug__in=it["destinations"]))
        if "price_tiers" in it:
            obj.price_tiers.all().delete()
            PriceTier.objects.bulk_create(PriceTier(package=obj, sort_order=i, group_size=t["group_size"], price=t["price"],
                                                    is_best=bool(t.get("is_best"))) for i, t in enumerate(it["price_tiers"]))
        if "itinerary" in it:
            obj.itinerary.all().delete()
            ItineraryDay.objects.bulk_create(
                ItineraryDay(package=obj, sort_order=i, **{k: text(v, k) for k, v in d.items() if k in DAY_FIELDS})
                for i, d in enumerate(it["itinerary"]))
        if "inclusions" in it or "exclusions" in it:
            obj.inclusions.all().delete()
            Inclusion.objects.bulk_create(
                [Inclusion(package=obj, kind=Inclusion.INCLUDED, text=t, sort_order=i) for i, t in enumerate(it.get("inclusions", []))]
                + [Inclusion(package=obj, kind=Inclusion.EXCLUDED, text=t, sort_order=i) for i, t in enumerate(it.get("exclusions", []))])
        self._image(obj, it.get("image"), base, obj.slug)
        self.stdout.write(f"  {'+' if new else '~'} tour: {obj.title}")

    def _faq(self, it):
        if it.get("category") not in dict(FAQ_GROUPS):
            raise CommandError(f"FAQ {it.get('question')}: category must be one of {', '.join(dict(FAQ_GROUPS))}")
        FAQ.objects.update_or_create(category=it["category"], question=it["question"],
                                     defaults={"answer": it["answer"], "sort_order": it.get("sort_order", 100)})

    @transaction.atomic
    def _page(self, base, it):
        fields = self._fields(it, PAGE_FIELDS - {"slug"})
        obj, new = Page.objects.update_or_create(slug=it["slug"], defaults=fields)
        if "tours" in it:
            for tour in Package.objects.filter(slug__in=it["tours"]):
                tour.pages.add(obj)
        if "destinations" in it:
            obj.destinations.set(Destination.objects.filter(slug__in=it["destinations"]))
        self._image(obj, it.get("image"), base, f"page-{obj.slug.replace('/', '-')}")
        self.stdout.write(f"  {'+' if new else '~'} page: {obj.title}")

    def _gallery(self, base, it):
        kind = it.get("kind", "safari")
        if kind not in GalleryPhoto.Kind.values:
            raise CommandError(f"Gallery {it.get('image')}: kind must be one of {', '.join(GalleryPhoto.Kind.values)}")
        obj, new = GalleryPhoto.objects.update_or_create(
            source_name=it["image"], defaults={"caption": it.get("caption", ""), "kind": kind, "sort_order": it.get("sort_order", 100)})
        self._image(obj, it["image"], base, "gallery-" + Path(it["image"]).stem)

    @transaction.atomic
    def _post(self, base, it):
        from django.utils.text import slugify
        cat_name = it.get("category") or "Travel Tips"
        cat, _ = BlogCategory.objects.get_or_create(slug=slugify(cat_name), defaults={"name": cat_name})
        fields = {k: text(it[k], k) for k in ("title", "author", "published", "excerpt", "body", "image_alt",
                                               "is_published", "seo_title", "seo_description") if k in it}
        fields["category"] = cat
        obj, new = BlogPost.objects.update_or_create(slug=it["slug"], defaults=fields)
        if "related_tours" in it:
            obj.related_tours.set(Package.objects.filter(slug__in=it["related_tours"]))
        self._image(obj, it.get("image"), base, f"blog-{obj.slug}")
        self.stdout.write(f"  {'+' if new else '~'} blog: {obj.title}")
