from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .classer import classer
from .corrections import commerce
from .importer import lire_releve
from .models import Correction, Transaction

CATEGORIES = (
    "ALIM RESTO TRANSP LOGEM FACTURE TELECOM SANTE EDUC HABILL LOISIR "
    "FAMILLE FRAIS EPARGNE RETRAIT REVENU"
).split()


@login_required
def detail(request, pk):
    # On cherche seulement parmi les transactions de l'utilisateur : sinon 404
    t = get_object_or_404(Transaction, pk=pk, utilisateur=request.user)
    return JsonResponse({"libelle": t.libelle, "montant_fcfa": t.montant_fcfa})


@login_required
def importer(request):
    bilans = []
    if request.method == "POST":
        for fichier in request.FILES.getlist("releves"):
            lignes, rejets = lire_releve(fichier.read())
            nouvelles = 0
            for ligne in lignes:
                _, creee = Transaction.objects.get_or_create(
                    utilisateur=request.user, empreinte=ligne.pop("empreinte"), defaults=ligne
                )
                nouvelles += creee
            bilans.append({"nom": fichier.name, "nouvelles": nouvelles,
                           "deja": len(lignes) - nouvelles, "rejets": rejets})
        classer(request.user)
    return render(request, "depenses/importer.html", {"bilans": bilans})


@login_required
def liste(request):
    classer(request.user)  # rattrape les transactions importées avant le classement
    transactions = Transaction.objects.filter(utilisateur=request.user).order_by("-date_heure")[:200]
    return render(request, "depenses/liste.html", {"transactions": transactions, "categories": CATEGORIES})


@login_required
@require_POST
def corriger(request, pk):
    t = get_object_or_404(Transaction, pk=pk, utilisateur=request.user)
    categorie = request.POST.get("categorie")
    if categorie in CATEGORIES:
        cle = commerce(t.libelle)
        if cle:
            Correction.objects.create(utilisateur=request.user, commerce=cle, categorie=categorie)
        t.categorie, t.confiance = categorie, 1.0
        t.save(update_fields=["categorie", "confiance"])
    return redirect("liste")
