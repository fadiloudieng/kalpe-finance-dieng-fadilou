"""Matrice de confusion et 20 erreurs, sur des utilisateurs jamais vus."""
import sys

import matplotlib.pyplot as plt
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import ConfusionMatrixDisplay
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline

sys.path.append(".")
from depenses.regles import normaliser


# Même préparation et même modèle que dans entrainer_modele.py
def texte(d):
    return "type_" + d["type_operation"] + " " + d["libelle"].fillna("").map(normaliser)


df = pd.read_csv("data/transactions_propres.csv").dropna(subset=["categorie"])
# Un seul pli : apprentissage sur 2/3 des utilisateurs, test sur les autres
app, val = next(GroupKFold(n_splits=3).split(df, df["categorie"], df["user_id"]))
modele = make_pipeline(
    TfidfVectorizer(ngram_range=(1, 2), min_df=3), LogisticRegression(C=5, max_iter=200)
).fit(texte(df.iloc[app]), df["categorie"].iloc[app])
test = df.iloc[val].copy()
test["prevu"] = modele.predict(texte(test))

# Chaque ligne de la matrice est ramenée à 100 %
affichage = ConfusionMatrixDisplay.from_predictions(
    test["categorie"], test["prevu"], normalize="true",
    include_values=False, xticks_rotation=90)
affichage.figure_.set_size_inches(10, 8)
plt.tight_layout()
plt.savefig("docs/matrice_confusion.png", dpi=150)

erreurs = test[test["categorie"] != test["prevu"]]
print("Erreurs :", len(erreurs), "sur", len(test))
colonnes = ["libelle", "type_operation", "montant_fcfa", "categorie", "prevu"]
exemples = erreurs.sample(20, random_state=42)[colonnes]  # graine fixée
exemples.to_csv("docs/erreurs.csv", index=False)
print(exemples.to_string(index=False))
