"""Lecture des trois formats de relevé : Wave, Orange Money et banque."""
import csv
import hashlib
from collections import Counter
from datetime import datetime, timezone


def decoder(contenu):
    """Orange Money est en cp1252, les autres en UTF-8 (avec ou sans BOM)."""
    try:
        return contenu.decode("utf-8-sig")
    except UnicodeDecodeError:
        return contenu.decode("cp1252")


def nombre(texte):
    """'22 500,00', '8 600 FCFA' ou '-6000' -> entier."""
    texte = texte.replace("FCFA", "").replace(",", ".")
    valeur = float("".join(texte.split()))
    if valeur != int(valeur):
        raise ValueError("montant avec des centimes")
    return int(valeur)


def empreinte(*champs):
    return hashlib.sha256("|".join(map(str, champs)).encode()).hexdigest()


def ligne_wave(c):
    montant = nombre(c["Amount"])
    return {
        "date_heure": datetime.strptime(c["Timestamp"], "%Y-%m-%dT%H:%M:%SZ"),
        "source": "Wave", "type_operation": "inconnu", "libelle": c["Description"],
        "montant_fcfa": abs(montant), "sens": "debit" if montant < 0 else "credit",
        "empreinte": empreinte("Wave", c["Transaction ID"]),
    }


def ligne_orange(c):
    return {
        "date_heure": datetime.strptime(c["Date"], "%d/%m/%Y %H:%M"),
        "source": "Orange Money", "type_operation": c["Opération"], "libelle": c["Libellé"],
        "montant_fcfa": abs(nombre(c["Montant"])),
        "sens": {"Débit": "debit", "Crédit": "credit"}[c["Sens"]],
        "empreinte": empreinte("Orange Money", c["Référence"]),
    }


def ligne_banque(c):
    if bool(c["Débit"]) == bool(c["Crédit"]):
        raise ValueError("il faut un débit ou un crédit, pas les deux")
    return {
        "date_heure": datetime.strptime(c["Date opération"], "%d/%m/%Y"),
        "source": "Banque", "type_operation": "inconnu", "libelle": c["Libellé"],
        "montant_fcfa": abs(nombre(c["Débit"] or c["Crédit"])),
        "sens": "debit" if c["Débit"] else "credit",
    }


# Première colonne de l'en-tête -> (séparateur, fonction de lecture)
FORMATS = {
    "Transaction ID": (",", ligne_wave),
    "Référence": (";", ligne_orange),
    "Date opération": (";", ligne_banque),
}


def lire_releve(contenu):
    """Renvoie (transactions, rejets) ; un rejet est (numéro de ligne, motif)."""
    lignes = decoder(contenu).splitlines()
    for debut, ligne in enumerate(lignes):  # saute les lignes avant les colonnes
        for premiere, (separateur, lire) in FORMATS.items():
            if ligne.startswith(premiere + separateur):
                break
        else:
            continue
        break
    else:
        return [], [(1, "format de relevé non reconnu")]

    transactions, rejets, deja_vues = [], [], Counter()
    lecteur = csv.DictReader(lignes[debut:], delimiter=separateur)
    for numero, champs in enumerate(lecteur, start=debut + 2):
        try:
            t = lire(champs)
            t["date_heure"] = t["date_heure"].replace(tzinfo=timezone.utc)  # Dakar = UTC
            if "empreinte" not in t:
                # La banque n'a pas d'identifiant : deux opérations identiques
                # le même jour sont distinguées par leur rang dans le fichier
                cle = (t["date_heure"], t["libelle"], t["montant_fcfa"], t["sens"])
                deja_vues[cle] += 1
                t["empreinte"] = empreinte("Banque", *cle, deja_vues[cle])
            transactions.append(t)
        except (ValueError, KeyError, TypeError, AttributeError) as erreur:
            rejets.append((numero, str(erreur)))
    return transactions, rejets
