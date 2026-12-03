from django.shortcuts import render
from django.contrib.auth.decorators import login_required


@login_required(login_url="accounts:login")
def dashboard(request):
    """Affiche le tableau de bord de l'espace interne des membres."""
    return render(request, "members/dashboard.html")


@login_required(login_url="accounts:login")
def profile(request):
    """Affiche le profil du membre connecté."""
    return render(request, "members/profile.html")