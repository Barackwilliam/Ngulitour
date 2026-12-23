"""
NGULI Treks & Safari settings. Secrets come from the environment (Render -> Environment, or a local .env).
See env.example for the full list.
"""
import os
from pathlib import Path

import dj_database_url

BASE_DIR = Path(__file__).resolve().parent.parent


def _load_dotenv(path):
    """Local development: KEY=value lines from .env (git-ignored). Real environment variables win."""
    if not path.exists():
        return
    raw = path.read_bytes()
    # Windows editors/PowerShell may save .env as UTF-16 or UTF-8 with a BOM.
    text = raw.decode("utf-16") if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else raw.decode("utf-8-sig")
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        value = value.split(" #", 1)[0].strip().strip('"').strip("'")
        os.environ.setdefault(key.strip(), value)


_load_dotenv(BASE_DIR / ".env")


def env(name, default=""):
    return os.environ.get(name, default)


def env_bool(name, default=False):
    return env(name, str(default)).strip().lower() in ("1", "true", "yes", "on")


def env_list(name, default=""):
    return [x.strip() for x in env(name, default).split(",") if x.strip()]


DEBUG = env_bool("DJANGO_DEBUG", False)
SECRET_KEY = env("DJANGO_SECRET_KEY")
if not SECRET_KEY:
    if not DEBUG:
        raise RuntimeError("DJANGO_SECRET_KEY is not set")
    SECRET_KEY = "dev-only-insecure-key"

ALLOWED_HOSTS = env_list("ALLOWED_HOSTS", "localhost,127.0.0.1,ngulitours.com,www.ngulitours.com,nguliadventures.com,www.nguliadventures.com")
if env("RENDER_EXTERNAL_HOSTNAME"):
    ALLOWED_HOSTS.append(env("RENDER_EXTERNAL_HOSTNAME"))
CSRF_TRUSTED_ORIGINS = [f"https://{h}" for h in ALLOWED_HOSTS if h not in ("localhost", "127.0.0.1")]

if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True

INSTALLED_APPS = [
    "unfold",                     # modern admin theme (must come before django.contrib.admin)
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sitemaps",
    "django.contrib.humanize",
    "tours",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "tours.context_processors.site",
            ],
            "builtins": ["tours.templatetags.tours_extras"],
        },
    },
]

# Database: DATABASE_URL from Supabase (Project Settings -> Database -> Connection string, "Session pooler").
# Without it (local development) SQLite is used.
DATABASES = {
    "default": dj_database_url.config(
        default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
        conn_max_age=int(env("DB_CONN_MAX_AGE", "60")),
        conn_health_checks=True,
    )
}
if DATABASES["default"]["ENGINE"] == "django.db.backends.postgresql":
    DATABASES["default"].setdefault("OPTIONS", {})["sslmode"] = env("DB_SSLMODE", "require")

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Africa/Dar_es_Salaam"
USE_I18N = True
USE_TZ = True

# Static files: WhiteNoise. Photos (packages, gallery): Supabase Storage through its S3-compatible API when
# SUPABASE_S3_* are set (Supabase -> Storage -> Settings -> S3 access keys); local disk otherwise.
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

SUPABASE_PROJECT_REF = env("SUPABASE_PROJECT_REF")      # the "abcd1234" in https://abcd1234.supabase.co
SUPABASE_BUCKET = env("SUPABASE_BUCKET", "nguli")    # must be a PUBLIC bucket
USE_SUPABASE_STORAGE = bool(
    SUPABASE_PROJECT_REF and env("SUPABASE_S3_ACCESS_KEY_ID") and env("SUPABASE_S3_SECRET_ACCESS_KEY")
)

STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"
                    if not DEBUG else "django.contrib.staticfiles.storage.StaticFilesStorage"},
}
if USE_SUPABASE_STORAGE:
    STORAGES["default"] = {
        "BACKEND": "storages.backends.s3.S3Storage",
        "OPTIONS": {
            "endpoint_url": f"https://{SUPABASE_PROJECT_REF}.supabase.co/storage/v1/s3",
            "region_name": env("SUPABASE_S3_REGION", "eu-central-1"),
            "access_key": env("SUPABASE_S3_ACCESS_KEY_ID"),
            "secret_key": env("SUPABASE_S3_SECRET_ACCESS_KEY"),
            "bucket_name": SUPABASE_BUCKET,
            # Public bucket: plain links, no expiring signatures.
            "custom_domain": f"{SUPABASE_PROJECT_REF}.supabase.co/storage/v1/object/public/{SUPABASE_BUCKET}",
            "querystring_auth": False,
            "file_overwrite": False,
            "default_acl": None,
            "object_parameters": {"CacheControl": "public, max-age=2592000"},
        },
    }

# Page cache shared by all gunicorn workers on the machine, so an admin edit clears it everywhere.
CACHES = {"default": {"BACKEND": "django.core.cache.backends.filebased.FileBasedCache",
                      "LOCATION": env("CACHE_DIR", "/tmp/nguli-cache"), "TIMEOUT": 600}}

DATA_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Business details used across the site (override in the environment if they change).
# Brand and contact details shown across the site. Social links are hidden while empty.
SITE_NAME = env("SITE_NAME", "NGULI Treks & Safari Ltd")
BRAND_MAIN = env("BRAND_MAIN", "NGULI")
BRAND_SUB = env("BRAND_SUB", "Treks & Safari")
SITE_TAGLINE = env("SITE_TAGLINE", "Authentic Tanzania. Expertly Guided.")
WHATSAPP_NUMBER = env("WHATSAPP_NUMBER", "255792288100")          # digits only, with country code
CONTACT_PHONE = env("CONTACT_PHONE", "+255 792 288 100")          # WhatsApp line
OFFICE_PHONE = env("OFFICE_PHONE", "+255 682 288 100")
OFFICE_PHONE_2 = env("OFFICE_PHONE_2", "+255 792 993 907")
CONTACT_EMAIL = env("CONTACT_EMAIL", "info@nguliadventures.com")
INSTAGRAM_URL = env("INSTAGRAM_URL", "")
FACEBOOK_URL = env("FACEBOOK_URL", "")
TRIPADVISOR_URL = env("TRIPADVISOR_URL", "")
LOCATION = env("LOCATION", "Kiusa Street, Moshi, Kilimanjaro, Tanzania")
CITY = "Moshi"

# Prices stay in the admin but are hidden on the site ("Price on request") unless SHOW_PRICES=True.
SHOW_PRICES = env_bool("SHOW_PRICES", False)
# Public address used for canonical links, social previews and the sitemap (no trailing slash).
SITE_URL = env("SITE_URL").rstrip("/")   # e.g. https://www.ngulitours.com once the domain is live; empty = current host
GA4_ID = env("GA4_ID")                                   # Google Analytics 4, loaded only after cookie consent
GOOGLE_SITE_VERIFICATION = env("GOOGLE_SITE_VERIFICATION")   # Search Console meta tag value

# Quote requests are saved in the admin; with EMAIL_HOST set they are also emailed to ENQUIRY_EMAIL.
EMAIL_HOST = env("EMAIL_HOST")
EMAIL_PORT = int(env("EMAIL_PORT", "587"))
EMAIL_HOST_USER = env("EMAIL_HOST_USER")
EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD")
EMAIL_USE_TLS = env_bool("EMAIL_USE_TLS", True)
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", CONTACT_EMAIL)
ENQUIRY_EMAIL = env("ENQUIRY_EMAIL", CONTACT_EMAIL)
EMAIL_BACKEND = ("django.core.mail.backends.smtp.EmailBackend" if EMAIL_HOST
                 else "django.core.mail.backends.locmem.EmailBackend")

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["console"], "level": "WARNING"},
}


# Admin theme (django-unfold): NGULI colours, sidebar with icons, dashboard with counts.
from django.templatetags.static import static  # noqa: E402
from django.urls import reverse_lazy  # noqa: E402


_FILTERS = ("category__exact", "is_active__exact", "is_published__exact")


def _nav(title, icon, model, query=""):
    """Sidebar link; with `query` it is a filtered list, active only when that filter is on."""
    url = reverse_lazy(f"admin:tours_{model}_changelist")
    want = dict(p.split("=") for p in query.lstrip("?").split("&")) if query else {}

    def active(request):
        if not request.path.startswith(str(url)) or request.path.endswith("/add/"):
            return False
        return {k: request.GET[k] for k in _FILTERS if k in request.GET} == want

    return {"title": title, "icon": icon, "active": active,
            "link": (lambda request: f"{url}{query}") if query else url}


def _add(title, icon, model):
    url = reverse_lazy(f"admin:tours_{model}_add")
    return {"title": title, "icon": icon, "link": url, "active": lambda request: request.path == str(url)}


UNFOLD = {
    "SITE_TITLE": "NGULI Admin",
    "SITE_HEADER": "NGULI Treks & Safari",
    "SITE_SUBHEADER": "Website content",
    "SITE_URL": "/",
    "SITE_ICON": lambda request: static("img/favicon.png"),
    "SITE_FAVICONS": [{"rel": "icon", "type": "image/png", "href": lambda request: static("img/favicon.png")}],
    "SHOW_VIEW_ON_SITE": True,
    "STYLES": [lambda request: static("css/admin.css")],
    "SCRIPTS": [lambda request: static("js/admin.js")],
    "DASHBOARD_CALLBACK": "tours.admin.dashboard_callback",
    "BORDER_RADIUS": "8px",
    "COLORS": {
        "primary": {
            "50": "oklch(97.6% .018 158)", "100": "oklch(94.6% .036 158)", "200": "oklch(89.5% .062 158)",
            "300": "oklch(81.5% .092 158)", "400": "oklch(70.5% .112 158)", "500": "oklch(59% .112 158)",
            "600": "oklch(50% .098 158)", "700": "oklch(43% .083 158)", "800": "oklch(36% .068 158)",
            "900": "oklch(30.5% .055 158)", "950": "oklch(22% .042 158)",
        },
    },
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": False,
        "navigation": [
            {"title": "Overview", "items": [
                {"title": "Dashboard", "icon": "space_dashboard", "link": reverse_lazy("admin:index")},
                {"title": "View website", "icon": "open_in_new", "link": "/", "active": False},
            ]},
            {"title": "Enquiries", "separator": True, "items": [
                _nav("New enquiries", "mark_email_unread", "enquiry", "?status__exact=new"),
                _nav("All enquiries", "mail", "enquiry"),
                _nav("Travel trade (B2B)", "handshake", "enquiry", "?kind__exact=partner"),
            ]},
            {"title": "Quick add", "separator": True, "items": [
                _add("New tour", "add_location_alt", "package"),
                _add("Write a blog post", "edit_note", "blogpost"),
                _add("New destination", "add_road", "destination"),
                _add("Upload a photo", "add_photo_alternate", "galleryphoto"),
            ]},
            {"title": "Tours", "separator": True, "items": [
                _nav("All tours & prices", "landscape", "package"),
                _nav("Tanzania safaris", "pets", "package", "?category__exact=tanzania-safaris"),
                _nav("Kilimanjaro", "terrain", "package", "?category__exact=kilimanjaro"),
                _nav("Mount Meru", "volcano", "package", "?category__exact=mount-meru"),
                _nav("Zanzibar", "beach_access", "package", "?category__exact=zanzibar"),
                _nav("Day trips", "wb_sunny", "package", "?category__exact=day-trips"),
                _nav("Culture & community", "diversity_3", "package", "?category__exact=cultural-tours"),
                _nav("Combined tours", "join_inner", "package", "?category__exact=combined-tours"),
                _nav("Mountain hikes", "hiking", "package", "?category__exact=mountain-hikes"),
                _nav("Hidden tours", "visibility_off", "package", "?is_active__exact=0"),
            ]},
            {"title": "Trip info", "separator": True, "items": [
                _nav("Destinations", "map", "destination"),
                _nav("FAQs", "help", "faq"),
                _nav("Guest reviews", "reviews", "review"),
            ]},
            {"title": "Content", "separator": True, "items": [
                _nav("Blog posts", "article", "blogpost"),
                _nav("Blog drafts", "draft", "blogpost", "?is_published__exact=0"),
                _nav("Blog categories", "label", "blogcategory"),
                _nav("Pages", "description", "page"),
                _nav("Landing pages", "dashboard", "page", "?layout__exact=landing"),
                _nav("Gallery", "photo_library", "galleryphoto"),
            ]},
            {"title": "Account", "separator": True, "items": [
                {"title": "Users", "icon": "group", "link": reverse_lazy("admin:auth_user_changelist")},
                {"title": "Groups & permissions", "icon": "admin_panel_settings", "link": reverse_lazy("admin:auth_group_changelist")},
                {"title": "Change password", "icon": "key", "link": reverse_lazy("admin:password_change")},
            ]},
        ],
    },
}
