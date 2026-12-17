from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.http import HttpResponse
from django.urls import include, path

from tours.sitemaps import BlogSitemap, DestinationSitemap, PackageSitemap, PageSitemap, StaticSitemap


def robots(request):
    base = settings.SITE_URL or request.build_absolute_uri("/").rstrip("/")
    lines = ["User-agent: *", "Disallow: /admin/", "Disallow: /enquiry/", "Disallow: /thank-you/", f"Sitemap: {base}/sitemap.xml"]
    return HttpResponse("\n".join(lines), content_type="text/plain")


urlpatterns = [
    path("admin/", admin.site.urls),
    path("sitemap.xml", sitemap, {"sitemaps": {"packages": PackageSitemap, "destinations": DestinationSitemap, "blog": BlogSitemap, "pages": StaticSitemap, "site-pages": PageSitemap}},
         name="django.contrib.sitemaps.views.sitemap"),
    path("robots.txt", robots),
    path("", include("tours.urls")),
]
if settings.DEBUG and not settings.USE_SUPABASE_STORAGE:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
