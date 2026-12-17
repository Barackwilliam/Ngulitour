from django.urls import path

from . import views

app_name = "tours"

urlpatterns = [
    path("", views.home, name="home"),
    path("about-us/", views.about, name="about"),
    path("gallery/", views.gallery, name="gallery"),
    path("contact/", views.contact, name="contact"),
    path("faqs/", views.faqs, name="faqs"),
    path("enquiry/", views.enquiry, name="enquiry"),
    path("thank-you/", views.thank_you, name="thank_you"),
    path("destinations/", views.destinations, name="destinations"),
    path("destinations/<slug:slug>/", views.destination_detail, name="destination"),
    path("tours/", views.tours_all, name="tours"),
    path("tours/<slug:slug>/", views.package_detail, name="package"),
    path("blog/", views.blog, name="blog"),
    path("blog/category/<slug:slug>/", views.blog, name="blog_category"),
    path("blog/<slug:slug>/", views.blog_post, name="blog_post"),
    # last: every admin Page (/kilimanjaro-climbing/machame-route/ …), old addresses (301) and trip families
    path("<path:path>/", views.page_router, name="page"),
]
