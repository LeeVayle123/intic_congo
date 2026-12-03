from django.urls import path
from . import views

app_name = "public"

urlpatterns = [
    path("", views.home, name="home"),
    path("lang/<str:lang>/", views.switch_language, name="switch_language"),
    path("apropos/", views.about, name="about"),
    path("actualites/", views.news, name="news"),
    path("contact/", views.contact, name="contact"),
]
