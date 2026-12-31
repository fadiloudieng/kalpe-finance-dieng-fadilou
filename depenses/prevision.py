"""Prévision des dépenses du mois suivant (EF7)."""
from statistics import median

# Les 12 catégories de type "depense" (ni épargne, ni retrait, ni revenu)
CATEGORIES_DEPENSE = (
    "ALIM RESTO TRANSP LOGEM FACTURE TELECOM SANTE EDUC LOISIR HABILL FAMILLE FRAIS"
).split()


def prevoir(totaux_mensuels):
    """Médiane des 12 derniers mois : un mois exceptionnel (fête, gros achat) pèse peu.

    totaux_mensuels : dépenses par mois, du plus ancien au plus récent, avec 0 si rien.
    """
    derniers = totaux_mensuels[-12:]
    return round(median(derniers)) if derniers else 0
