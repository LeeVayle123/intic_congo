from django.shortcuts import render, redirect
from django.contrib import messages


def language_context(request):
    """Context processor pour injecter la langue courante dans tous les templates."""
    lang = request.session.get("lang", "fr")
    return {"current_lang": lang}


def switch_language(request, lang):
    """Permet de basculer la langue entre 'fr' et 'en' et de rediriger l'utilisateur."""
    if lang in ["fr", "en"]:
        request.session["lang"] = lang
    next_url = request.GET.get("next") or request.META.get("HTTP_REFERER") or "/"
    return redirect(next_url)


def home(request):
    """Affiche la page d'accueil du site public INTIC CONGO DIGITAL HUB."""
    lang = request.GET.get("lang")
    if lang in ["fr", "en"]:
        request.session["lang"] = lang
    current_lang = request.session.get("lang", "fr")
    return render(request, "public/home.html", {"current_lang": current_lang})


def about(request):
    """Affiche la page de présentation d'INTIC CONGO."""
    return render(request, "public/about.html")


def news(request):
    """Affiche la page des actualités publiques."""
    return render(request, "public/news.html")


def contact(request):
    """Affiche et traite le formulaire de contact public."""
    if request.method == "POST":
        nom = request.POST.get("nom", "").strip()
        email = request.POST.get("email", "").strip()
        message = request.POST.get("message", "").strip()

        if nom and email and message:
            messages.success(request, "Votre message a bien été transmis à l'équipe d'INTIC CONGO.")
            return redirect("public:contact")
        messages.error(request, "Veuillez remplir tous les champs obligatoires.")

    return render(request, "public/contact.html")


def administration(request):
    """Redirige vers l'interface d'administration principale."""
    return redirect("administration:dashboard")
