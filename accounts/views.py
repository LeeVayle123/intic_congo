from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages

# Clé de session du portail admin
PORTAL_SESSION_KEY = "intic_portal_granted"


def login_view(request):
    """Authentifie un membre ou un administrateur et ouvre sa session."""
    if request.user.is_authenticated:
        if request.user.is_staff or request.user.is_superuser:
            return redirect("administration:dashboard")
        return redirect("members:dashboard")

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            if user.is_staff or user.is_superuser:
                # Marquer le portail comme validé pour éviter la redirection supplémentaire
                request.session[PORTAL_SESSION_KEY] = True
                messages.success(request, "Connexion réussie. Bienvenue dans l'espace d'administration.")
                return redirect("administration:dashboard")
            messages.success(request, "Connexion réussie. Bienvenue dans l'espace membre.")
            return redirect("members:dashboard")
        messages.error(request, "Identifiants incorrects.")

    return render(request, "accounts/login.html")


def logout_view(request):
    """Déconnecte l'utilisateur actif et renvoie vers l'accueil public."""
    logout(request)
    request.session.pop(PORTAL_SESSION_KEY, None)
    messages.info(request, "Vous avez été déconnecté.")
    return redirect("public:home")


def register_view(request):
    """Permet de créer un compte membre de base pour la V1."""
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")

        if not username or not email or not password:
            messages.error(request, "Tous les champs sont requis.")
        elif User.objects.filter(username=username).exists():
            messages.error(request, "Ce nom d'utilisateur existe déjà.")
        else:
            user = User.objects.create_user(username=username, email=email, password=password)
            login(request, user)
            messages.success(request, "Votre compte a été créé avec succès.")
            return redirect("members:dashboard")

    return render(request, "accounts/register.html")
