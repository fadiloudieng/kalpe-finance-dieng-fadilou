from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render

from .classer import classer
from .importer import lire_releve
from .models import Transaction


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
    return render(request, "depenses/liste.html", {"transactions": transactions})
