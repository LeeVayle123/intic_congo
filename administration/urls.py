from django.urls import path
from . import views

app_name = "administration"

urlpatterns = [
    path("portail/", views.portal_gate, name="portal"),
    path("", views.admin_dashboard, name="dashboard"),
    path("membres/", views.manage_members, name="members"),
    path("membres/ajouter/", views.add_member, name="add_member"),
]
