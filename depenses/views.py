from statistics import median

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .classer import classer
from .corrections import commerce
from .importer import lire_releve
from .prevision import CATEGORIES_DEPENSE, prevoir
from .models import Correction, Plafond, Transaction
from .tableau import alerte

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


@login_required
def budget(request):
    classer(request.user)
    debits = list(
        Transaction.objects.filter(
            utilisateur=request.user, sens="debit", categorie__in=CATEGORIES_DEPENSE
        ).values_list("date_heure", "categorie", "montant_fcfa")
    )
    if not debits:
        return render(request, "depenses/budget.html", {"lignes": []})

    # Un mois est numéroté année * 12 + (mois - 1) pour ne sauter aucun mois vide
    def numero(date):
        return date.year * 12 + date.month - 1

    premier = min(numero(d) for d, _, _ in debits)
    dernier = max(numero(d) for d, _, _ in debits)
    lignes = []
    for categorie in CATEGORIES_DEPENSE:
        montants = [m for _, c, m in debits if c == categorie]
        # Montant aberrant : plus de 30 fois la médiane de la catégorie
        limite = 30 * median(montants) if montants else 0
        totaux = [0] * (dernier - premier + 1)
        for date, c, montant in debits:
            if c == categorie and montant <= limite:
                totaux[numero(date) - premier] += montant
        lignes.append((categorie, prevoir(totaux)))

    annee, mois = divmod(dernier + 1, 12)
    return render(request, "depenses/budget.html", {
        "lignes": lignes,
        "total": sum(montant for _, montant in lignes),
        "mois": f"{mois + 1:02d}/{annee}",
        "nb_mois": min(dernier - premier + 1, 12),
    })


def mois_de(date):
    return f"{date.year}-{date.month:02d}"


def avec_barres(totaux):
    """[(nom, montant)] -> [(nom, montant, largeur de la barre en %)]."""
    maximum = max((montant for _, montant in totaux), default=0)
    return [(nom, montant, round(100 * montant / maximum) if maximum else 0) for nom, montant in totaux]


@login_required
def tableau(request):
    if request.method == "POST":
        categorie = request.POST.get("categorie")
        montant = request.POST.get("montant", "")
        if categorie in CATEGORIES_DEPENSE and montant.isdecimal() and int(montant) > 0:
            Plafond.objects.update_or_create(
                utilisateur=request.user, categorie=categorie,
                defaults={"montant_fcfa": int(montant)},
            )
        return redirect("tableau")

    classer(request.user)
    debits = [
        (mois_de(date), categorie, montant)
        for date, categorie, montant in Transaction.objects.filter(
            utilisateur=request.user, sens="debit", categorie__in=CATEGORIES_DEPENSE
        ).values_list("date_heure", "categorie", "montant_fcfa")
    ]
    mois_connus = sorted({mois for mois, _, _ in debits})
    de = request.GET.get("de") or (mois_connus[0] if mois_connus else "")
    a = request.GET.get("a") or (mois_connus[-1] if mois_connus else "")
    periode = [d for d in debits if de <= d[0] <= a]

    par_mois = [(m, sum(x for mois, _, x in periode if mois == m)) for m in mois_connus if de <= m <= a]
    par_categorie = [(c, sum(x for _, cat, x in periode if cat == c)) for c in CATEGORIES_DEPENSE]
    par_categorie = sorted([p for p in par_categorie if p[1]], key=lambda p: -p[1])

    # Alertes : sur le dernier mois de la période choisie
    dernier = par_mois[-1][0] if par_mois else ""
    alertes = []
    for p in Plafond.objects.filter(utilisateur=request.user).order_by("categorie"):
        historique = [
            sum(x for mois, cat, x in debits if mois == m and cat == p.categorie)
            for m in mois_connus if m <= dernier
        ]
        depense = sum(x for mois, cat, x in periode if mois == dernier and cat == p.categorie)
        message = alerte(depense, p.montant_fcfa, prevoir(historique))
        alertes.append((p.categorie, depense, p.montant_fcfa, message))

    return render(request, "depenses/tableau.html", {
        "de": de, "a": a, "dernier": dernier,
        "par_mois": avec_barres(par_mois),
        "par_categorie": avec_barres(par_categorie),
        "total": sum(montant for _, montant in par_mois),
        "alertes": alertes,
        "categories": CATEGORIES_DEPENSE,
    })
