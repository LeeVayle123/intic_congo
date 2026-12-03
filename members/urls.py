from django.urls import path
from . import views

app_name = "members"

urlpatterns = [
    path("tableau-de-bord/", views.dashboard, name="dashboard"),
    path("profil/", views.profile, name="profile"),
]
