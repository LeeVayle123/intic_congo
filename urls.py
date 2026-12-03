from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("public.urls")),
    path("comptes/", include("accounts.urls")),
    path("espace-membre/", include("members.urls")),
    path("administration/", include("administration.urls")),
]
