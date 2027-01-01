"""Calculs du tableau de bord et des alertes (EF8)."""


def alerte(depense, plafond, prevu):
    """Dépassé, bientôt atteint (80 %), à risque le mois suivant, ou rien."""
    if depense > plafond:
        return "Plafond dépassé"
    if depense >= 0.8 * plafond:
        return "Bientôt atteint"
    if prevu > plafond:
        return "Risque de dépassement le mois prochain"
    return ""
