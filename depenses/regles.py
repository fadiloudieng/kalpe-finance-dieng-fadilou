"""Baseline : classement par règles de mots-clés."""
import re
import unicodedata

# Types d'opération qui désignent presque toujours une seule catégorie
PAR_TYPE = {
    "frais": "FRAIS",
    "achat_credit": "TELECOM",
    "paiement_facture": "FACTURE",
    "retrait": "RETRAIT",
    "transfert_recu": "REVENU",
    "virement_recu": "REVENU",
}

# Mots entiers cherchés dans le libellé ; la première catégorie trouvée gagne
MOTS = {
    "EPARGNE": "epargne natt tontine caisse",
    "LOGEM": "loyer syndic appart caution chambre location bailleur",
    "SANTE": "labo dr pharmacie cabinet opticien clinique",
    "TRANSP": "taxi vtc bus billet garage clando moto course covoiturage carburant",
    "RESTO": "pizzeria tangana cafe restaurant fast food dibiterie repas dejeuner thieboudienne",
    "ALIM": "boucherie market marche boutique alimentation superette boulangerie legumes poisson riz huile courses",
    "HABILL": "pret tissu tissus tresses tailleur coiffure cosmetiques salon chaussures couture",
    "LOISIR": "plage streaming cinema salle sport concert sortie match tv abonnement",
    "FAMILLE": "mariage bapteme tabaski popote maman frere famille ndogou aide deuil cadeau",
    "EDUC": "ecole universite formation librairie scolarite inscription cours fournitures",
    "FACTURE": "woyofal senelec seneau kwh compteur",
    "TELECOM": "forfait internet fibre appels",
}


def normaliser(texte):
    """Minuscules, sans accents ni chiffres ni ponctuation."""
    texte = unicodedata.normalize("NFKD", str(texte).lower())
    texte = texte.encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z]+", " ", texte)


def categoriser(libelle, type_operation):
    if type_operation in PAR_TYPE:
        return PAR_TYPE[type_operation]
    mots = set(normaliser(libelle).split())
    for categorie, liste in MOTS.items():
        if mots & set(liste.split()):
            return categorie
    # Rien de reconnu
    return "EPARGNE" if type_operation == "virement_emis" else "ALIM"
