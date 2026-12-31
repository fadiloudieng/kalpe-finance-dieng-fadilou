"""Apprentissage des corrections : reconnaître un même commerce (EF6)."""
from difflib import SequenceMatcher

from .regles import normaliser

# Mots qui décrivent l'opération ou le quartier, pas le commerce
IGNORES = set(
    "paiement paiemnt marchand marc achat cb transfert tranfsert envoi a au chez "
    "almadies colobane guediawaye grand yoff liberte medina mermoz ngor ouakam "
    "parcelles pikine rufisque sacre coeur plateau fann point".split()
)


def commerce(libelle):
    return " ".join(m for m in normaliser(libelle).split() if m not in IGNORES)


def meme_commerce(a, b):
    if not a or not b:
        return False
    mots_a, mots_b = a.split(), b.split()
    court, long = sorted([mots_a, mots_b], key=len)
    # Abréviations : "supe" correspond à "superette"
    if len(court) == len(long) and all(x.startswith(y) or y.startswith(x) for x, y in zip(court, long)):
        return True
    # Fautes de frappe : "doip" ressemble à "diop"
    return SequenceMatcher(None, a, b).ratio() >= 0.8


def categorie_apprise(libelle, corrections):
    """corrections : liste de (commerce, catégorie) du même utilisateur, de la plus ancienne à la plus récente."""
    cle = commerce(libelle)
    for connu, categorie in reversed(corrections):
        if meme_commerce(cle, connu):
            return categorie
    return None
