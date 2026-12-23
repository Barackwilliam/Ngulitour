from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import FAQ, BlogPost, Enquiry, Destination, GalleryPhoto, Package, Page, PriceTier
from .templatetags.tours_extras import md
from .views import elevation_profile

def machame_pages():
    return list(Package.objects.get(slug="7-day-machame-route").pages.all())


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
        self.assertEqual(Destination.objects.count(), 23)
        self.assertGreater(FAQ.objects.count(), 25)
        self.assertFalse(Page.objects.get(slug="kilimanjaro-packing-list").is_active)
        self.assertTrue(Page.objects.filter(slug="kilimanjaro-climbing/machame-route").exists())
        self.assertIn(Page.objects.get(slug="kilimanjaro-climbing/machame-route"), machame_pages())
        self.assertEqual(GalleryPhoto.objects.count(), 102)
        post = BlogPost.objects.get(slug="best-time-to-climb-kilimanjaro")
        self.assertEqual(post.related_tours.count(), 3)
        machame = Package.objects.get(slug="7-day-machame-route")
        self.assertEqual(machame.itinerary.count(), 7)
        self.assertTrue(machame.image)
        self.assertEqual(set(machame.destinations.values_list("slug", flat=True)), {"kilimanjaro", "moshi"})

    def test_import_is_repeatable(self):
        call_command("import_content", **QUIET)
        self.assertEqual(Package.objects.count(), 15)
        self.assertEqual(Destination.objects.count(), 23)

    def test_no_previous_brand_left(self):
        for p in Package.objects.all():
            for text in (p.title, p.summary, p.overview, p.why):
                self.assertNotIn("Kili Wild", text)

    def test_pages_render(self):
        urls = [reverse("tours:home"), reverse("tours:about"), reverse("tours:gallery"), reverse("tours:contact"),
                reverse("tours:tours"), reverse("tours:destinations"), "/sitemap.xml", "/robots.txt",
                "/tanzania-safaris/", "/cultural-tours/", "/faqs/", "/contact/?type=partner",
                "/blog/", "/blog/category/kilimanjaro/", "/blog/best-time-to-climb-kilimanjaro/", "/thank-you/"]
        urls += [p.get_absolute_url() for p in Page.objects.filter(is_active=True)]
        urls += [p.get_absolute_url() for p in Package.objects.all()]
        urls += [d.get_absolute_url() for d in Destination.objects.all()]
        for url in urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_tour_page(self):
        resp = self.client.get("/tours/7-day-machame-route/")
        self.assertContains(resp, "wa.me/255792288100")
        self.assertContains(resp, "Price on request")
        self.assertNotContains(resp, "$1,900")
        self.assertContains(resp, 'id="enquiry"')
        self.assertContains(resp, "Elevation profile")
        self.assertContains(resp, "NGULI")

    def test_old_addresses_redirect(self):
        for old, new in [("/kilimanjaro/", "/kilimanjaro-climbing/"), ("/about/", "/about-us/"),
                         ("/zanzibar/", "/zanzibar-holidays/"), ("/day-trips/", "/tanzania-day-trips/"),
                         ("/kilimanjaro-packing-list/", "/blog/kilimanjaro-packing-list/"),
                         ("/destinations/serengeti/", "/destinations/serengeti-national-park/")]:
            with self.subTest(old=old):
                resp = self.client.get(old)
                self.assertEqual(resp.status_code, 301)
                self.assertEqual(resp["Location"], new)

    def test_nested_pages_and_menu(self):
        resp = self.client.get("/safaris/southern-circuit/")
        self.assertContains(resp, 'href="/tanzania-safaris/"')        # breadcrumb to the hub
        hub = self.client.get("/kilimanjaro-climbing/")
        self.assertContains(hub, "/kilimanjaro-climbing/umbwe-route/")
        self.assertContains(hub, "7-Day Machame Route")                 # tours of the family
        self.assertContains(self.client.get("/"), 'class="mega')

    def test_no_swahili_phrases(self):
        html = self.client.get("/").content.decode()
        for phrase in ("Twende", "Karibu", "Pole pole", "Jambo", "Hakuna"):
            self.assertNotIn(phrase, html)

    def test_enquiry_form(self):
        resp = self.client.post("/enquiry/", {"kind": "traveller", "name": "Anna", "email": "anna@example.com",
                                              "adults": "2", "interests": ["Safari", "Kilimanjaro"], "privacy_ok": "1"})
        self.assertRedirects(resp, "/thank-you/")
        e = Enquiry.objects.get()
        self.assertEqual((e.interests, e.adults), ("Safari, Kilimanjaro", 2))
        # honeypot and missing details save nothing; a foreign "page" never becomes the redirect
        self.client.post("/enquiry/", {"name": "Bot", "email": "b@x.com", "website_url": "spam"})
        resp = self.client.post("/enquiry/", {"name": "", "page": "https://evil.example"})
        self.assertEqual(resp["Location"], "/contact/?missing=1#enquiry")
        self.assertEqual(Enquiry.objects.count(), 1)
        self.assertEqual(self.client.get("/enquiry/").status_code, 405)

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

    def test_audit_corrections(self):
        """Client audit of December 2026: wording that must not come back, and the Why Travel page."""
        home = self.client.get("/").content.decode()
        self.assertIn("Day Trips · 1 day<", home)
        self.assertNotIn("1 days", home)
        lemosho = self.client.get("/tours/8-day-lemosho-route/").content.decode()
        for claim in ("success rate", "best possible chance", "Best for success", "untouched"):
            self.assertNotIn(claim, home)
            self.assertNotIn(claim, lemosho)
        why = self.client.get("/why-travel-with-nguli/").content.decode()
        self.assertEqual(why.count("<h2>") - why.count("<h2>Your Tanzania journey"), 10)
        self.assertIn('href="/why-travel-with-nguli/"', home)
        for slug in ("booking-conditions", "terms-and-conditions", "privacy-policy"):
            page = self.client.get(f"/{slug}/")
            self.assertNotContains(page, "{email}")
            self.assertContains(page, "mailto:")

    def test_children_text_is_kept(self):
        self.client.post("/enquiry/", {"name": "A", "email": "a@example.com", "adults": "2", "children": "2 (8 and 12)"})
        self.assertEqual(Enquiry.objects.get().children, "2 (8 and 12)")
