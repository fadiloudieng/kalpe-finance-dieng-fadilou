from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import redirect, render


def inscription(request):
    # Le formulaire vérifie le mot de passe et l'enregistre haché
    formulaire = UserCreationForm(request.POST or None)
    if request.method == "POST" and formulaire.is_valid():
        login(request, formulaire.save())
        return redirect("accueil")
    return render(request, "comptes/inscription.html", {"formulaire": formulaire})


@login_required  # un visiteur non connecté est renvoyé vers la connexion
def accueil(request):
    return render(request, "comptes/accueil.html")
