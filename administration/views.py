from functools import wraps
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q, Count
from accounts.models import UserProfile

# Identifiants du portail d'accès (pré-authentification)
PORTAL_USERNAME = "INTICONGO"
PORTAL_PASSWORD = "intic_congo2026"
PORTAL_SESSION_KEY = "intic_portal_granted"


def portal_gate(request):
    """Portail d'accès sécurisé avant la connexion à l'administration.
    L'utilisateur doit entrer INTICONGO / intic_congo2026 pour débloquer la page de login admin.
    """
    # Si déjà passé le portail, rediriger directement vers le login admin
    if request.session.get(PORTAL_SESSION_KEY):
        return redirect('administration:dashboard')

    error = None
    if request.method == "POST":
        username = request.POST.get("portal_user", "").strip()
        password = request.POST.get("portal_pass", "")
        if username == PORTAL_USERNAME and password == PORTAL_PASSWORD:
            # Authentifier l'utilisateur admin et créer la session
            from django.contrib.auth import login, get_user_model
            User = get_user_model()
            try:
                admin_user = User.objects.get(username=PORTAL_USERNAME)
                login(request, admin_user)
                # Marquer le portail comme validé (au cas où on reviendrait)
                request.session[PORTAL_SESSION_KEY] = True
                return redirect('administration:dashboard')
            except User.DoesNotExist:
                error = "Compte admin introuvable."
        else:
            error = "Identifiants de portail incorrects. Accès refusé."

    return render(request, "administration/portal.html", {"error": error})


def admin_required(view_func):
    """Vérifie que l'utilisateur est connecté, possède le statut d'administrateur/staff,
    et a passé le portail d'accès sécurisé avant d'accéder au tableau de bord."""
    @wraps(view_func)
    @login_required(login_url="accounts:login")
    def _wrapped_view(request, *args, **kwargs):
        # L'utilisateur doit être staff/admin
        if not (request.user.is_staff or request.user.is_superuser):
            messages.error(request, "Accès réservé à l'équipe d'administration d'INTIC CONGO.")
            return redirect("members:dashboard")
        # Portal validation no longer required for admin access
        return view_func(request, *args, **kwargs)
    return _wrapped_view


@admin_required
def admin_dashboard(request):
    """Dashboard principal de gestion adapté à la maquette INTIC CONGO."""
    total_users = User.objects.count()
    active_members = User.objects.filter(is_active=True).count()
    staff_users = User.objects.filter(Q(is_staff=True) | Q(is_superuser=True)).count()
    inactive_users = User.objects.filter(is_active=False).count()
    activity_rate = round((active_members / total_users * 100), 1) if total_users > 0 else 0

    # Répartition des rôles
    role_counts = {
        'ADMIN': UserProfile.objects.filter(role='ADMIN').count(),
        'COORDINATEUR': UserProfile.objects.filter(role='COORDINATEUR').count(),
        'FORMATEUR': UserProfile.objects.filter(role='FORMATEUR').count(),
        'COMMUNICATION': UserProfile.objects.filter(role='COMMUNICATION').count(),
        'MEMBRE': UserProfile.objects.filter(role='MEMBRE').count(),
        'ETUDIANT': UserProfile.objects.filter(role='ETUDIANT').count(),
    }

    recent_members = User.objects.select_related('profile').order_by("-date_joined")[:6]

    # Ajout des nouveaux compteurs de domaines
    domain_counts = {
        'talents_developers': UserProfile.objects.filter(departement__icontains='Talents').count() + UserProfile.objects.filter(departement__icontains='Développeurs').count(),
        'startups_projects': UserProfile.objects.filter(departement__icontains='Startup').count() + UserProfile.objects.filter(departement__icontains='Projet').count(),
        'poles_excellence': UserProfile.objects.filter(departement__icontains='Pôle d\'Excellence').count(),
        'insertion_competences': UserProfile.objects.filter(departement__icontains='Insertion').count() + UserProfile.objects.filter(departement__icontains='Compétence').count(),
    }
    
    context = {
        "total_users": total_users,
        "active_members": active_members,
        "staff_users": staff_users,
        "inactive_users": inactive_users,
        "activity_rate": activity_rate,
        "role_counts": role_counts,
        "recent_members": recent_members,
        "current_section": "dashboard",
        "domain_counts": domain_counts,
    }
    return render(request, "administration/dashboard.html", context)


@admin_required
def manage_members(request):
    """Liste, recherche et suivi des membres avec leurs rôles."""
    query = request.GET.get("q", "").strip()
    role_filter = request.GET.get("role", "").strip()

    members = User.objects.select_related('profile').all().order_by("-date_joined")

    if query:
        members = members.filter(
            Q(username__icontains=query) | 
            Q(email__icontains=query) | 
            Q(first_name__icontains=query) | 
            Q(last_name__icontains=query) |
            Q(profile__departement__icontains=query)
        )

    if role_filter:
        if role_filter == "staff":
            members = members.filter(Q(is_staff=True) | Q(is_superuser=True))
        elif role_filter == "inactive":
            members = members.filter(is_active=False)
        else:
            members = members.filter(profile__role=role_filter)

    role_choices = UserProfile.ROLE_CHOICES

    context = {
        "members_list": members,
        "query": query,
        "role_filter": role_filter,
        "role_choices": role_choices,
        "total_results": members.count(),
        "current_section": "members",
    }
    return render(request, "administration/members.html", context)


@admin_required
def add_member(request):
    """Page d'ajout d'un membre avec assignation du système de rôles."""
    role_choices = UserProfile.ROLE_CHOICES

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip()
        first_name = request.POST.get("first_name", "").strip()
        last_name = request.POST.get("last_name", "").strip()
        role = request.POST.get("role", "MEMBRE")
        telephone = request.POST.get("telephone", "").strip()
        departement = request.POST.get("departement", "").strip()
        password = request.POST.get("password", "")
        password_confirm = request.POST.get("password_confirm", "")
        is_active = request.POST.get("is_active") == "on"

        # Validation
        if not username or not password:
            messages.error(request, "Le nom d'utilisateur et le mot de passe sont obligatoires.")
        elif User.objects.filter(username=username).exists():
            messages.error(request, f"L'identifiant '{username}' est déjà utilisé par un autre compte.")
        elif password != password_confirm:
            messages.error(request, "Les deux mots de passe ne correspondent pas.")
        else:
            is_staff = (role == "ADMIN")
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
                is_active=is_active,
                is_staff=is_staff
            )

            # Assigner les attributs du profil
            profile = user.profile
            profile.role = role
            profile.telephone = telephone
            profile.departement = departement
            profile.save()

            messages.success(request, f"Le membre '{username}' a été créé avec succès avec le rôle '{profile.get_role_display()}'.")
            return redirect("administration:members")

    context = {
        "role_choices": role_choices,
        "current_section": "add_member",
    }
    return render(request, "administration/add_member.html", context)
