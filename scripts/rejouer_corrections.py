"""Rejeu des corrections dans l'ordre des dates, sans jamais utiliser le futur."""
import sys
from collections import defaultdict

import pandas as pd

sys.path.append(".")
from depenses.corrections import categorie_apprise, commerce

df = pd.read_csv("data/kalpe_datasets/corrections_utilisateurs.csv").sort_values("date_correction", kind="stable")
memoire, couples, propositions = defaultdict(list), set(), []
notees = justes = 0
for c in df.itertuples():
    proposee = categorie_apprise(c.libelle, memoire[c.user_id]) or c.categorie_initiale
    propositions.append((c.transaction_id, proposee))
    couple = (c.user_id, c.categorie_initiale, c.categorie_corrigee)
    if couple in couples:  # la première correction d'un couple ne compte pas
        notees += 1
        justes += proposee == c.categorie_corrigee
    couples.add(couple)
    memoire[c.user_id].append((commerce(c.libelle), c.categorie_corrigee))

pd.DataFrame(propositions, columns=["transaction_id", "categorie_proposee"]).to_csv("predictions/corrections_rejeu.csv", index=False)
print(f"{len(propositions)} lignes écrites")
print(f"Taux d'apprentissage : {justes / notees:.3f} sur {notees} corrections")
