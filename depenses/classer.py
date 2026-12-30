"""Donne une catégorie et un score de confiance aux transactions (EF5)."""
from functools import lru_cache

import joblib
from django.conf import settings

from .models import Transaction
from .regles import categoriser, normaliser


@lru_cache  # le modèle n'est chargé qu'une fois
def charger_modele():
    chemin = settings.BASE_DIR / "data" / "modele.joblib"
    return joblib.load(chemin) if chemin.exists() else None


def classer(utilisateur):
    # Seulement les transactions de cet utilisateur qui n'ont pas de catégorie
    a_classer = list(Transaction.objects.filter(utilisateur=utilisateur, categorie=""))
    if not a_classer:
        return
    modele = charger_modele()
    if modele is None:  # sans modèle : les règles, sans score
        for t in a_classer:
            t.categorie = categoriser(t.libelle, t.type_operation)
    else:
        # Même préparation du texte qu'à l'entraînement
        textes = [f"type_{t.type_operation} {normaliser(t.libelle)}" for t in a_classer]
        for t, probas in zip(a_classer, modele.predict_proba(textes)):
            meilleure = probas.argmax()
            t.categorie = modele.classes_[meilleure]
            t.confiance = float(probas[meilleure])
    Transaction.objects.bulk_update(a_classer, ["categorie", "confiance"])
