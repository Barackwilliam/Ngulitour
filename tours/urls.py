from django.urls import path

from . import views

app_name = "tours"

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("gallery/", views.gallery, name="gallery"),
    path("contact/", views.contact, name="contact"),
    path("destinations/", views.destinations, name="destinations"),
    path("destinations/<slug:slug>/", views.destination_detail, name="destination"),
    path("tours/", views.tours_all, name="tours"),
    path("tours/<slug:slug>/", views.package_detail, name="package"),
    path("blog/", views.blog, name="blog"),
    path("blog/category/<slug:slug>/", views.blog, name="blog_category"),
    path("blog/<slug:slug>/", views.blog_post, name="blog_post"),
    # last: trip families (/kilimanjaro/, /tanzania-safaris/ …) and text pages (/booking-conditions/ …)
    path("<slug:category>/", views.category, name="category"),
    path("<slug:slug>/", views.slug_page, name="slug"),
]
