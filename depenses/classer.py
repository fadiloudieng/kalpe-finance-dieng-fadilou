"""Donne une catégorie et un score de confiance aux transactions (EF5)."""
from functools import lru_cache

import joblib
from django.conf import settings

from .corrections import categorie_apprise
from .models import Correction, Transaction
from .regles import categoriser, normaliser


@lru_cache  # le modèle n'est chargé qu'une fois
def charger_modele():
    chemin = settings.BASE_DIR / "data" / "modele.joblib"
    return joblib.load(chemin) if chemin.exists() else None


def deviner_type(libelle, type_operation, sens):
    """Wave et la banque ne donnent pas le type : on le déduit si c'est évident."""
    if type_operation != "inconnu":
        return type_operation
    if sens == "credit":
        return "transfert_recu"
    mots = set(normaliser(libelle).split())
    if mots & {"senelec", "woyofal", "seneau"}:
        return "paiement_facture"
    if "retrait" in mots:
        return "retrait"
    if mots & {"recharge", "forfait", "internet"} or {"achat", "credit"} <= mots:
        return "achat_credit"
    return type_operation


def classer(utilisateur):
    # Seulement les transactions de cet utilisateur qui n'ont pas de catégorie
    a_classer = list(Transaction.objects.filter(utilisateur=utilisateur, categorie=""))
    if not a_classer:
        return
    # Le type déduit sert au classement, il n'est pas enregistré
    types = [deviner_type(t.libelle, t.type_operation, t.sens) for t in a_classer]
    modele = charger_modele()
    if modele is None:  # sans modèle : les règles, sans score
        for t, type_op in zip(a_classer, types):
            t.categorie = categoriser(t.libelle, type_op)
    else:
        # Même préparation du texte qu'à l'entraînement
        textes = [f"type_{type_op} {normaliser(t.libelle)}" for t, type_op in zip(a_classer, types)]
        for t, probas in zip(a_classer, modele.predict_proba(textes)):
            meilleure = probas.argmax()
            t.categorie = modele.classes_[meilleure]
            t.confiance = float(probas[meilleure])
    # Les corrections de l'utilisateur passent avant le modèle
    corrections = list(
        Correction.objects.filter(utilisateur=utilisateur)
        .order_by("date", "pk")
        .values_list("commerce", "categorie")
    )
    for t in a_classer:
        apprise = categorie_apprise(t.libelle, corrections)
        if apprise:
            t.categorie, t.confiance = apprise, 1.0
    Transaction.objects.bulk_update(a_classer, ["categorie", "confiance"])