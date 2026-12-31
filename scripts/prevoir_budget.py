"""Compare deux méthodes sur avril, mai et juin 2026, puis prévoit juillet 2026."""
import os
import sys

import joblib
import pandas as pd

sys.path.append(".")
from depenses.prevision import CATEGORIES_DEPENSE, prevoir
from depenses.regles import normaliser

df = pd.read_csv("data/transactions_propres.csv", parse_dates=["date_heure"])

# Catégories manquantes : on les complète avec le modèle
vide = df["categorie"].isna()
modele = joblib.load("data/modele.joblib")
textes = "type_" + df.loc[vide, "type_operation"] + " " + df.loc[vide, "libelle"].fillna("").map(normaliser)
df.loc[vide, "categorie"] = modele.predict(textes)

# Dépenses seulement, sans les montants suspects
df = df[(df["sens"] == "debit") & ~df["montant_suspect"] & df["categorie"].isin(CATEGORIES_DEPENSE)]
df["mois"] = df["date_heure"].dt.strftime("%Y-%m")

utilisateurs = pd.read_csv("data/kalpe_datasets/modele_soumission_budget.csv")[["user_id", "categorie"]]
table = df.pivot_table(index=["user_id", "categorie"], columns="mois", values="montant_fcfa", aggfunc="sum")
table = table.reindex(pd.MultiIndex.from_frame(utilisateurs)).fillna(0).sort_index(axis=1)

methodes = {
    "Moyenne des 3 derniers mois (référence)": lambda passe: sum(passe[-3:]) / 3,
    "Médiane des 12 derniers mois": prevoir,
}
for nom, methode in methodes.items():
    scores = []
    for mois in ["2026-04", "2026-05", "2026-06"]:
        passe = table.loc[:, table.columns < mois]  # jamais le futur
        prevu = passe.apply(lambda ligne: methode(list(ligne)), axis=1)
        reel = table[mois]
        scores.append((reel - prevu).abs().sum() / reel.sum())
    print(f"{nom} : WAPE " + ", ".join(f"{s:.3f}" for s in scores) + f" ; moyenne {sum(scores) / 3:.3f}")

passe = table.loc[:, table.columns < "2026-07"]
resultat = passe.apply(lambda ligne: prevoir(list(ligne)), axis=1).rename("montant_prevu").reset_index()
os.makedirs("predictions", exist_ok=True)
resultat.to_csv("predictions/budget_juillet_2026.csv", index=False)
print(len(resultat), "lignes écrites")
