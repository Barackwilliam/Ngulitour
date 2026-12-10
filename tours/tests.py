from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import FAQ, BlogPost, Destination, GalleryPhoto, Package, Page, PriceTier
from .templatetags.tours_extras import md
from .views import elevation_profile

QUIET = {"verbosity": 0, "stdout": open("/dev/null", "w"), "stderr": open("/dev/null", "w")}


@override_settings(STORAGES={
    "default": {"BACKEND": "django.core.files.storage.InMemoryStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
})
class SiteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("import_content", **QUIET)

    def test_import_loads_everything(self):
        self.assertEqual(Package.objects.count(), 15)
        self.assertEqual(Destination.objects.count(), 8)
        self.assertGreater(FAQ.objects.count(), 10)
        self.assertTrue(Page.objects.filter(slug="kilimanjaro-packing-list").exists())
        self.assertEqual(GalleryPhoto.objects.count(), 79)
        post = BlogPost.objects.get(slug="best-time-to-climb-kilimanjaro")
        self.assertEqual(post.related_tours.count(), 3)
        machame = Package.objects.get(slug="7-day-machame-route")
        self.assertEqual(machame.itinerary.count(), 7)
        self.assertTrue(machame.image)
        self.assertEqual(set(machame.destinations.values_list("slug", flat=True)), {"kilimanjaro", "moshi"})

    def test_import_is_repeatable(self):
        call_command("import_content", **QUIET)
        self.assertEqual(Package.objects.count(), 15)
        self.assertEqual(Destination.objects.count(), 8)

    def test_no_previous_brand_left(self):
        for p in Package.objects.all():
            for text in (p.title, p.summary, p.overview, p.why):
                self.assertNotIn("Kili Wild", text)

    def test_pages_render(self):
        urls = [reverse("tours:home"), reverse("tours:about"), reverse("tours:gallery"), reverse("tours:contact"),
                reverse("tours:tours"), reverse("tours:destinations"), "/sitemap.xml", "/robots.txt",
                "/kilimanjaro/", "/tanzania-safaris/", "/zanzibar/", "/day-trips/", "/cultural-tours/",
                "/kilimanjaro-packing-list/", "/blog/", "/blog/category/kilimanjaro/",
                "/blog/best-time-to-climb-kilimanjaro/"]
        urls += [p.get_absolute_url() for p in Package.objects.all()]
        urls += [d.get_absolute_url() for d in Destination.objects.all()]
        for url in urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_tour_page(self):
        resp = self.client.get("/tours/7-day-machame-route/")
        self.assertContains(resp, "wa.me/255792288100")
        self.assertContains(resp, "Elevation profile")
        self.assertContains(resp, "NGULI")

    def test_unknown_address_404(self):
        self.assertEqual(self.client.get("/no-such-page/").status_code, 404)
        self.assertEqual(self.client.get("/tours/no-such-tour/").status_code, 404)

    def test_markdown(self):
        html = md("## Title\n\n- one\n- **two**\n\nText with [link](/tours/) <b>x</b>")
        self.assertIn("<h2>Title</h2>", html)
        self.assertIn("<li><strong>two</strong></li>", html)
        self.assertIn('<a href="/tours/">link</a>', html)
        self.assertIn("&lt;b&gt;", html)

    def test_elevation_profile_and_tiers(self):
        prof = elevation_profile(list(Package.objects.get(slug="8-day-lemosho-route").itinerary.all()))
        self.assertEqual(prof["peak"]["elev"], 5895)
        self.assertEqual(PriceTier(group_size="4–6 people").size_range, (4, 6))

    def test_static_images_exist(self):
        """Every static image a template or showcase uses must exist (a missing one is a 500 in production)."""
        import re
        from pathlib import Path
        from django.conf import settings
        root = Path(settings.BASE_DIR)
        files = list((root / "templates").rglob("*.html")) + list((root / "tours").glob("*.py"))
        refs = {m for f in files for m in re.findall(r"img/[\w/.-]+\.(?:jpg|png|webp|svg)", f.read_text())}
        missing = sorted(r for r in refs if not (root / "static" / r).exists())
        self.assertEqual(missing, [])
